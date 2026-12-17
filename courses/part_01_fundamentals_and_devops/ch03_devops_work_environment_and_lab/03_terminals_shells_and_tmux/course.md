# 3.3. Terminaux, shells (Bash, Zsh), multiplexeurs (`tmux`) et productivité en ligne de commande

> **Rattachement :** Partie 1 — Fondamentaux de l'informatique et du DevOps · Chapitre 3 — Environnement de travail et laboratoire DevOps local · Point `3.3` (`sources/table_of_contents.md`)

---

## 1. Intuition

Un ingénieur DevOps passe une grande partie de son temps en ligne de commande, à la fois sur son poste local et connecté en SSH à des serveurs distants. Deux problèmes pratiques surviennent rapidement sans maîtrise de cet environnement :
1. **Perte de session et d'opérations en cours** : si la connexion Wi-Fi ou VPN coupe pendant une mise à jour serveur, une migration de base de données ou un transfert long lancé directement dans un shell SSH, le noyau envoie le signal `SIGHUP` au shell et tue les processus fils en cours d'exécution.
2. **Lenteur et erreurs de saisie** : retaper manuellement des commandes longues, naviguer caractère par caractère ou jongler entre 8 onglets sans organisation augmente la charge cognitive et le risque d'exécuter une commande dans la mauvaise fenêtre (ex. production au lieu de staging).

Comprendre la séparation entre émulateur de terminal, shell et multiplexeur (`tmux`) résout ces deux problèmes de façon fiable et portable sur n'importe quel système Unix/Linux.

---

## 2. Explication structurée

### 2.1. Émulateur de terminal vs Shell vs Multiplexeur

Ces trois couches logicielles ont des rôles strictement distincts :

```text
[ Émulateur de terminal ]  ──▶  [ Pseudo-terminal (PTY) ]  ──▶  [ Multiplexeur (tmux) ]  ──▶  [ Shell (Bash / Zsh) ]
  (Ghostty, iTerm2,               Interface caractère             Serveur en arrière-plan      Interpréteur de commandes
   WezTerm, Windows               gérée par le noyau              qui survit à la perte        qui lance les processus
   Terminal, GNOME Term)          (/dev/pts/N)                    de connexion SSH             (ls, git, kubectl, etc.)
```

- **Émulateur de terminal** : application graphique locale qui capture les frappes clavier, les envoie au pseudo-terminal (PTY) et affiche les séquences ANSI/UTF-8 renvoyées. Il s'exécute sur votre poste de travail.
- **Shell (Bash, Zsh, Dash)** : programme en espace utilisateur qui lit les commandes, effectue les expansions (variables, globbing, pipelines), gère les tâches (*job control*) et appelle `fork()`/`execve()` pour lancer les programmes demandés.
  - **Bash** (*Bourne Again SHell*) : shell interactif et de scripting par défaut sur la quasi-totalité des serveurs Linux (Ubuntu, Debian, RHEL). Indispensable pour écrire des scripts portables (`#!/usr/bin/env bash`).
  - **Zsh** : shell par défaut sur macOS depuis Catalina ; propose une complétion contextuelle très riche en interactif, tout en restant proche de la syntaxe POSIX/Bash pour l'usage courant.
- **Multiplexeur de terminal (`tmux`)** : architecture **client-serveur** sur la machine où il est lancé (souvent le serveur Linux distant). Le serveur `tmux` héberge des **sessions**, découpées en **fenêtres** (*windows*, équivalent d'onglets) elles-mêmes divisées en **panneaux** (*panes*, écrans scindés). Si le client SSH se déconnecte, le serveur `tmux` continue de tourner ; il suffit de se reconnecter en SSH et de rattacher la session (`tmux attach`).

### 2.2. Fichiers d'initialisation du shell (login vs interactif)

Comprendre quels fichiers sont lus évite des heures de diagnostic sur une variable `PATH` manquante :
- **Shell de connexion (*login shell*, ex. session SSH)** :
  - Bash lit `/etc/profile`, puis le premier fichier trouvé parmi `~/.bash_profile`, `~/.bash_login`, `~/.profile` (sur Ubuntu/Debian, `~/.profile` source généralement `~/.bashrc`).
  - Zsh lit `/etc/zprofile`, `~/.zprofile`, `/etc/zshrc`, `~/.zshrc`.
- **Shell interactif non-login (ex. nouveau panneau `tmux` ou terminal graphique Linux)** :
  - Bash lit `/etc/bash.bashrc` et `~/.bashrc`.
  - Zsh lit `/etc/zshrc` et `~/.zshrc`.

### 2.3. Raccourcis d'édition ligne de commande (mode Emacs / GNU Readline)

Disponibles nativement dans Bash, Zsh, Python REPL et la plupart des CLI Unix :

| Raccourci | Action | Utilité concrète |
| :--- | :--- | :--- |
| `Ctrl+A` / `Ctrl+E` | Aller au début / à la fin de la ligne | Ajouter `sudo ` au début ou ` \| less` à la fin |
| `Ctrl+W` | Supprimer le mot précédent | Corriger un argument sans marteler Retour arrière |
| `Ctrl+U` / `Ctrl+K` | Effacer du curseur au début / à la fin de ligne | Nettoyer une commande mal engagée |
| `Ctrl+R` | Recherche incrémentale inverse dans l'historique | Retrouver une commande complexe tapée hier |
| `Alt+.` (ou `Esc` puis `.`) | Insérer le dernier argument de la commande précédente | Enchaîner `mkdir /tmp/lab` puis `cd <Alt+.>` |
| `Ctrl+L` | Nettoyer l'affichage du terminal (sans perdre l'historique) | Alternative rapide à `clear` |
| `Ctrl+C` / `Ctrl+D` | Envoyer `SIGINT` (interrompre) / EOF (fermer le shell) | Stopper un processus bloqué ou quitter proprement |
| `Ctrl+Z` + `bg`/`fg` | Suspendre (`SIGTSTP`) puis reprendre en arrière/avant-plan | Mettre en pause un éditeur pour lancer une commande |

---

## 3. Pratique / Laboratoire

> **Système cible :** VM Ubuntu/Debian (pour `tmux` et Bash) ou poste local macOS/Linux.

### 3.1. Maîtriser l'essentiel de `tmux` sur serveur distant

Par défaut, toutes les commandes internes de `tmux` commencent par le préfixe **`Ctrl+B`**, relâché, puis la touche d'action.

```bash
# 1. Créer une nouvelle session nommée "ops" (à exécuter sur le serveur distant)
tmux new-session -s ops

# 2. Dans tmux, lancer une tâche longue (exemple sûr : affichage de l'heure toutes les 2 s)
while true; do date -Iseconds; sleep 2; done

# 3. Se détacher sans arrêter la tâche : appuyer sur Ctrl+B puis d
#    (le shell parent réapparaît, la session "ops" tourne toujours en arrière-plan)

# 4. Lister les sessions actives sur le serveur
tmux list-sessions

# 5. Se rattacher à la session (même après déconnexion/reconnexion SSH)
tmux attach-session -t ops

# 6. Arrêter la boucle (Ctrl+C) puis quitter la session (exit)
```

Commandes `tmux` les plus utilisées (après le préfixe `Ctrl+B`) :

| Séquence | Action |
| :--- | :--- |
| `Ctrl+B` puis `d` | Détacher le client (la session reste vivante) |
| `Ctrl+B` puis `c` | Créer une nouvelle fenêtre (*window*) |
| `Ctrl+B` puis `n` / `p` / `0-9` | Passer à la fenêtre suivante / précédente / numéro N |
| `Ctrl+B` puis `,` | Renommer la fenêtre courante (ex. `logs`, `deploy`) |
| `Ctrl+B` puis `%` | Scinder verticalement (gauche / droite) |
| `Ctrl+B` puis `"` | Scinder horizontalement (haut / bas) |
| `Ctrl+B` puis flèches | Naviguer entre les panneaux |
| `Ctrl+B` puis `z` | Zoomer / dézoomer temporairement le panneau actif |
| `Ctrl+B` puis `[` | Entrer en mode copie/défilement (`q` pour quitter, `/` pour chercher) |

### 3.2. Configuration minimale et portable de `~/.tmux.conf` (exemple pour VM)

```tmux
# Activer la souris pour redimensionner les panneaux et faire défiler l'historique
set -g mouse on

# Augmenter la taille du tampon de défilement (par défaut 2000 lignes)
set -g history-limit 20000

# Numéroter les fenêtres et panneaux à partir de 1 (plus ergonomique sur le clavier)
set -g base-index 1
setw -g pane-base-index 1

# Afficher explicitement le nom d'hôte dans la barre de statut (réduit les erreurs de cible)
set -g status-right '#H | %Y-%m-%d %H:%M'
```

### 3.3. Durcir et enrichir l'historique Bash (dans `~/.bashrc` de la VM)

```bash
# Ne pas enregistrer les commandes commençant par un espace ni les doublons consécutifs
export HISTCONTROL=ignorespace:ignoredups

# Conserver un historique suffisant avec horodatage ISO 8601
export HISTSIZE=10000
export HISTFILESIZE=20000
export HISTTIMEFORMAT='%F %T '

# Ajouter à l'historique au lieu de l'écraser lors de la fermeture de plusieurs shells
shopt -s histappend
```

---

## 4. Pièges courants, sécurité et compromis

1. **Enregistrer des secrets dans `~/.bash_history` ou `~/.zsh_history`** : passer un mot de passe ou un jeton API en argument d'une commande (`curl -H "Authorization: Bearer ..."` ou `mysql -pMotDePasse`) l'inscrit en clair sur disque dans l'historique (et le rend visible via `ps aux` aux autres utilisateurs locaux). Préférer les variables d'environnement chargées depuis un fichier protégé (`chmod 600`), les invites interactives ou les fichiers de configuration dédiés. Si une commande sensible doit ponctuellement être saisie, l'option `HISTCONTROL=ignorespace` évite l'enregistrement lorsqu'elle commence par un espace — sans toutefois la masquer dans `ps`.
2. **Surcharge de plugins shell (Oh My Zsh lourd)** : empiler des dizaines de plugins ralentit le démarrage de chaque shell (plusieurs centaines de millisecondes) et crée une dépendance à des alias non standards absents sur les serveurs de production. Garder une configuration shell sobre et maîtriser les commandes natives POSIX/Bash.
3. **Confondre `tmux` local et `tmux` distant** : lancer `tmux` uniquement sur son poste local ne protège PAS un processus distant si le lien SSH coupe (le processus SSH local reste ouvert dans le `tmux` local, mais la connexion TCP vers le serveur distant tombe). Pour protéger une opération sur un serveur, **`tmux` doit tourner sur le serveur distant**.
4. **Synchronisation de panneaux (`synchronize-panes`)** : `tmux` permet d'envoyer les frappes simultanément dans tous les panneaux d'une fenêtre. Utile en diagnostic contrôlé, mais dangereux en écriture : une faute de frappe s'applique sur tous les serveurs en parallèle. Pour administrer plusieurs machines, préférer Ansible (Partie 6).

---

## 5. Vérification

### Questions de compréhension

1. Quelle est la différence exacte entre un émulateur de terminal, un shell et un multiplexeur comme `tmux` ?
2. Pourquoi lancer `tmux` sur votre machine locale ne suffit-il pas à empêcher l'interruption d'un `apt upgrade` lancé en SSH sur un serveur distant en cas de coupure réseau ?
3. Quel risque de sécurité présente l'historique du shell et quelles pratiques réduisent ce risque ?

### Mini-exercice pratique

Dans votre VM Ubuntu/Debian :
1. Lancez une session `tmux` nommée `lab-check`.
2. Scindez la fenêtre en deux panneaux (`Ctrl+B` puis `%`). Dans le panneau de gauche, affichez l'utilisation mémoire en continu (`vmstat 2`). Dans le panneau de droite, exécutez `uptime` et `df -h`.
3. Détachez la session (`Ctrl+B` puis `d`), vérifiez qu'elle apparaît dans `tmux ls`, rattachez-vous (`tmux attach -t lab-check`), puis fermez proprement les deux panneaux (`Ctrl+C` puis `exit`).

---

## 6. À retenir

- Séparer mentalement **émulateur de terminal** (affichage local), **shell** (interprétation de commandes) et **multiplexeur** (`tmux`, persistance de sessions).
- Sur serveur distant en SSH, toujours lancer les opérations longues ou critiques (mises à jour, migrations, dumps) dans une session **`tmux` hébergée sur le serveur**.
- Maîtriser les raccourcis GNU Readline (`Ctrl+R`, `Ctrl+A`, `Ctrl+E`, `Ctrl+W`, `Alt+.`) améliore la vitesse et la fiabilité sur **tous** les serveurs Linux sans aucun plugin requis.
- Protéger l'historique du shell : ne jamais passer de secrets en clair en argument de ligne de commande.

---

## Références

- Manuel officiel GNU Bash : https://www.gnu.org/software/bash/manual/
- Documentation officielle `tmux` (wiki et man page) : https://github.com/tmux/tmux/wiki et `man 1 tmux`
- Manuel GNU Readline : https://tiswww.case.edu/php/chet/readline/rluserman.html
- *The Linux Command Line* (William Shotts, 2e éd.) — fonctionnement du shell, historique et édition de ligne de commande.
