# Chapitre 3 — Synthèse : Environnement de travail et laboratoire DevOps local

> **Rattachement :** Partie 1 — Fondamentaux de l'informatique et du DevOps · Chapitre 3 (`sources/table_of_contents.md`, points `3.1` à `3.7`)

---

## Vue d'ensemble du chapitre

Ce chapitre pose les fondations pratiques du poste de travail d'un ingénieur DevOps : disposer d'un environnement **Linux isolé et reproductible**, maîtriser le terminal et les sessions distantes résilientes (`tmux`), sécuriser les connexions SSH par cryptographie asymétrique, configurer un éditeur orienté développement distant (VS Code Remote-SSH / Dev Containers), initialiser Git proprement et structurer la documentation technique du laboratoire.

| Point | Sujet | Fiche de cours | Exercices / Modèles |
| :--- | :--- | :--- | :--- |
| **3.1** | Choix de l'environnement Linux local (VM, WSL2, conteneurs) | [`01_local_linux_env_options/course.md`](./01_local_linux_env_options/course.md) | Commandes Lima, Multipass, WSL2, KVM |
| **3.2** | Installation et prise en main d'un serveur Linux (Ubuntu Server / Debian) | [`02_ubuntu_debian_server_setup/course.md`](./02_ubuntu_debian_server_setup/course.md) | Checklist baseline serveur (`apt`, `sudo`, `ss`) |
| **3.3** | Terminaux, shells (Bash, Zsh), `tmux` et productivité CLI | [`03_terminals_shells_and_tmux/course.md`](./03_terminals_shells_and_tmux/course.md) | Sessions persistantes `tmux`, `~/.tmux.conf`, Readline |
| **3.4** | Configuration de SSH : clés asymétriques, `~/.ssh/config`, agent et sécurité | [`04_ssh_configuration_and_security/course.md`](./04_ssh_configuration_and_security/course.md) | [`exercises/ssh_config.example`](./04_ssh_configuration_and_security/exercises/ssh_config.example) |
| **3.5** | Visual Studio Code et développement distant (Remote-SSH, Dev Containers) | [`05_vscode_remote_ssh_and_devcontainers/course.md`](./05_vscode_remote_ssh_and_devcontainers/course.md) | [`exercises/devcontainer.json`](./05_vscode_remote_ssh_and_devcontainers/exercises/devcontainer.json) |
| **3.6** | Installation et configuration initiale de Git | [`06_git_installation_and_initial_config/course.md`](./06_git_installation_and_initial_config/course.md) | [`exercises/gitconfig.example`](./06_git_installation_and_initial_config/exercises/gitconfig.example) |
| **3.7** | Organisation d'un laboratoire local reproductible et documentation | [`07_reproducible_local_lab_and_docs/course.md`](./07_reproducible_local_lab_and_docs/course.md) | [`exercises/check_devops_env.sh`](./07_reproducible_local_lab_and_docs/exercises/check_devops_env.sh) |

---

## Antisèche rapide

### 1. Environnement Linux et serveur minimal
- **VM Linux** (Lima / Multipass / UTM sur macOS, WSL2 ou Hyper-V sur Windows, KVM/QEMU sur Linux) pour l'administration système (`systemd`, noyau, pare-feu, stockage). **Conteneurs** pour les services applicatifs et environnements d'outillage.
- **Premier démarrage Ubuntu/Debian** : `sudo apt update && sudo apt upgrade -y`, utilisateur non-root dans le groupe `sudo`, contrôle d'exposition réseau via `sudo ss -tulnp` et vérification de `/var/run/reboot-required`.

### 2. Productivité CLI et sessions persistantes
- **GNU Readline** : `Ctrl+R` (recherche historique), `Ctrl+A` / `Ctrl+E` (début / fin de ligne), `Ctrl+W` (effacer mot précédent), `Alt+.` (dernier argument de la commande précédente).
- **`tmux` sur serveur distant** : `tmux new -s ops`, détacher `Ctrl+B` puis `d`, lister `tmux ls`, rattacher `tmux attach -t ops`. Toujours exécuter `tmux` **sur le serveur distant** pour survivre à une coupure SSH.

### 3. SSH, VS Code et Git
- **Clé recommandée** : `ssh-keygen -t ed25519 -a 100 -C "contexte@hote" -f ~/.ssh/id_ed25519_lab`.
- **Permissions strictes** : `700` sur `~/.ssh`, `600` sur clés privées, `~/.ssh/config` et `authorized_keys`.
- **Rebond bastion** : privilégier `ProxyJump` plutôt que `ForwardAgent yes` ; fixer `IdentitiesOnly yes`.
- **Durcissement `sshd`** : toujours exécuter `sudo sshd -t` avant `sudo systemctl reload ssh` et garder une session SSH active ouverte jusqu'à validation dans un second terminal.
- **VS Code Remote** : Remote-SSH réservé aux VM de dev/lab (≥ 2 Go RAM), jamais en production ; Dev Containers (`.devcontainer/devcontainer.json`) pour partager un environnement non-root reproductible.
- **Git initial** : `init.defaultBranch = main`, `pull.ff = only`, `fetch.prune = true`, `core.autocrlf = input` (Linux/macOS), signature SSH (`gpg.format = ssh`, Git ≥ 2.34) et `git config --list --show-origin` pour diagnostiquer les surcharges.

---

## Checklist de validation avant de passer à la Partie 2 (Linux, réseaux et services)

- [ ] **Environnement Linux opérationnel** : vous disposez d'au moins une VM Linux (Ubuntu Server LTS ou Debian Stable) sans interface graphique, que vous savez démarrer, arrêter et détruire proprement.
- [ ] **Compte non-root + `sudo`** : vous vous connectez à votre VM via un compte standard capable d'élever ses privilèges avec `sudo`, et vous avez vérifié ses ressources (`free -h`, `df -h`, `ip -br a`, `sudo ss -tulnp`).
- [ ] **Connexion SSH par clé Ed25519** : vous vous connectez à votre VM sans mot de passe via un alias court dans `~/.ssh/config` (`IdentitiesOnly yes`), avec `ssh-agent` actif et des permissions strictes (`700` / `600`).
- [ ] **Session `tmux` maîtrisée** : vous savez créer, scinder, détacher et rattacher une session `tmux` sur la VM distante.
- [ ] **Git configuré et vérifié** : votre identité (`user.name`, `user.email`), la branche `main`, les fins de ligne `LF` et `~/.gitignore_global` sont en place.
- [ ] **Diagnostic validé** : le script [`check_devops_env.sh`](./07_reproducible_local_lab_and_docs/exercises/check_devops_env.sh) s'exécute sans erreur sur votre poste et confirme la présence des outils fondamentaux.
- [ ] **Documentation initialisée** : votre espace de laboratoire est organisé et vous savez distinguer quand rédiger un README, un runbook, un ADR ou un postmortem sans blâme.

**Prochaine étape :** Partie 2 — Administration système Linux, réseaux et services · Chapitre 4 (`Linux — Fondamentaux`).
