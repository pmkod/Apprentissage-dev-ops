# 3.1. Choix de l'environnement Linux local : VM (VirtualBox, UTM, Multipass, Lima), WSL2 et conteneurs

> **Rattachement :** Partie 1 — Fondamentaux de l'informatique et du DevOps · Chapitre 3 — Environnement de travail et laboratoire DevOps local · Point `3.1` (`sources/table_of_contents.md`)

---

## 1. Intuition

La quasi-totalité des charges de travail de production (serveurs applicatifs, bases de données, nœuds Kubernetes, runners CI/CD) tournent sous **Linux**, alors que les postes de travail des ingénieurs utilisent majoritairement **macOS** (souvent sur architecture ARM64 / Apple Silicon) ou **Windows** (x86_64 ou ARM64).

Travailler directement sur l'OS hôte introduit deux problèmes d'ingénierie immédiats :
1. **Divergence de comportement système** : les utilitaires BSD de macOS (`sed`, `grep`, `date`, `stat`) n'acceptent pas les mêmes options que les utilitaires GNU/Linux, et les appels système, la gestion des sockets ou `systemd` n'existent pas sous macOS ou Windows.
2. **Risque de dégradation du poste de travail** : tester des règles pare-feu (`nftables`/`ufw`), modifier `/etc/ssh/sshd_config` ou casser un gestionnaire de paquets sur sa machine principale compromet son outil de travail quotidien.

Pour apprendre et prototyper en DevOps, il faut disposer d'un **environnement Linux local isolé**, rapide à créer, à réinitialiser et suffisamment fidèle à un serveur de production. Le choix de l'outil dépend directement de l'OS hôte, de l'architecture CPU (x86_64 vs ARM64) et du niveau d'isolation requis (machine virtuelle complète vs conteneur).

---

## 2. Explication structurée

### 2.1. Rappels techniques : VM, émulation et conteneurs sur le poste local

- **Virtualisation matérielle (Hyperviseur Type 1 ou Type 2)** : exécute un noyau Linux complet avec son propre `systemd`, sa pile réseau et son système de fichiers, en utilisant les instructions matérielles du CPU hôte (KVM sur Linux, Hypervisor.framework / Virtualization.framework sur macOS, Hyper-V sur Windows). L'architecture invitée correspond à celle de l'hôte (ARM64 sur Apple Silicon, x86_64 sur CPU Intel/AMD).
- **Émulation CPU (QEMU sans accélération native)** : traduit les instructions d'une architecture vers une autre (ex. faire tourner une VM x86_64 sur Apple Silicon). Fonctionnelle mais 5 à 15 fois plus lente ; à réserver aux cas où aucun binaire ARM64 n'existe.
- **Conteneurs locaux** : isolent des processus via les *namespaces* et *cgroups* du noyau Linux. Sur **Linux natif**, les conteneurs s'exécutent directement sur le noyau hôte. Sur **macOS** et **Windows**, un moteur de conteneurs démarre systématiquement une **VM Linux légère** en arrière-plan (via Lima, Colima, OrbStack, Docker Desktop ou WSL2) qui héberge le noyau Linux requis.

### 2.2. Comparatif des solutions par OS hôte

| Solution | OS hôte cible | Technologie sous-jacente | `systemd` natif | Cas d'usage principal en labo DevOps | Limites principales |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Lima (`limactl`)** | macOS (Apple Silicon & Intel), Linux | `Virtualization.framework` (VZ) ou QEMU | Oui | VM Linux CLI légère, YAML déclaratif, support natif containerd/Docker | Pas d'interface graphique ; gestion orientée CLI |
| **Multipass** | macOS, Windows, Linux | QEMU / Hyper-V / KVM | Oui | Provisionnement très rapide d'instances Ubuntu Server via cloud-init | Orienté Ubuntu uniquement ; réseau parfois rigide sur macOS |
| **UTM** | macOS (Apple Silicon & Intel) | QEMU + Apple Virtualization.framework | Oui | Installation manuelle d'ISO (Debian, Rocky, Ubuntu), émulation x86_64 possible | Moins scriptable en CLI que Lima/Multipass |
| **OrbStack / Colima** | macOS (Apple Silicon & Intel) | `Virtualization.framework` (OrbStack) / Lima (Colima) | Oui (VM Linux OrbStack) | Remplacement léger de Docker Desktop + VM Linux intégrées (OrbStack) | OrbStack est propriétaire (gratuit usage perso) ; Colima vise surtout les conteneurs |
| **WSL2** | Windows 10/11 | VM légère gérée par Hyper-V (noyau Linux Microsoft) | Oui (activable via `/etc/wsl.conf`) | Environnement Linux natif intégré au système de fichiers et à VS Code sous Windows | Noyau personnalisé Microsoft ; certaines fonctionnalités réseau/iptables diffèrent d'une VM standard |
| **KVM / QEMU / libvirt** | Linux natif | Module noyau `kvm` + QEMU | Oui | Standard industriel Linux pour VM complètes, performances quasi natives | Réservé aux hôtes Linux ; nécessite virtualisation matérielle activée dans le BIOS/UEFI |
| **VirtualBox** | Windows, Linux, macOS Intel | Hyperviseur Type 2 (pilotes noyau hôte) | Oui | Historiquement répandu avec Vagrant sur x86_64 | Support ARM64/Apple Silicon encore limité et moins performant que VZ/Lima/UTM |
| **Conteneurs (Docker/Podman)** | Linux natif (ou via VM sur macOS/Win) | Namespaces + cgroups Linux | Non recommandé | Exécution d'applications, outils CLI, tests reproductibles, microservices | Ne remplace pas une VM pour apprendre `systemd`, le noyau, GRUB, LVM ou le pare-feu hôte |

### 2.3. Arbre de décision pragmatique

```text
Quel est votre OS hôte ?
├── Linux natif (x86_64 / ARM64)
│   ├── Besoin d'administrer un OS complet (systemd, réseau, disques) ──▶ KVM/QEMU + libvirt (ou Multipass)
│   └── Besoin d'exécuter un outil ou un service isolé ──────────────────▶ Docker / Podman natif
├── macOS Apple Silicon (M1/M2/M3/M4 - ARM64)
│   ├── Labo CLI reproductible / cloud-init / multi-VM ─────────────────▶ Lima ou Multipass
│   ├── Installer un ISO Debian/Rocky manuellement (écran console) ─────▶ UTM (Apple Virtualization)
│   └── Conteneurs + VM Linux rapide au quotidien ──────────────────────▶ Colima (open source) ou OrbStack
└── Windows 10/11
    ├── Environnement Linux de travail quotidien + Docker ──────────────▶ WSL2 (Ubuntu/Debian)
    └── Simulation multi-serveurs / réseau L2-L3 réaliste ──────────────▶ Hyper-V ou VirtualBox (x86_64)
```

---

## 3. Pratique / Laboratoire

> **Systèmes cibles :** commandes ci-dessous classées par OS hôte. Aucune commande ne modifie le noyau de l'hôte de manière irréversible, mais l'installation d'un hyperviseur consomme du disque (2 à 10 Go par VM) et de la RAM dédiée.

### Option A — macOS (Apple Silicon / Intel) avec Lima

```bash
# Installation via Homebrew (macOS)
brew install lima

# Démarrer une VM Ubuntu 24.04 LTS avec la configuration par défaut (cloud-init)
limactl start --name=lab-ubuntu template://ubuntu-lts

# Lister les instances et ouvrir un shell interactif dans la VM
limactl list
limactl shell lab-ubuntu

# Arrêter ou supprimer proprement l'instance (libère la RAM / le disque)
limactl stop lab-ubuntu
# Action destructive sur la VM uniquement :
# limactl delete lab-ubuntu
```

### Option B — macOS / Linux / Windows avec Multipass

```bash
# Lancer une VM Ubuntu LTS avec 2 vCPU, 2 Go de RAM et 15 Go de disque
multipass launch 24.04 --name lab-srv01 --cpus 2 --memory 2G --disk 15G

# Vérifier l'adresse IP et l'état de l'instance
multipass list
multipass info lab-srv01

# Ouvrir un shell sur la VM
multipass shell lab-srv01

# Nettoyage complet en fin d'exercice (destructif pour la VM)
# multipass delete lab-srv01 && multipass purge
```

### Option C — Windows 10/11 avec WSL2 (PowerShell en Administrateur)

```powershell
# Installer WSL2 et Ubuntu 24.04 LTS
wsl --install -d Ubuntu-24.04

# Vérifier que la distribution utilise bien la version 2 (VM Hyper-V)
wsl --list --verbose
```

Pour activer `systemd` dans WSL2 (à l'intérieur de la distribution Linux) :

```bash
# Créer ou éditer /etc/wsl.conf puis redémarrer WSL depuis PowerShell (wsl --shutdown)
printf '[boot]\nsystemd=true\n' | sudo tee /etc/wsl.conf
```

### Option D — Linux natif avec KVM/QEMU (Ubuntu/Debian hôte)

```bash
# Vérifier le support matériel de virtualisation (doit retourner > 0)
grep -Ec '(vmx|svm)' /proc/cpuinfo

# Vérifier la présence du périphérique KVM
ls -l /dev/kvm
```

---

## 4. Pièges courants, sécurité et compromis

1. **Confondre conteneur et serveur Linux complet** : tenter d'apprendre `systemd`, `journalctl`, le montage de partitions ou `ufw` dans un conteneur Docker standard échoue ou donne des comportements biaisés (pas de PID 1 `systemd`, capacités noyau restreintes). Utiliser une **VM Linux** pour la Partie 2 (administration système et réseau).
2. **Incompatibilité d'architecture ARM64 vs x86_64 sur Apple Silicon** : une image ISO ou un binaire `amd64` ne démarre pas en virtualisation native sur puce Apple M-series. Toujours télécharger les images `arm64`/`aarch64` pour la virtualisation native, et réserver l'émulation QEMU `x86_64` aux rares binaires non portés.
3. **Surallocation mémoire et disque sur l'hôte** : lancer 3 VM de 4 Go de RAM sur un poste de 16 Go provoque du *swapping* massif sur l'hôte. Pour un labo Linux serveur sans GUI, **1 à 2 Go de RAM et 1 à 2 vCPU par VM** suffisent largement.
4. **Montages automatiques trop permissifs entre hôte et VM** : Lima, WSL2 (`/mnt/c`) et VirtualBox montent par défaut tout ou partie du répertoire utilisateur hôte dans la VM. En cas de commande destructive (`rm -rf`) ou de script tiers malveillant exécuté dans la VM, les fichiers personnels de l'hôte peuvent être exposés. Restreindre les montages à un répertoire de travail dédié (ex. `~/devops-lab`) ou les monter en lecture seule.
5. **Conflit entre hyperviseurs sous Windows** : activer Hyper-V/WSL2 dégrade ou bloque certaines versions anciennes de VirtualBox/VMware qui ne s'appuient pas sur l'API Windows Hypervisor Platform (WHPX). Vérifier la compatibilité avant d'empiler plusieurs hyperviseurs.

---

## 5. Vérification

### Questions de compréhension

1. Pourquoi un moteur de conteneurs (Docker, Podman) sur macOS ou Windows a-t-il besoin d'une machine virtuelle Linux en arrière-plan alors que ce n'est pas nécessaire sur un hôte Linux natif ?
2. Pourquoi une VM Ubuntu Server est-elle plus adaptée qu'un conteneur `ubuntu:24.04` pour s'exercer à la gestion des services `systemd` et au pare-feu noyau ?
3. Quel risque de sécurité concret introduit le montage automatique en lecture/écriture du dossier `$HOME` de l'hôte dans une VM de laboratoire ?

### Mini-exercice pratique

Sur votre poste de travail, choisissez l'outil correspondant à votre OS (Lima/Multipass/UTM sur macOS, WSL2 sur Windows, KVM/Multipass sur Linux), créez une instance Linux dédiée au labo (2 vCPU max, 2 Go RAM max), puis exécutez dans cette instance :

```bash
uname -a
cat /etc/os-release
nproc && free -h
```

Notez l'architecture retournée par `uname -m` (`x86_64` ou `aarch64`), la version du noyau et la distribution exacte.

---

## 6. À retenir

- Un laboratoire DevOps local doit fournir un **noyau Linux réel et isolé** pour éviter les divergences macOS/Windows et protéger le poste hôte.
- Utiliser une **VM Linux** pour l'administration système, le réseau, `systemd` et la sécurité hôte ; utiliser des **conteneurs** pour exécuter des services applicatifs et des outils reproductibles.
- Sur **macOS Apple Silicon**, privilégier **Lima**, **Multipass**, **UTM** (Apple Virtualization) ou **Colima/OrbStack** avec des images `arm64`.
- Sur **Windows**, **WSL2** (avec `systemd=true`) couvre l'usage quotidien ; une VM Hyper-V complète reste préférable pour simuler des topologies réseau multi-nœuds.
- Sur **Linux natif**, **KVM/QEMU** offre une virtualisation matérielle quasi native sans surcouche inutile.
- Limiter systématiquement les ressources allouées et les répertoires hôtes partagés avec les VM de test.

---

## Références

- Documentation officielle Lima (Linux virtual machines) : https://lima-vm.io/docs/
- Documentation officielle Canonical Multipass : https://canonical.com/multipass/docs
- Documentation officielle UTM (QEMU & Apple Virtualization) : https://docs.getutm.app/
- Documentation officielle Microsoft WSL2 (architecture et `systemd`) : https://learn.microsoft.com/en-us/windows/wsl/
- Documentation officielle Linux KVM / QEMU : https://www.qemu.org/docs/master/
- *UNIX and Linux System Administration Handbook* (Evi Nemeth et al., 5e éd.) — chapitres sur la virtualisation et l'environnement Linux.
