# 2.2. Fonctionnement d'un système d'exploitation : espace noyau (*kernel space*) et espace utilisateur (*user space*)

> **Rattachement au programme**
> - **Partie 1** : Fondamentaux de l'informatique et du DevOps
> - **Chapitre 2** : Fondamentaux des systèmes informatiques
> - **Point du sommaire** : `2.2. Fonctionnement d'un système d'exploitation : espace noyau (kernel space) et espace utilisateur (user space)`

---

## 1. Intuition

Sur un même serveur, des dizaines de programmes s'exécutent simultanément : serveur HTTP, base de données, agent de collecte de métriques, démon SSH. Si n'importe quel programme pouvait écrire directement dans les registres matériels du disque, lire la mémoire d'un autre processus ou accaparer le CPU indéfiniment, un seul bug applicatif ou une faille de sécurité compromettrait l'intégralité de la machine.

Le système d'exploitation résout ce problème en s'appuyant sur des mécanismes matériels du processeur (niveaux de privilège et unité de gestion mémoire MMU) pour séparer strictement l'**espace noyau**, privilégié et seul autorisé à piloter le matériel, de l'**espace utilisateur**, isolé et contraint de solliciter le noyau via une interface contrôlée : les **appels système** (*system calls* / *syscalls*).

---

## 2. Explication structurée

### 2.1. Niveaux de privilège matériel et séparation mémoire

Les architectures CPU imposent au niveau matériel au moins deux modes d'exécution :
- **Mode privilégié (noyau)** : `Ring 0` sur x86_64, `EL1` (*Exception Level 1*) sur ARM64. Le code qui s'y exécute a accès à toutes les instructions CPU (configuration des tables de pages, gestion des interruptions, entrées/sorties matérielles) et à l'ensemble de la mémoire physique.
- **Mode non privilégié (utilisateur)** : `Ring 3` sur x86_64, `EL0` sur ARM64. Les applications, shells, interpréteurs (Python, Node.js, JVM) et bibliothèques standard (`glibc`, `musl`) s'exécutent dans ce mode. Toute tentative d'exécuter une instruction privilégiée ou d'accéder à une adresse mémoire non mappée déclenche une exception matérielle (*fault*) interceptée par le noyau (souvent traduite en signal `SIGSEGV` — *Segmentation Fault*).

### 2.2. Mémoire virtuelle, MMU et tables de pages

Chaque processus en espace utilisateur dispose de son propre **espace d'adressage virtuel**. Il ne manipule jamais directement d'adresses physiques de RAM :
1. Le matériel **MMU** (*Memory Management Unit*) traduit chaque adresse virtuelle en adresse physique grâce aux **tables de pages** (*page tables*) maintenues par le noyau (découpage en pages mémoire, typiquement 4 KiB sur x86_64 et Linux ARM64, 16 KiB sur macOS Apple Silicon).
2. Un cache matériel dédié, le **TLB** (*Translation Lookaside Buffer*), mémorise les traductions récentes pour éviter de parcourir les tables de pages en RAM à chaque accès mémoire.
3. Si une page virtuelle n'est pas encore chargée en RAM, la MMU déclenche un **défaut de page** (*page fault*). Le noyau distingue un *minor page fault* (page déjà en RAM, par exemple dans le *page cache* ou allocation différée) d'un *major page fault* (lecture nécessaire depuis le disque ou le swap).

### 2.3. Les appels système (*syscalls*) et le passage User ↔ Kernel

Lorsqu'un programme utilisateur doit ouvrir un fichier, créer un processus ou envoyer des données sur le réseau, il ne le fait pas directement. Il invoque un **appel système** (souvent via une fonction de la bibliothèque C `libc`) :

```text
Espace utilisateur (Ring 3 / EL0)
  Application (ex: nginx, python3)
        |  appel fonction libc : open("/etc/hosts", O_RDONLY)
        v
  Bibliothèque C (glibc / musl / libSystem)
        |  instruction matérielle : syscall (x86_64) / svc #0 (ARM64)
========+==================== frontière matérielle ==========================
        v
Espace noyau (Ring 0 / EL1)
  Table des syscalls -> sys_openat()
        |  vérification des permissions (UID/GID, ACL, LSM/SELinux/AppArmor)
        |  accès VFS -> pilote système de fichiers -> pilote bloc -> DMA
        v
  Retour d'un descripteur de fichier (fd, entier >= 0) ou code d'erreur (-errno)
```

Exemples d'appels système Linux courants :
- Fichiers et E/S : `openat`, `read`, `write`, `close`, `statx`, `epoll_wait`
- Processus : `clone` / `fork`, `execve`, `wait4`, `exit_group`, `kill`
- Mémoire : `mmap`, `munmap`, `brk`, `mprotect`
- Réseau : `socket`, `bind`, `listen`, `accept4`, `connect`, `sendto`, `recvfrom`

### 2.4. Rôles centraux du noyau

Le noyau assure cinq fonctions critiques :
1. **Ordonnancement CPU** : partage du temps processeur entre les threads exécutables (ex. EEVDF dans les noyaux Linux récents ≥ 6.6, successeur de CFS).
2. **Gestion mémoire** : allocation physique, mémoire virtuelle, *page cache*, *copy-on-write* (CoW), réclamation mémoire et OOM Killer (*Out-Of-Memory Killer*) en dernier recours.
3. **Abstraction du stockage (VFS)** : interface POSIX uniforme au-dessus des systèmes de fichiers (ext4, XFS, Btrfs, APFS, NFS) et des pilotes de périphériques bloc.
4. **Pile réseau** : implémentation de TCP/IP, UDP, routage, filtrage (`netfilter`/`nftables` sous Linux), sockets.
5. **Contrôle d'accès et isolation** : permissions UNIX, capabilities, namespaces, cgroups et modules de sécurité (SELinux, AppArmor, seccomp).

### 2.5. Coût d'un basculement de mode (*mode switch* / *context switch*)

Chaque appel système impose un changement de mode (sauvegarde des registres utilisateur, passage en mode noyau, vérifications, retour en mode utilisateur). Sous Linux, certains appels très fréquents en lecture seule (`gettimeofday`, `clock_gettime`, `getcpu`) sont accélérés via le mécanisme **vDSO** (*virtual Dynamic Shared Object*), une page mémoire mappée par le noyau directement dans l'espace utilisateur pour éviter le coût d'un véritable basculement `syscall`.

---

## 3. Pratique / Laboratoire

Toutes les commandes ci-dessous observent le système en **lecture seule**.

### 3.1. Identifier le noyau et son architecture

**Sous Linux et macOS :**
```bash
# Nom du noyau, version exacte et architecture matérielle
uname -srm

# Exemple Linux : Linux 6.8.0-45-generic x86_64
# Exemple macOS : Darwin 24.3.0 arm64
```

### 3.2. Observer les appels système d'une commande

**Sous Linux (nécessite le paquet `strace`) :**
```bash
# Tracer les appels système exécutés lors d'un simple `ls /etc/hosts`
strace -e trace=openat,read,write,close ls /etc/hosts

# Obtenir un résumé agrégé (temps noyau et nombre d'appels par syscall)
strace -c ls /etc/hosts
```

**Sous macOS :**
`strace` n'existe pas sous macOS (interface noyau différente). L'équivalent historique est `dtruss` (basé sur DTrace), mais sa portée est restreinte par **SIP** (*System Integrity Protection*) sur les binaires système signés Apple. Pour observer les temps utilisateur vs noyau sans désactiver SIP, utilisez `/usr/bin/time -l` :

```bash
# Mesurer temps réel, temps user space, temps kernel space (sys) et page faults sous macOS
/usr/bin/time -l ls /etc/hosts
```

**Sous Linux (équivalent avec statistiques détaillées) :**
```bash
# Mesurer user time, sys time, minor/major page faults et context switches
/usr/bin/time -v ls /etc/hosts
```

### 3.3. Inspecter le ratio temps utilisateur / temps noyau

**Sous Linux :**
```bash
# Afficher les statistiques CPU et changements de contexte (cs) toutes les 1s pendant 5s
vmstat 1 5
# Colonnes clés : us (user space), sy (kernel space), id (idle), wa (iowait), cs (context switches/s)
```

**Sous macOS :**
```bash
# Afficher un instantané CPU user/sys/idle
top -l 1 -n 0 | grep "CPU usage"
```

---

## 4. Pièges courants, sécurité et compromis

### Pièges fréquents en exploitation
- **Un pourcentage `%sys` élevé (`sy` > 30–40 %)** signale souvent un excès d'appels système : lectures/écritures non bufferisées (1 octet par `write`), tempête de connexions courtes sans *keep-alive*, contention de verrous (*futex*) ou saturation de la pile réseau.
- **Un crash noyau (*kernel panic*) arrête toute la machine**, contrairement à un crash en espace utilisateur (`SIGSEGV`, `SIGABRT`) qui ne termine que le processus fautif. C'est pourquoi charger des modules noyau tiers non validés en production comporte un risque critique.
- **Déclenchement de l'OOM Killer sous Linux** : par défaut, Linux autorise l'*overcommit* mémoire (un processus peut réserver plus de mémoire virtuelle que de RAM physique tant qu'il n'y écrit pas). Lorsque la RAM réelle et le swap s'épuisent, le noyau tue brutalement le processus ayant le score `oom_score` le plus élevé (souvent la base de données ou la JVM).

### Sécurité
- **Surface d'attaque des appels système** : un conteneur Linux partage le noyau de l'hôte. Si un processus compromis exploite une vulnérabilité noyau via un syscall rare, il peut s'échapper du conteneur. D'où l'utilisation de profils **seccomp** (filtrage des syscalls autorisés) et de la réduction des **capabilities** Linux (ex. suppression de `CAP_SYS_ADMIN`).
- **ASLR (*Address Space Layout Randomization*)** : le noyau randomise les adresses virtuelles de la pile, du tas et des bibliothèques au démarrage de chaque processus pour compliquer l'exploitation de corruptions mémoire.

### Compromis d'architecture
- **Noyau monolithique modulaire (Linux) vs noyau hybride (XNU/macOS, NT/Windows)** : Linux exécute les pilotes, systèmes de fichiers et pile réseau directement dans l'espace noyau, ce qui maximise les performances (pas de passage par IPC inter-processus) mais impose une discipline stricte sur la qualité du code noyau.
- **Contournement du noyau (*kernel bypass*)** : des technologies comme DPDK (réseau) ou `io_uring` (E/S asynchrones par anneaux partagés entre user space et kernel space) réduisent drastiquement le nombre de syscalls pour les charges extrêmes, au prix d'une complexité opérationnelle et de diagnostic accrue.

---

## 5. Vérification

### Questions de compréhension
1. Pourquoi un binaire compilé en espace utilisateur ne peut-il pas lire directement un secteur d'un disque NVMe ou un autre processus en RAM sans passer par le noyau ?
2. Quelle est la différence entre un *minor page fault* et un *major page fault*, et lequel dégrade fortement la latence d'une application ?
3. Pourquoi une application qui appelle `write()` de 1 octet dans une boucle de 10 millions d'itérations consomme-t-elle énormément de temps CPU `%sys` ?

### Mini-exercice de diagnostic
Exécutez `/usr/bin/time -v` (Linux) ou `/usr/bin/time -l` (macOS) sur deux commandes :
1. Un calcul purement en espace utilisateur : `python3 -c "sum(range(5_000_000))"`
2. Une opération sollicitant fortement le noyau et le système de fichiers : `find /usr/bin -maxdepth 1 -ls >/dev/null`

Comparez dans les deux cas le temps `user`, le temps `sys` et le nombre de changements de contexte (*context switches*). Expliquez l'écart observé.

---

## 6. À retenir

- Le CPU impose matériellement la séparation entre espace noyau privilégié (`Ring 0`/`EL1`) et espace utilisateur isolé (`Ring 3`/`EL0`).
- La MMU et les tables de pages isolent la mémoire virtuelle de chaque processus et traduisent les adresses en RAM physique.
- Les appels système (`syscalls`) constituent l'unique porte d'entrée contrôlée vers les ressources matérielles (fichiers, réseau, processus, mémoire).
- En production, distinguer la consommation CPU en espace utilisateur (`%usr`) et en espace noyau (`%sys`) permet d'orienter immédiatement le diagnostic (code applicatif vs E/S, syscalls ou contention noyau).

---

## Références

- Remzi H. Arpaci-Dusseau, Andrea C. Arpaci-Dusseau — *Operating Systems: Three Easy Pieces* (OSTEP), sections *Limited Direct Execution* et *Address Spaces*.
- Michael Kerrisk — *The Linux Programming Interface*, chapitres 2 (*Fundamental Concepts*) et 3 (*System Programming Concepts*).
- Pages de manuel Linux : `man 2 syscalls`, `man 2 intro`, `man 7 vdso`, `man 1 strace`, `man 8 vmstat`.
- Documentation du noyau Linux — *Memory Management* et *Out Of Memory Management* (`docs.kernel.org`).
