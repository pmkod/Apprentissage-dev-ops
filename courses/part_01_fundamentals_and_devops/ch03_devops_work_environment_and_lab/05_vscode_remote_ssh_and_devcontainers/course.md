# 3.5. Visual Studio Code et développement distant (Remote-SSH, Dev Containers)

> **Rattachement :** Partie 1 — Fondamentaux de l'informatique et du DevOps · Chapitre 3 — Environnement de travail et laboratoire DevOps local · Point `3.5` (`sources/table_of_contents.md`)

---

## 1. Intuition

En DevOps, le code et les configurations d'infrastructure (scripts Bash, playbooks Ansible, modules Terraform, Dockerfiles, manifestes Kubernetes) ciblent un environnement Linux équipé de versions précises d'outils CLI (`python3`, `shellcheck`, `ansible`, `terraform`, `kubectl`).

Travailler avec un éditeur local classique entraîne deux dysfonctionnements récurrents :
1. **Décalage entre le poste de développement et le serveur cible** : éditer un fichier localement puis le transférer via `scp`/`rsync` ralentit la boucle de test, casse l'auto-complétion liée aux binaires distants et introduit des problèmes de fins de ligne (`CRLF` vs `LF`) ou de permissions.
2. **Dérive d'environnement dans une équipe** : chaque ingénieur installe manuellement des versions différentes des outils sur son poste, produisant le classique échec de reproductibilité (« fonctionne sur mon poste, échoue en CI ou chez le collègue »).

Visual Studio Code résout ces deux problèmes via une architecture distribuée : **Remote-SSH** exécute le moteur d'édition directement sur le serveur Linux distant, et **Dev Containers** encapsule l'environnement complet d'outillage dans un conteneur versionné avec le dépôt Git.

---

## 2. Explication structurée

### 2.1. Architecture client-serveur de VS Code Remote

Contrairement à un éditeur distant qui monterait simplement des fichiers via SFTP, VS Code sépare son exécution en deux processus distincts :

```text
Poste local (macOS / Windows / Linux)                  Serveur Linux distant ou Conteneur
┌──────────────────────────────────────┐               ┌───────────────────────────────────────────┐
│ Interface utilisateur VS Code (UI)   │               │ vscode-server (Node.js)                   │
│ - Rendu éditeur, thèmes, raccourcis  │ ◀── SSH / ──▶ │ - Accès direct au système de fichiers     │
│ - Extensions UI uniquement           │     Docker    │ - Terminal intégré exécuté sur Linux      │
│                                      │     Socket    │ - Extensions language/linter (Bash, YAML) │
│                                      │               │ - Port forwarding automatique vers hôte   │
└──────────────────────────────────────┘               └───────────────────────────────────────────┘
```

Conséquences techniques directes :
- Les fichiers ne sont pas copiés sur le poste local : toutes les lectures, écritures, commandes Git et exécutions de terminaux s'effectuent **nativement sur Linux**.
- Les extensions d'analyse statique (`ShellCheck`, `YAML`, `Python`, `Terraform`) s'exécutent côté distant et utilisent exactement les binaires installés dans la VM ou le conteneur.
- Le transfert de ports (*Port Forwarding*) redirige automatiquement un service écoutant sur `127.0.0.1:8080` dans la VM ou le conteneur vers `localhost:8080` sur le poste local via le tunnel SSH, sans ouvrir de port sur l'interface réseau publique.

### 2.2. Remote-SSH vs Dev Containers : quand utiliser lequel ?

| Critère | Remote-SSH (`ms-vscode-remote.remote-ssh`) | Dev Containers (`ms-vscode-remote.remote-containers`) |
| :--- | :--- | :--- |
| **Cible d'exécution** | Serveur Linux ou VM locale (Lima, Multipass, UTM, WSL, cloud) | Conteneur OCI démarré par Docker/Podman selon `.devcontainer/devcontainer.json` |
| **Configuration requise** | Accès SSH valide (`~/.ssh/config`), `tar`/`curl`/`wget` et ~1 Go RAM libre sur la cible | Moteur de conteneurs local (Docker, Colima, OrbStack, Podman) |
| **Reproductibilité équipe** | Dépend de l'état de la VM (risque de dérive manuelle) | Très élevée : image, versions d'outils et extensions versionnées dans Git |
| **Cas d'usage idéal** | Administrer/déboguer une VM Linux, éditer des scripts directement sur un serveur de labo | Projets IaC, pipelines CI, scripts Python/Bash partagés en équipe |
| **Isolation système** | Isolation complète de la VM (`systemd`, noyau propre) | Isolation de conteneur (pas de `systemd` complet) |

### 2.3. Anatomie d'un fichier `.devcontainer/devcontainer.json`

La spécification ouverte **Development Containers** (`containers.dev`) définit un fichier JSON placé dans `.devcontainer/devcontainer.json` à la racine d'un dépôt Git. Ses champs principaux sont :
- `name` : nom lisible de l'environnement.
- `image` (ou `build.dockerfile`) : image de base épinglée (ex. `mcr.microsoft.com/devcontainers/base:debian-12`).
- `features` : modules déclaratifs ajoutant des outils précis (ex. Python, Docker-outside-of-Docker, CLI cloud) sans écrire un Dockerfile complexe.
- `postCreateCommand` : commande exécutée une fois à la création du conteneur (installation de dépendances de projet, vérifications).
- `remoteUser` : utilisateur **non-root** utilisé dans le conteneur (ex. `vscode`).
- `customizations.vscode.extensions` et `settings` : extensions et réglages VS Code installés automatiquement dans le conteneur (ex. `timonwong.shellcheck`, `redhat.vscode-yaml`, fin de ligne `LF`).

Un fichier complet et valide est fourni dans [`exercises/devcontainer.json`](./exercises/devcontainer.json).

---

## 3. Pratique / Laboratoire

> **Systèmes cibles :** poste local macOS/Windows/Linux avec VS Code installé ; VM Linux accessible via `~/.ssh/config` (Remote-SSH) ; moteur Docker/Colima/OrbStack (Dev Containers).

### 3.1. Se connecter à la VM de laboratoire avec Remote-SSH

1. Installer l'extension officielle `ms-vscode-remote.remote-ssh` (via l'interface ou en CLI) :

```bash
# Sur le poste local (si la commande `code` est dans le PATH)
code --install-extension ms-vscode-remote.remote-ssh
code --install-extension ms-vscode-remote.remote-containers
```

2. S'assurer que l'alias `lab-srv01` fonctionne dans un terminal standard (`ssh lab-srv01`), car Remote-SSH lit directement `~/.ssh/config`.
3. Ouvrir la palette de commandes VS Code (`Cmd+Shift+P` sur macOS, `Ctrl+Shift+P` sur Linux/Windows) → `Remote-SSH: Connect to Host...` → sélectionner `lab-srv01`.
4. Une fois connecté (indicateur `SSH: lab-srv01` en bas à gauche), ouvrir le terminal intégré (`Ctrl+\``) et vérifier que le shell s'exécute bien sur la VM :

```bash
hostname && uname -a && ps aux | grep vscode-server | head -n 5
```

En cas de blocage de la connexion Remote-SSH après une mise à jour de VS Code ou de saturation disque sur la VM, vérifier l'espace occupé par le serveur distant et, si nécessaire, le réinitialiser proprement :

```bash
# Sur la VM Linux (lecture seule) : vérifier la taille du répertoire ~/.vscode-server
du -sh ~/.vscode-server 2>/dev/null || echo "Aucun répertoire ~/.vscode-server"

# Depuis la palette VS Code (poste local) en cas de serveur bloqué :
# "Remote-SSH: Kill VS Code Server on Host..."
```

### 3.2. Valider et utiliser le modèle `devcontainer.json`

Le fichier [`exercises/devcontainer.json`](./exercises/devcontainer.json) définit un environnement DevOps Debian 12 non-root avec `git`, `python3`, `shellcheck`, `jq` et les extensions VS Code recommandées (YAML, ShellCheck, EditorConfig).

Validation syntaxique JSON en lecture seule (sur macOS ou Linux) :

```bash
python3 -m json.tool exercises/devcontainer.json > /dev/null && echo "JSON valide"
```

Pour l'utiliser dans un projet de laboratoire :
1. Copier le fichier dans `<mon-projet>/.devcontainer/devcontainer.json`.
2. Ouvrir `<mon-projet>` dans VS Code.
3. Exécuter dans la palette : `Dev Containers: Reopen in Container`.
4. Dans le terminal intégré du conteneur, vérifier l'utilisateur non-root et les outils présents :

```bash
id && git --version && python3 --version && shellcheck --version
```

---

## 4. Pièges courants, sécurité et compromis

1. **Consommation mémoire de `vscode-server` sur les petites VM** : le serveur VS Code + quelques extensions (Python, YAML, Terraform) consomme facilement **500 Mo à 1,5 Go de RAM**. Sur une VM de 512 Mo ou un serveur de production contraint, `vscode-server` peut déclencher l'*OOM killer* du noyau et tuer un service critique. **Règle d'exploitation :** ne jamais connecter VS Code Remote-SSH à un serveur de production ; réserver Remote-SSH aux VM de laboratoire ou de développement disposant d'au moins 2 Go de RAM.
2. **Ne jamais éditer un serveur de production en direct** : modifier des fichiers en production via Remote-SSH crée de la dérive de configuration (*configuration drift*) non tracée dans Git. Toute modification de production doit passer par Git + pipeline CI/CD ou outil IaC/Ansible.
3. **Montage implicite de l'agent SSH et de `~/.gitconfig` dans un Dev Container** : par défaut, VS Code transfère l'agent SSH et copie `~/.gitconfig` dans le conteneur. C'est pratique sur vos propres dépôts, mais dangereux si vous ouvrez un dépôt tiers non vérifié contenant un `postCreateCommand` malveillant (exécution automatique de code dans le conteneur ayant accès à votre agent SSH). Toujours inspecter `.devcontainer/devcontainer.json` et le `Dockerfile` associé **avant** d'accepter « Reopen in Container » (*Workspace Trust*).
4. **Permissions UID/GID sur les fichiers montés (Linux natif)** : si le conteneur tourne en `root` (`UID 0`) alors que l'utilisateur hôte a `UID 1000`, les fichiers créés dans le dossier monté appartiendront à `root` sur l'hôte. Toujours définir `"remoteUser": "vscode"` (qui correspond par défaut à l'UID 1000 et active `"updateRemoteUserUID": true`).
5. **Images non épinglées (`latest`)** : utiliser `:latest` dans `devcontainer.json` rompt la reproductibilité dans le temps. Épingler au minimum la version majeure/mineure de la distribution ou de l'image (ex. `debian-12` ou un digest SHA256).

---

## 5. Vérification

### Questions de compréhension

1. Pourquoi les extensions comme `ShellCheck` ou `Python` s'exécutent-elles côté `vscode-server` distant plutôt que sur le poste local en mode Remote-SSH ?
2. Quels deux risques opérationnels majeurs prend-on en connectant VS Code Remote-SSH directement à un serveur de production ?
3. Pourquoi faut-il inspecter `.devcontainer/devcontainer.json` avant d'ouvrir un dépôt Git externe dans un Dev Container ?

### Mini-exercice pratique

1. Lisez intégralement [`exercises/devcontainer.json`](./exercises/devcontainer.json) et identifiez : (a) l'image de base, (b) l'utilisateur d'exécution dans le conteneur, (c) la commande exécutée après création, et (d) les extensions VS Code déclarées.
2. Validez le fichier avec `python3 -m json.tool`.
3. Ajoutez (dans une copie de travail) une extension utile au parcours DevOps (ex. `ms-azuretools.vscode-docker` ou `hashicorp.terraform`) et revalidez le JSON.

---

## 6. À retenir

- VS Code Remote sépare l'**interface locale** du **serveur d'exécution distant (`vscode-server`)**, permettant d'éditer et d'exécuter nativement sur Linux.
- Utiliser **Remote-SSH** pour travailler confortablement sur une VM Linux de laboratoire (≥ 2 Go RAM), jamais sur un serveur de production.
- Utiliser **Dev Containers** (`.devcontainer/devcontainer.json`) pour versionner dans Git un environnement d'outillage DevOps reproductible, non-root et identique pour toute l'équipe.
- Vérifier systématiquement le contenu de `devcontainer.json` (`postCreateCommand`, montages, `runArgs`) avant d'ouvrir un dépôt non approuvé.

---

## Références

- Documentation officielle VS Code Remote - SSH : https://code.visualstudio.com/docs/remote/ssh
- Documentation officielle VS Code Developing inside a Container : https://code.visualstudio.com/docs/devcontainers/containers
- Spécification ouverte Development Containers : https://containers.dev/implementors/json_reference/
- Documentation VS Code Workspace Trust : https://code.visualstudio.com/docs/editor/workspace-trust
