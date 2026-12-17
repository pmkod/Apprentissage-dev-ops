# 2.3. Processus, threads, ordonnancement, signaux et services

> **Rattachement au programme**
> - **Partie 1** : Fondamentaux de l'informatique et du DevOps
> - **Chapitre 2** : Fondamentaux des systèmes informatiques
> - **Point du sommaire** : `2.3. Processus, threads, ordonnancement, signaux et services`

---

## 1. Intuition

Déployer une nouvelle version d'une API sans couper les requêtes clients en cours, diagnostiquer un service qui ne répond plus ou comprendre pourquoi un conteneur met 30 secondes à s'arrêter avant d'être tué brutalement (`SIGKILL`) reposent tous sur les mêmes mécanismes noyau : la gestion des **processus**, de leurs **threads**, de leur **ordonnancement** sur les cœurs CPU et des **signaux** envoyés par le gestionnaire de services (`systemd`, `launchd`, Docker ou Kubernetes).

Un service mal conçu qui ignore `SIGTERM` perd des transactions en vol lors de chaque redéploiement ou mise à l'échelle (*autoscaling*). Comprendre le cycle de vie exact d'un processus est indispensable pour exploiter des systèmes fiables.

---

## 2. Explication structurée

### 2.1. Processus vs threads

Un **processus** est une instance d'un programme en cours d'exécution, dotée de ses propres ressources isolées par le noyau :
- un identifiant unique **PID** (*Process ID*) et le PID de son parent (**PPID**) ;
- son propre espace d'adressage mémoire virtuel (code, données, tas, pile) ;
- sa table de **descripteurs de fichiers** (*file descriptors* : `0` stdin, `1` stdout, `2` stderr, fichiers ouverts, sockets, pipes) ;
- son contexte de sécurité (UID, GID, capabilities, répertoire courant).

Un **thread** est une unité d'exécution au sein d'un processus :
- tous les threads d'un même processus **partagent** le même espace mémoire virtuel (tas, variables globales) et la même table de descripteurs de fichiers ;
- chaque thread possède sa propre **pile** (*stack*), ses propres registres CPU et son propre compteur ordinal.

| Critère | Processus | Thread |
| :--- | :--- | :--- |
| Mémoire virtuelle | Isolée (tables de pages distinctes) | Partagée au sein du processus |
| Descripteurs de fichiers | Table propre | Partagés |
| Coût de création / basculement | Plus élevé (changement d'espace d'adressage, invalidation TLB) | Plus faible (même espace d'adressage) |
| Isolement d'un crash (`SIGSEGV`) | Limité au processus | Termine l'ensemble du processus |
| Communication | IPC (pipes, sockets, mémoire partagée) | Mémoire partagée directe (nécessite verrous/mutex) |

*Sous Linux, le noyau représente processus et threads par la même structure interne (`task_struct`), créée via `clone()` avec des drapeaux de partage mémoire/descripteurs différents.*

### 2.2. Cycle de vie, états et processus zombies/orphelins

Sous UNIX/Linux, un processus crée un enfant par duplication (`fork`/`clone`, utilisant le *copy-on-write* pour ne copier les pages mémoire qu'en cas d'écriture) suivie généralement du remplacement de l'image binaire par `execve()`.

Principaux états d'un processus (visibles dans `ps` ou `/proc/<pid>/status` sous Linux) :
- **`R` (Running / Runnable)** : en cours d'exécution sur un CPU ou prêt dans la file d'ordonnancement (*run queue*).
- **`S` (Interruptible Sleep)** : en attente d'un événement (lecture socket, timer, verrou), réveillable par un signal.
- **`D` (Uninterruptible Sleep)** : bloqué dans un appel noyau critique (souvent E/S disque ou NFS défaillant). Ne répond pas aux signaux tant que l'opération noyau ne rend pas la main (même `SIGKILL` reste en attente jusqu'au retour).
- **`T` (Stopped)** : suspendu par un signal (`SIGSTOP`, `SIGTSTP`) ou par un débogueur.
- **`Z` (Zombie / Defunct)** : le processus s'est terminé et a libéré sa mémoire, mais son entrée reste dans la table des processus tant que son parent n'a pas lu son code de sortie via `wait()`/`waitpid()`. Un zombie ne consomme ni CPU ni RAM applicative, mais occupe un slot PID.

Si le processus parent se termine avant son enfant, l'enfant devient **orphelin** et est rattaché au processus **PID 1** (ou au *subreaper* le plus proche), chargé de récolter son code de sortie à sa terminaison.

### 2.3. Ordonnancement (*scheduling*) et charge système (*load average*)

L'**ordonnanceur** (*scheduler*) du noyau répartit les threads en état `R` sur les cœurs CPU disponibles par **préemption** (allocation de tranches de temps selon les priorités / valeur `nice` de `-20` très prioritaire à `+19` moins prioritaire, et classes temps réel).

Le **load average** (affiché par `uptime` sur 1, 5 et 15 minutes) mesure :
- sous **Linux** : le nombre moyen de tâches en état `R` (exécutables) **plus** les tâches en état `D` (attente E/S ininterruptible) ;
- sous **macOS / BSD** : uniquement le nombre moyen de tâches en file d'exécution CPU.

Un *load average* de `4.0` sur un serveur à 4 cœurs correspond à une saturation complète (ou à des blocages E/S sous Linux) ; sur 16 cœurs, il indique encore une marge importante.

### 2.4. Signaux POSIX et arrêt gracieux (*graceful shutdown*)

Les **signaux** sont des notifications asynchrones envoyées par le noyau ou un processus à un autre processus :

| Signal | Numéro (Linux/macOS) | Interceptable ? | Usage opérationnel standard |
| :--- | :---: | :---: | :--- |
| `SIGINT` | 2 | Oui | Interruption interactive depuis le terminal (`Ctrl+C`) |
| `SIGTERM` | 15 | Oui | Demande d'arrêt propre (utilisée par `systemd`, `docker stop`, Kubernetes) |
| `SIGKILL` | 9 | **Non** | Terminaison immédiate par le noyau (aucun nettoyage possible) |
| `SIGHUP` | 1 | Oui | Fermeture de terminal ; conventionnellement utilisé par les démons (`nginx`, `sshd`) pour recharger leur configuration |
| `SIGSTOP` / `SIGCONT` | 19/18 (Linux) ou 17/19 (macOS) | Non (`SIGSTOP`) / Oui | Mettre en pause puis reprendre un processus |

**Séquence d'arrêt d'un service en production** (`systemd`, `docker stop`, terminaison de Pod Kubernetes) :
1. L'orchestrateur envoie `SIGTERM` au processus principal.
2. Le processus intercepte `SIGTERM`, cesse d'accepter de nouvelles connexions, termine les requêtes en cours, vide ses tampons (*flush*), ferme ses connexions base de données et quitte avec le code `0`.
3. Si le processus n'est toujours pas terminé à l'expiration du délai de grâce (ex. 10 s par défaut pour Docker, 30 s pour Kubernetes, 90 s pour `systemd`), l'orchestrateur envoie `SIGKILL`.

### 2.5. Services (démons) et PID 1

Un **service** (ou **démon**) est un processus de longue durée exécuté en arrière-plan sans terminal interactif, supervisé par le gestionnaire de services du système :
- **`systemd`** (PID 1 sur la majorité des distributions Linux serveur : Ubuntu, Debian, RHEL/Rocky) : démarre les services selon un graphe de dépendances, redémarre automatiquement en cas de crash (`Restart=on-failure`), applique des limites de ressources (cgroups) et centralise les journaux (`journald`).
- **`launchd`** (PID 1 sous macOS) : gère les `LaunchDaemons` (système) et `LaunchAgents` (session utilisateur).

---

## 3. Pratique / Laboratoire

### 3.1. Observer les processus et threads

**Sous Linux :**
```bash
# Arborescence des processus avec PID, PPID, état, CPU et mémoire
ps -ef --forest

# Afficher tous les threads (LWP) d'un processus précis
ps -L -o pid,lwp,ppid,stat,pcpu,comm -p <PID>

# Inspecter les descripteurs de fichiers ouverts et l'état via /proc (Linux uniquement)
ls -l /proc/$$/fd
grep -E '^(Name|State|Pid|PPid|Threads):' /proc/$$/status
```

**Sous macOS :**
```bash
# Lister les processus (PID, PPID, état, %CPU, commande)
ps -eo pid,ppid,stat,pcpu,pmem,comm | head -n 20

# Lister les fichiers ouverts par le shell courant (pas de /proc sous macOS)
lsof -p $$
```

### 3.2. Laboratoire exécutable : interception de `SIGTERM` et arrêt gracieux

Le script [`exercises/graceful_shutdown.py`](./exercises/graceful_shutdown.py) démontre l'affichage du PID/PPID et la mise en œuvre d'un gestionnaire de signaux POSIX (`SIGTERM` et `SIGINT`) permettant de finir la tâche en cours avant de quitter avec le code `0`.

**Test automatisé (Linux et macOS) :**
```bash
# Lancer le service en arrière-plan et récupérer son PID ($!)
python3 exercises/graceful_shutdown.py &
SVC_PID=$!

# Laisser une requête démarrer puis envoyer SIGTERM (arrêt propre)
sleep 0.7
kill -TERM "$SVC_PID"

# Attendre la fin propre et vérifier le code de sortie (0 attendu)
wait "$SVC_PID"
echo "Code de sortie : $?"
```

Sortie observée lors de la vérification :
```text
[PID=40226 | PPID=40224] Service démarré.
[PID=40226] Envoyer `kill -TERM 40226` ou Ctrl+C (SIGINT) pour déclencher un arrêt gracieux.
[PID=40226] Traitement de la requête #1 en cours...
[PID=40226] Requête #1 terminée et validée.
[PID=40226] Traitement de la requête #2 en cours...
[PID=40226] Signal SIGTERM (15) intercepté : passage en mode arrêt gracieux (plus aucune nouvelle tâche acceptée).
[PID=40226] Requête #2 terminée et validée.
[PID=40226] Finalisation après SIGTERM : vidage des tampons et fermeture des connexions...
[PID=40226] Arrêt gracieux terminé proprement (code de sortie 0).
```

---

## 4. Pièges courants, sécurité et compromis

### Pièges fréquents en production
- **Utiliser `kill -9` (`SIGKILL`) par réflexe** : empêche toute fermeture propre (fichiers tronqués, verrous orphelins, transactions SQL annulées, requêtes HTTP coupées). `SIGKILL` doit rester un dernier recours après échec de `SIGTERM`.
- **Le problème du PID 1 dans les conteneurs** : si un conteneur démarre via un shell (`CMD "python3 app.py"` en forme shell `/bin/sh -c`), le shell devient PID 1 et ne propage pas automatiquement `SIGTERM` au processus enfant. Le conteneur attend alors la fin du délai de grâce avant d'être tué par `SIGKILL`. Utiliser la forme `exec` (`CMD ["python3", "app.py"]`) ou un petit init (`tini`, `--init`).
- **Processus en état `D` (Uninterruptible Sleep)** : inutiles à tuer avec `kill -9` tant que le blocage noyau (ex. montage NFS injoignable ou disque défaillant) persiste. Il faut diagnostiquer la couche de stockage ou réseau sous-jacente.
- **Accumulation de zombies** : signale un bug dans le processus parent qui ne récolte pas ses enfants (ou un PID 1 de conteneur qui n'appelle pas `wait()`).

### Sécurité
- **Principe du moindre privilège sur les services** : un démon réseau ne doit jamais tourner sous l'UID `0` (`root`) s'il n'en a pas besoin. Avec `systemd`, utiliser `User=`, `Group=`, `NoNewPrivileges=yes` et des restrictions de capabilities.
- **Permissions sur l'envoi de signaux** : un utilisateur non privilégié ne peut envoyer des signaux qu'aux processus appartenant à son propre UID ; seul `root` (ou un processus disposant de `CAP_KILL`) peut signaler les processus d'autres utilisateurs.

### Compromis d'architecture
- **Modèle multi-processus (ex. Nginx workers, PostgreSQL) vs multi-threads (ex. JVM, Go goroutines sur threads OS)** : le multi-processus isole mieux les pannes mémoire mais consomme plus de RAM pour les structures dupliquées ; le multi-threads (ou la concurrence asynchrone par boucle d'événements `epoll`/`kqueue`) réduit l'empreinte mémoire mais exige une gestion rigoureuse de la synchronisation (`mutex`, détection de *race conditions*).

---

## 5. Vérification

### Questions de compréhension
1. Pourquoi un processus en état `Z` (zombie) ne disparaît-il pas lorsqu'on lui envoie `kill -9 <PID>` ? Quelle action permet réellement de le faire disparaître ?
2. Quelle différence de comportement observe-t-on entre `SIGTERM` et `SIGKILL` lors d'un déploiement Kubernetes ou d'un `docker stop` ?
3. Pourquoi le *load average* Linux peut-il monter à `12.0` alors que l'utilisation CPU (`%usr + %sys`) reste inférieure à 5 % ?

### Mini-exercice de diagnostic
Modifiez temporairement votre façon de tester [`exercises/graceful_shutdown.py`](./exercises/graceful_shutdown.py) :
1. Lancez-le dans un terminal interactif et appuyez sur `Ctrl+C` (`SIGINT`). Vérifiez que le code de sortie retourné par `echo $?` est `0`.
2. Relancez-le en arrière-plan et envoyez cette fois `kill -KILL $SVC_PID`. Observez la différence dans les logs (absence de finalisation) et le code de sortie retourné par le shell (`137`, c'est-à-dire `128 + 9`).

---

## 6. À retenir

- Un processus isole mémoire virtuelle et descripteurs de fichiers ; ses threads partagent cet espace et disposent chacun de leur pile d'exécution.
- Le noyau ordonnance les threads en état `R` par préemption ; un état `D` indique un blocage en appel système (souvent E/S) et un état `Z` un processus terminé non récolté par son parent.
- `SIGTERM` (15) demande un arrêt propre interceptable ; `SIGKILL` (9) tue immédiatement sans nettoyage.
- Tout service de production doit implémenter un arrêt gracieux sur `SIGTERM` et recevoir correctement ce signal (attention au PID 1 dans les conteneurs).

---

## Références

- Michael Kerrisk — *The Linux Programming Interface*, chapitres 6 (Processes), 20–22 (Signals), 24–26 (Process Creation/Termination) et 29 (Threads).
- Evi Nemeth et al. — *UNIX and Linux System Administration Handbook* (5e éd.), chapitre 4 (Process Control) et chapitre 3 (Booting and System Management Daemons).
- Pages de manuel Linux : `man 7 signal`, `man 1 ps`, `man 2 fork`, `man 2 clone`, `man 5 systemd.service`.
- Documentation `systemd` (`freedesktop.org/software/systemd/man/`) et `launchd` (`man 8 launchd` sur macOS).
