# 3.6. Installation et configuration initiale de Git

> **Rattachement :** Partie 1 — Fondamentaux de l'informatique et du DevOps · Chapitre 3 — Environnement de travail et laboratoire DevOps local · Point `3.6` (`sources/table_of_contents.md`)

---

## 1. Intuition

En DevOps, **Git** est le système d'enregistrement central non seulement pour le code applicatif, mais aussi pour les scripts d'administration, les Dockerfiles, les pipelines CI/CD, le code Terraform/OpenTofu, les playbooks Ansible, les manifestes Kubernetes et les runbooks d'exploitation.

Une installation par défaut de Git sans configuration initiale engendre des incidents évitables dès les premiers commits :
1. **Identité d'auteur erronée ou manquante** : commits attribués à `root@ubuntu-vm` ou à une adresse personnelle sur un dépôt professionnel.
2. **Incohérences multi-plateformes** : corruption silencieuse des scripts Bash par des fins de ligne Windows (`CRLF` → erreur `/usr/bin/env: 'bash\r': No such file or directory` sur Linux).
3. **Historique illisible et fusions non maîtrisées** : nom de branche par défaut divergent (`master` vs `main`), avertissements récurrents lors de `git pull` faute de stratégie définie (`merge` vs `rebase`), et branches distantes supprimées jamais nettoyées localement.

Avant d'étudier les workflows Git avancés en Partie 3, il faut installer une version récente de Git et établir une configuration initiale propre, sûre et reproductible.

---

## 2. Explication structurée

### 2.1. Hiérarchie des niveaux de configuration Git

Git charge sa configuration selon trois portées ordonnées par priorité croissante (la plus spécifique l'emporte) :

| Portée (`flag`) | Fichier cible (Linux / macOS) | Rôle principal |
| :--- | :--- | :--- |
| `--system` | `/etc/gitconfig` | Réglages communs à tous les comptes de la machine (rarement modifié manuellement) |
| `--global` | `~/.gitconfig` (ou `~/.config/git/config`) | Réglages personnels de l'utilisateur pour tous ses dépôts |
| `--local` | `<depot>/.git/config` | Surcharges spécifiques à un dépôt précis (ex. identité, dépôt distant `origin`) |

La commande `git config --list --show-origin` affiche l'ensemble des valeurs effectives ainsi que le chemin exact du fichier qui définit chaque paramètre.

### 2.2. Paramètres essentiels dès l'initialisation

- **Identité (`user.name`, `user.email`)** : inscrite de façon immuable dans les métadonnées de chaque commit. Sur un poste partagé entre projets personnels et professionnels, la directive **`includeIf`** permet d'appliquer automatiquement une configuration spécifique selon le répertoire (ex. `~/work/`).
- **Branche par défaut (`init.defaultBranch = main`)** : aligne `git init` sur la convention actuelle de GitHub, GitLab et des outils modernes.
- **Stratégie de synchronisation (`pull.rebase = true` ou `pull.ff = only`)** : évite les commits de fusion automatiques accidentels (« Merge branch 'main' of ... ») lors d'un simple `git pull`. `pull.ff = only` est le choix le plus conservateur (refuse toute divergence implicite et force une décision explicite).
- **Nettoyage des références distantes (`fetch.prune = true`)** : supprime automatiquement les références locales `origin/<branche>` lorsque la branche a été supprimée sur le serveur.
- **Fins de ligne (`core.autocrlf`)** :
  - Sur **Linux et macOS** : `core.autocrlf = input` convertit d'éventuels `CRLF` en `LF` au commit sans toucher aux fichiers à l'extraction.
  - Sur **Windows** : `core.autocrlf = true` (ou mieux, imposer `eol=lf` via un fichier `.gitattributes` versionné dans le dépôt, surtout pour les fichiers `*.sh`).
- **Fichier d'exclusion global (`core.excludesFile`)** : pointe vers `~/.gitignore_global` pour ignorer les artefacts propres à l'OS ou à l'éditeur (`.DS_Store`, `Thumbs.db`, `*.swp`) sans polluer le `.gitignore` partagé de chaque projet.
- **Signature cryptographique des commits via SSH (`gpg.format = ssh`)** : depuis Git 2.34+, il est possible de signer ses commits directement avec sa clé Ed25519 SSH existante (`commit.gpgsign = true`), sans avoir à gérer un trousseau GPG complet. Cela prouve cryptographiquement l'auteur du commit sur GitHub/GitLab.

Un modèle complet, commenté et prêt à être adapté est disponible dans [`exercises/gitconfig.example`](./exercises/gitconfig.example).

---

## 3. Pratique / Laboratoire

> **Systèmes cibles :** Ubuntu/Debian (VM de labo), macOS et Windows.
> **Avertissement :** les commandes `git config --global` écrivent dans `~/.gitconfig`. Ne les exécutez sur votre poste principal que si vous souhaitez effectivement modifier votre configuration globale ; sinon testez dans la VM de labo.

### 3.1. Installation de Git

```bash
# Ubuntu / Debian (VM de laboratoire)
sudo apt update && sudo apt install -y git

# macOS (via Homebrew — version plus récente que celle des Xcode Command Line Tools)
brew install git

# Vérifier la version installée (recommandé : Git >= 2.34 pour la signature SSH)
git --version
```

### 3.2. Configuration initiale minimale recommandée (dans la VM de labo)

```bash
# 1. Identité (adapter avec vos propres nom et email)
git config --global user.name "Alex Martin"
git config --global user.email "alex.martin@example.com"

# 2. Comportements standards sûrs
git config --global init.defaultBranch main
git config --global core.editor "vim"
git config --global core.autocrlf input
git config --global pull.ff only
git config --global fetch.prune true
git config --global diff.algorithm histogram
git config --global core.excludesFile ~/.gitignore_global
```

### 3.3. Créer un fichier `~/.gitignore_global` minimal

```bash
cat <<'EOF' > ~/.gitignore_global
# Artefacts système et éditeurs (ne doivent pas figurer dans les dépôts)
.DS_Store
Thumbs.db
*.swp
*.swo
*~
EOF
```

### 3.4. Activer la signature des commits avec une clé SSH (Git >= 2.34)

```bash
# Configurer Git pour signer avec une clé publique Ed25519 (sans toucher au système existant si testé en VM)
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519_git.pub
git config --global commit.gpgsign true
```

Il suffit ensuite de déclarer la même clé publique comme *Signing Key* dans les paramètres de votre compte GitHub ou GitLab (distinctement de la *Authentication Key*).

### 3.5. Inspection en lecture seule de la configuration active

```bash
# Afficher chaque directive active et le fichier dont elle provient
git config --list --show-origin

# Tester la validité du modèle fourni sans modifier votre ~/.gitconfig réel
GIT_CONFIG_GLOBAL=exercises/gitconfig.example git config --list --global
```

---

## 4. Pièges courants, sécurité et compromis

1. **Commiter des secrets ou fichiers `.env` par erreur** : Git conserve chaque objet dans son historique, même après un `git rm` dans un commit ultérieur. Un secret poussé sur un dépôt distant doit être considéré comme **immédiatement compromis et révoqué** (rotation de clé/mot de passe), avant même de réécrire l'historique. Ne jamais se reposer uniquement sur `~/.gitignore_global` pour les secrets : utiliser un `.gitignore` de projet strict + détection automatique pré-commit (Partie 3 et Partie 8).
2. **Stocker des jetons HTTPS en clair avec `credential.helper = store`** : cette option écrit vos identifiants/PAT en clair dans `~/.git-credentials` (texte brut). Préférer **SSH avec clé Ed25519 + `ssh-agent`**, ou à défaut un gestionnaire sécurisé OS (`osxkeychain` sur macOS, `manager` / GCM sur Windows, `libsecret` sur Linux).
3. **Scripts Bash cassés par des fins de ligne `CRLF`** : un script édité sous Windows sans configuration `LF` échoue sur Linux lors de l'interprétation du *shebang* (`#!/usr/bin/env bash\r`). Solution robuste en équipe : ajouter un fichier `.gitattributes` à la racine du dépôt contenant `* text=auto eol=lf` et `*.sh text eol=lf`.
4. **Oublier la séparation d'identité pro / perso** : commiter sur un dépôt d'entreprise avec une adresse personnelle (ou inversement) complique l'audit et les politiques de conformité. Utiliser `[includeIf "gitdir:~/work/"]` dans `~/.gitconfig` pour basculer automatiquement `user.email` et `user.signingkey`.
5. **Compromis `pull.ff = only` vs `pull.rebase = true`** : `pull.rebase = true` maintient un historique linéaire automatiquement, mais peut surprendre un débutant lors d'un conflit de rebase. `pull.ff = only` garantit qu'un `git pull` n'altère jamais silencieusement vos commits locaux : en cas de divergence, Git s'arrête et vous choisissez explicitement `git pull --rebase` ou `git pull --no-ff`.

---

## 5. Vérification

### Questions de compréhension

1. Si `user.email` est défini à la fois dans `~/.gitconfig` et dans `<depot>/.git/config`, quelle valeur Git utilise-t-il lors d'un commit dans `<depot>`, et quelle commande permet de le vérifier ?
2. Pourquoi l'option `credential.helper = store` est-elle déconseillée en environnement professionnel ?
3. Quelle différence y a-t-il entre le `.gitignore` d'un projet et `~/.gitignore_global` ? Donnez un exemple de fichier appartenant à chacun.

### Mini-exercice pratique

Sans modifier votre `~/.gitconfig` réel, inspectez le modèle [`exercises/gitconfig.example`](./exercises/gitconfig.example) en exécutant :

```bash
GIT_CONFIG_GLOBAL=./exercises/gitconfig.example git config --list --global --show-origin
```

Vérifiez dans la sortie :
1. La branche par défaut (`init.defaultbranch`).
2. La stratégie `pull.ff` et `fetch.prune`.
3. L'algorithme de diff configuré (`diff.algorithm`).

---

## 6. À retenir

- Configurer Git **avant** le premier commit : identité (`user.name`, `user.email`), `init.defaultBranch = main`, `core.autocrlf = input` (Linux/macOS), `pull.ff = only`, `fetch.prune = true` et `~/.gitignore_global`.
- Utiliser `git config --list --show-origin` pour diagnostiquer toute surcharge de configuration entre `--system`, `--global` et `--local`.
- Privilégier **SSH (Ed25519)** pour l'authentification vers les forges Git et pour la **signature des commits** (`gpg.format = ssh`, Git >= 2.34).
- Séparer les identités personnelle et professionnelle via `includeIf` et ne jamais stocker de secrets ni d'identifiants en clair dans Git ou `~/.git-credentials`.

---

## Références

- Documentation officielle Git — `git-config` : https://git-scm.com/docs/git-config
- Livre officiel *Pro Git* (Scott Chacon, Ben Straub, 2e éd., librement accessible) — Chapitre 1.6 *First-Time Git Setup* et Chapitre 8.1 *Git Configuration* : https://git-scm.com/book/en/v2
- Documentation Git — signature SSH des commits : `man 1 git-config` (`gpg.format`, `user.signingKey`)
- Documentation GitHub — Signing commits with SSH : https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification
