# 2.5. Différences techniques entre Linux, macOS et Windows

> **Rattachement au programme**
> - **Partie 1** : Fondamentaux de l'informatique et du DevOps
> - **Chapitre 2** : Fondamentaux des systèmes informatiques
> - **Point du sommaire** : `2.5. Différences techniques entre Linux, macOS et Windows`

---

## 1. Intuition

Un ingénieur DevOps écrit souvent du code, des scripts Bash, des Dockerfiles et des manifestes sur un poste de travail **macOS** ou **Windows**, mais déploie en quasi-totalité ses services, pipelines CI/CD et conteneurs sur des serveurs **Linux**.

Ignorer les différences architecturales entre ces trois systèmes provoque des erreurs quotidiennes en équipe : scripts cassés entre GNU `sed`/`stat` (Linux) et BSD `sed`/`stat` (macOS), fins de ligne `CRLF` (`\r\n`) sous Windows faisant échouer les scripts Bash dans un conteneur Linux, bugs silencieux liés à l'insensibilité à la casse d'APFS ou NTFS, ou mécompréhension de la raison pour laquelle Docker Desktop nécessite une machine virtuelle Linux sur macOS et Windows.

---

## 2. Explication structurée

### 2.1. Comparaison architecturale noyau et espace utilisateur

| Dimension | Linux (Ubuntu, Debian, RHEL/Rocky, Alpine) | macOS (Apple Silicon / Intel) | Windows (10/11, Windows Server) |
| :--- | :--- | :--- | :--- |
| **Noyau** | Linux (monolithique modulaire, open source) | **XNU** (hybride : Mach + couches BSD/FreeBSD + I/O Kit) | **Windows NT** (hybride) |
| **Conformité POSIX** | Très élevée (Linux/POSIX) | Certifié UNIX 03 (Single UNIX Specification) | Non POSIX nativement (API Win32 / NT ; Linux via **WSL2**) |
| **Outils CLI par défaut** | **GNU coreutils** (ou BusyBox sur Alpine) | **BSD userland** (FreeBSD/OpenBSD anciens ou adaptés) | PowerShell, `cmd.exe` (outils POSIX via Git Bash ou WSL2) |
| **Gestionnaire de services** | `systemd` (majoritaire), OpenRC (Alpine) | `launchd` (`launchctl`) | Service Control Manager (`sc.exe`, PowerShell `Get-Service`) |
| **Système de fichiers par défaut** | `ext4`, `XFS`, `Btrfs` | `APFS` | `NTFS`, `ReFS` |
| **Sensibilité à la casse (FS)** | **Sensible** (`App.py` ≠ `app.py`) | **Insensible** par défaut (préserve la casse) | **Insensible** par défaut (configurable par répertoire) |
| **Fins de ligne texte** | `LF` (`\n`) | `LF` (`\n`) | `CRLF` (`\r\n`) historiquement |
| **Séparateur de chemin** | `/` (arborescence unique) | `/` (arborescence unique) | `\` (lettres de lecteurs `C:\`, `D:\`) |
| **Pseudo-FS système** | `/proc`, `/sys` (exposition directe du noyau) | Absent (remplacé par `sysctl`, `ioreg`, API Mach) | Registre Windows + WMI/CIM + Performance Counters |
| **Conteneurs Linux natifs** | **Oui** (namespaces + cgroups natifs dans le noyau) | **Non** (nécessite une VM Linux : Lima, Colima, OrbStack, Docker Desktop) | **Non** (conteneurs Windows natifs possibles ; conteneurs Linux via VM **WSL2** / Hyper-V) |

### 2.2. Différences critiques d'exécution pour le DevOps

1. **GNU vs BSD en ligne de commande (Linux vs macOS)** :
   - `sed -i 's/a/b/' fichier` fonctionne sur GNU `sed` (Linux), mais échoue sur BSD `sed` (macOS) qui attend un argument d'extension obligatoire (`sed -i '' 's/a/b/' fichier`).
   - `stat -c '%i %s' fichier` (GNU/Linux) correspond à `stat -f '%i %z' fichier` (BSD/macOS).
   - `date -d "2026-01-01"` (GNU/Linux) correspond à `date -j -f "%Y-%m-%d" "2026-01-01"` (BSD/macOS).
   - `readlink -f`, `grep -P` (PCRE) et `xargs -r` diffèrent ou manquent selon la version BSD de macOS.
   - `bash` livré par Apple sur macOS reste figé en version `3.2` (pour des raisons de licence GPLv3) ; les tableaux associatifs (`declare -A`) et syntaxe Bash 4+/5+ échouent avec `/bin/bash` sur macOS. Le shell interactif par défaut de macOS est `zsh`.

2. **Systèmes de fichiers et sensibilité à la casse** :
   - Sur macOS (APFS insensible à la casse par défaut) ou Windows (NTFS), un import Python ou un chemin `import Config` résout sans erreur un fichier nommé `config.py`. Dès que le code est exécuté dans un pipeline CI ou un conteneur Linux (`ext4`/`overlayfs`), l'exécution échoue avec `ModuleNotFoundError` ou `FileNotFoundError`.

3. **Fins de ligne `CRLF` vs `LF`** :
   - Si un script shell contenant un *shebang* `#!/usr/bin/env bash` est enregistré en `CRLF` sous Windows, le noyau Linux interprète `\r` comme faisant partie du nom de l'interpréteur (`bash\r`) et renvoie l'erreur classique : `/usr/bin/env: 'bash\r': No such file or directory`.

4. **Exécution de conteneurs sur macOS et Windows** :
   - Un conteneur Linux est un ensemble de processus isolés par des fonctionnalités propres au **noyau Linux** (namespaces, cgroups, overlayfs, seccomp).
   - Ni le noyau XNU (macOS) ni le noyau Windows NT n'implémentent l'ABI des appels système Linux pour les conteneurs.
   - Sur **macOS**, les outils comme Docker Desktop, Colima, Lima ou OrbStack démarrent une **machine virtuelle Linux légère** via le framework Apple `Virtualization.framework` (hyperviseur natif) ; la CLI `docker` sur macOS communique avec le démon Docker à l'intérieur de cette VM Linux via un socket Unix ou virtio-vsock.
   - Sur **Windows**, **WSL2** (*Windows Subsystem for Linux 2*) exécute un véritable noyau Linux maintenu par Microsoft dans une VM légère gérée par Hyper-V (contrairement à WSL1 qui traduisait les syscalls Linux en syscalls NT).

5. **Format des exécutables binaires et bibliothèques dynamiques** :
   - **Linux** : format **ELF** (`.so` pour les bibliothèques partagées, `glibc` sur Debian/Ubuntu/RHEL vs `musl` sur Alpine).
   - **macOS** : format **Mach-O** (`.dylib`).
   - **Windows** : format **PE** (*Portable Executable*, `.exe`, `.dll`).
   Un binaire compilé pour macOS ARM64 ne peut pas s'exécuter dans un conteneur Linux ARM64 malgré une architecture CPU identique, car le format binaire (Mach-O vs ELF) et l'ABI des appels système diffèrent totalement.

---

## 3. Pratique / Laboratoire

Toutes les commandes ci-dessous sont en **lecture seule** et permettent d'observer l'environnement exact sur lequel vous travaillez.

### 3.1. Identifier l'OS, le noyau, le shell et les utilitaires

**Sous Linux et macOS :**
```bash
# Noyau et architecture
uname -a

# Version de Bash disponible (souvent 5.x sur Linux, 3.2 sur /bin/bash macOS)
/bin/bash --version | head -n 1

# Identifier si l'utilitaire stat est GNU (Linux) ou BSD (macOS)
stat --version 2>/dev/null | head -n 1 || echo "stat BSD (macOS) : pas d'option --version"
```

**Sous Windows (PowerShell) :**
```powershell
# Version du noyau Windows NT et architecture
[System.Environment]::OSVersion
$env:PROCESSOR_ARCHITECTURE

# Vérifier les distributions WSL2 installées (si WSL est activé)
wsl --list --verbose
```

### 3.2. Détecter les fins de ligne CRLF et l'interface d'inspection du noyau

**Sous Linux et macOS :**
```bash
# Inspecter le type de fichier et les fins de ligne éventuelles (CRLF)
file /etc/hosts

# Vérifier la présence de /proc (existant sous Linux, absent sous macOS)
if [[ -d /proc ]]; then
    echo "Linux détecté : /proc/version -> $(cat /proc/version)"
else
    echo "Pas de /proc (ex. macOS/BSD) : noyau -> $(uname -sr)"
fi
```

### 3.3. Configurer Git pour neutraliser les problèmes `CRLF`/`LF`

Commande de contrôle (lecture seule) pour vérifier la politique de fin de ligne Git :
```bash
git config --show-origin --get core.autocrlf || echo "core.autocrlf non défini"
```
Dans un dépôt multi-OS, la pratique standard consiste à versionner un fichier `.gitattributes` à la racine du projet :
```text
* text=auto eol=lf
*.sh text eol=lf
*.py text eol=lf
*.bat text eol=crlf
```

---

## 4. Pièges courants, sécurité et compromis

### Pièges fréquents en équipe multi-OS
- **Scripts de build/déploiement testés uniquement sur macOS ou uniquement sur Linux** : un script utilisant `sed -i` ou `readlink -f` casse silencieusement chez les collègues ou sur le runner CI Linux. Solutions : écrire en POSIX strict, brancher selon `uname -s`, utiliser Python pour les scripts non triviaux, ou exécuter les scripts dans un conteneur Linux identique à la CI.
- **Montage de volumes sur macOS/Windows dans Docker (`bind mounts`)** : traverser la frontière hôte ↔ VM Linux (via `virtiofs` sur macOS ou 9P/DrvFs sur Windows/WSL2) ajoute une latence sensible sur les dépôts contenant des dizaines de milliers de petits fichiers (`node_modules`, `vendor`). Sous WSL2, toujours stocker le code source dans le système de fichiers Linux natif (`/home/<user>/...`), jamais sous `/mnt/c/...`.
- **Variables d'environnement et chemins** : le séparateur de `PATH` est `:` sur Linux/macOS et `;` sur Windows.

### Sécurité
- **Permissions de fichiers entre Windows/NTFS et Linux** : NTFS utilise des ACL Windows différentes du modèle `rwx` POSIX. Un fichier créé sous Windows puis copié dans une image Docker ou monté sur Linux peut perdre son bit d'exécution (`chmod +x`) ou se retrouver avec des permissions trop permissives (`0777`) sur une clé privée SSH (refusée par OpenSSH qui exige `0600`).
- **Surface de gestion des privilèges** : `sudo` et les permissions UID/GID sur Linux/macOS vs UAC (*User Account Control*) et privilèges Administrateur/SYSTEM sur Windows. Les bonnes pratiques de moindre privilège s'appliquent aux trois systèmes.

### Compromis d'architecture
- **Poste développeur Linux vs macOS vs Windows+WSL2** :
  - **Linux desktop** : parité maximale avec la production (conteneurs natifs, pas de VM intermédiaire), parfois moins adapté aux outils bureautiques d'entreprise.
  - **macOS** : environnement UNIX natif stable et écosystème matériel homogène, mais nécessite une VM Linux légère pour les conteneurs et vigilance sur GNU vs BSD et ARM64 vs x86_64.
  - **Windows + WSL2** : compatibilité avec les parcs informatiques Windows d'entreprise tout en offrant un vrai noyau Linux dans WSL2, mais requiert une rigueur sur l'emplacement des fichiers (FS Linux interne) et la configuration réseau/pare-feu.

---

## 5. Vérification

### Questions de compréhension
1. Pourquoi un conteneur Docker Linux ne peut-il pas s'exécuter directement sur le noyau XNU de macOS sans machine virtuelle intermédiaire ?
2. Un collègue sous Windows édite un script `deploy.sh` et le pousse sur Git. En CI (runner Ubuntu), l'exécution échoue avec `/usr/bin/env: 'bash\r': No such file or directory`. Quelle est la cause exacte et comment l'éviter durablement pour toute l'équipe ?
3. Citez deux commandes ou comportements qui diffèrent entre un poste macOS et un serveur Ubuntu Linux et peuvent casser un script d'automatisation.

### Mini-exercice de diagnostic
1. Vérifiez sur votre poste si votre système de fichiers est sensible ou insensible à la casse en testant dans un dossier temporaire `mktemp -d` :
   ```bash
   D="$(mktemp -d)"
   touch "$D/TestCase.txt"
   ls "$D/testcase.txt" 2>/dev/null && echo "FS insensible à la casse" || echo "FS sensible à la casse"
   rm -rf "$D"
   ```
2. Vérifiez la version de `bash` par défaut (`/bin/bash --version`) et la présence ou non de GNU `stat` (`stat --version`). Notez les implications pour vos futurs scripts DevOps.

---

## 6. À retenir

- La quasi-totalité des serveurs cloud, runners CI/CD et conteneurs exécutent **Linux** (noyau Linux, ELF, GNU coreutils ou BusyBox, `ext4`/`XFS` sensible à la casse, fins de ligne `LF`).
- **macOS** repose sur le noyau **XNU** et des utilitaires **BSD**, avec APFS insensible à la casse par défaut ; les conteneurs Linux y tournent dans une VM Linux légère.
- **Windows** repose sur le noyau **NT** (PE, NTFS, `CRLF`) ; **WSL2** fournit un véritable noyau Linux dans une VM Hyper-V pour le développement DevOps.
- Pour la portabilité d'équipe : imposez `LF` via `.gitattributes`, évitez les options GNU/BSD spécifiques non gardées dans Bash, et exécutez vos tests de validation dans un environnement Linux identique à la production.

---

## Références

- Pavel Yosifovich, Alex Ionescu, Mark E. Russinovich, David A. Solomon — *Windows Internals* (7e éd.), Partie 1.
- Documentation Microsoft Learn — *Comparing WSL versions* (architecture WSL 1 vs WSL 2, `learn.microsoft.com`).
- Documentation Apple Developer — *Kernel Programming Guide* / `man 8 launchd`, `man 1 stat` (macOS).
- Documentation Git — *gitattributes* (`git-scm.com/docs/gitattributes`).
- Evi Nemeth et al. — *UNIX and Linux System Administration Handbook* (5e éd.).
