# 2.7. Machines physiques, machines virtuelles et conteneurs : différences d'isolation

> **Rattachement au programme**
> - **Partie 1** : Fondamentaux de l'informatique et du DevOps
> - **Chapitre 2** : Fondamentaux des systèmes informatiques
> - **Point du sommaire** : `2.7. Machines physiques, machines virtuelles et conteneurs : différences d'isolation`

---

## 1. Intuition

Choisir entre un serveur physique (*bare metal*), une machine virtuelle (VM) ou un conteneur (Docker/Kubernetes) n'est pas une question d'effet de mode : c'est une décision d'ingénierie portant sur la **frontière d'isolation matérielle ou logicielle**, la densité de déploiement, le temps de démarrage et la surface d'attaque sécurité.

Un conteneur Linux démarre en quelques dizaines de millisecondes avec un surcoût négligeable précisément parce qu'il **ne virtualise pas de matériel et ne démarre pas de noyau dédié**. Cette différence fondamentale explique à la fois la rapidité des conteneurs et pourquoi, dans des contextes multi-locataires (*multi-tenant*) hostiles, on les combine souvent avec des VM ou des micro-VM.

---

## 2. Explication structurée

### 2.1. Architecture comparée des trois modèles

```text
   BARE METAL                 MACHINE VIRTUELLE (VM)              CONTENEURS LINUX
+---------------+        +--------------+  +--------------+    +----------+  +----------+
| App A | App B |        |    App A     |  |    App B     |    |  App A   |  |  App B   |
+---------------+        | Bibliothèques|  | Bibliothèques|    | Rootfs A |  | Rootfs B |
| Bibliothèques |        +--------------+  +--------------+    +----------+--+----------+
+---------------+        | Noyau Invité |  | Noyau Invité |    |  Runtime (containerd / |
|   Noyau OS    |        |  (Linux/Win) |  |   (Linux)    |    |  runc) -> namespaces + |
+---------------+        +--------------+--+--------------+    |  cgroups + seccomp     |
|   Matériel    |        |      Hyperviseur (KVM/ESXi)    |    +------------------------+
| (CPU/RAM/NIC) |        +--------------------------------+    |   Noyau Linux Hôte     |
+---------------+        |  Matériel (VT-x / AMD-V / EL2) |    |        (partagé)       |
                         +--------------------------------+    +------------------------+
                                                               | Matériel (ou VM hôte)  |
                                                               +------------------------+
```

### 2.2. Machine physique (*Bare Metal*)

Le système d'exploitation s'exécute directement sur le processeur, la RAM et les périphériques physiques.
- **Isolation** : physique complète entre deux serveurs distincts ; entre deux applications sur le même serveur, uniquement l'isolation classique des processus OS.
- **Performance** : aucun surcoût de virtualisation, accès direct au matériel (GPU, NVMe, cartes réseau SR-IOV, topologie NUMA exacte).
- **Contraintes** : approvisionnement lent (minutes à jours), granularité rigide (impossible de découper dynamiquement un serveur sans couche logicielle), maintenance matérielle à gérer.

### 2.3. Machine virtuelle (VM) et hyperviseur

Un **hyperviseur** s'appuie sur les extensions matérielles du processeur (**Intel VT-x**, **AMD-V**, **ARM EL2**) et l'IOMMU pour exécuter plusieurs systèmes d'exploitation invités complets, chacun avec son **propre noyau**, sa mémoire physique virtualisée (*Extended Page Tables* / EPT) et ses périphériques virtuels (`virtio-blk`, `virtio-net`).

- **Hyperviseur de Type 1 (natif)** : s'exécute directement sur le matériel (ex. VMware ESXi, Xen, AWS Nitro, Hyper-V) ou transforme le noyau Linux en hyperviseur (ex. **KVM** — *Kernel-based Virtual Machine*, couplé à QEMU ou Firecracker).
- **Hyperviseur de Type 2 (hébergé)** : application installée sur un OS hôte (ex. VirtualBox, VMware Workstation).
- **Frontière d'isolation** : forte, appliquée au niveau matériel CPU et mémoire. Une panne noyau (*kernel panic*) ou une compromission du noyau dans la VM A n'affecte pas le noyau de la VM B (sauf vulnérabilité d'échappement hyperviseur ou canal auxiliaire matériel).
- **Coût** : chaque VM embarque son propre noyau et son propre espace système (centaines de Mio de RAM dédiés), avec un démarrage de l'ordre de quelques secondes à plusieurs dizaines de secondes (hors micro-VM optimisées).

### 2.4. Conteneurs Linux : des processus isolés par le noyau hôte

Un conteneur Linux n'est **pas** une mini-VM. C'est un **processus Linux ordinaire** (ou un groupe de processus) lancé par un *runtime* conforme OCI (comme `runc`, piloté par `containerd` ou `CRI-O`) et isolé grâce à quatre mécanismes natifs du noyau Linux partagé :

1. **Namespaces** (isolation de ce que le processus **voit**) :
   - `pid` : le processus principal voit son propre PID `1` et ne voit pas les processus de l'hôte.
   - `net` : pile réseau propre (interfaces `lo`/`eth0`, table de routage, ports, règles `nftables`).
   - `mnt` : arborescence de montage propre (`pivot_root` vers le système de fichiers de l'image).
   - `uts` : nom d'hôte (`hostname`) indépendant.
   - `ipc` : mémoire partagée et files de messages isolées.
   - `user` : correspondance (*mapping*) d'UID/GID (ex. `root` UID 0 dans le conteneur mappé sur un UID non privilégié `100000` sur l'hôte).
   - `cgroup` : vue isolée de la hiérarchie cgroups.
2. **cgroups v2 (*Control Groups*)** (limitation de ce que le processus **consomme**) : plafonds CPU, mémoire RAM (déclenchant l'OOM Killer dans le cgroup sans tuer l'hôte), bande passante E/S disque et nombre maximal de PIDs (`pids.max`).
3. **Système de fichiers en couches (*Union FS*, ex. `OverlayFS`)** : empile des couches d'image en lecture seule (`lowerdir`) sous une couche d'écriture éphémère (`upperdir`), partagées sur disque et en *page cache* entre conteneurs issus de la même image.
4. **Durcissement noyau** : suppression des **capabilities** Linux inutiles, filtrage des appels système via **seccomp**, et confinement obligatoire via **AppArmor** ou **SELinux**.

### 2.5. Tableau comparatif synthétique

| Critère | Bare Metal | Machine Virtuelle (KVM/Nitro) | Conteneur Linux (OCI) | Micro-VM / Sandbox (Firecracker, Kata, gVisor) |
| :--- | :--- | :--- | :--- | :--- |
| **Noyau** | 1 noyau par machine physique | 1 noyau invité par VM | Noyau Linux **partagé** avec l'hôte | Noyau dédié par sandbox (ou noyau user-space pour gVisor) |
| **Temps de démarrage** | Minutes | Secondes à dizaines de secondes | Millisecondes à ~1 s | ~125 ms à < 1 s (Firecracker) |
| **Empreinte mémoire** | 1 OS complet | 1 OS complet par VM | Quasi nulle (uniquement le processus) | Faible (quelques Mio par micro-VM) |
| **Portabilité d'OS** | Tout OS supporté par le matériel | Tout OS (Linux, Windows, BSD) sur même CPU | Même noyau (conteneur Linux sur noyau Linux) | Noyau Linux invité léger |
| **Force d'isolation** | Physique | Matérielle (hyperviseur) | Logicielle (noyau partagé) | Matérielle ou filtrage syscalls renforcé |

---

## 3. Pratique / Laboratoire

Toutes les commandes suivantes sont en **lecture seule** et permettent d'observer les mécanismes d'isolation sur un système Linux (et leur équivalent d'inspection sur macOS).

### 3.1. Vérifier le support matériel de la virtualisation et l'environnement courant

**Sous Linux :**
```bash
# Vérifier les extensions matérielles CPU (vmx pour Intel VT-x, svm pour AMD-V)
grep -E -o 'vmx|svm' /proc/cpuinfo | sort -u

# Détecter si le système actuel tourne sur bare metal, dans une VM ou dans un conteneur
systemd-detect-virt || echo "bare metal (aucune virtualisation détectée)"

# Afficher les namespaces du shell courant (chaque entrée possède un identifiant d'inode unique)
ls -l /proc/$$/ns

# Afficher le cgroup auquel appartient le shell courant (cgroups v2)
cat /proc/$$/cgroup
```

**Sous macOS :**
```bash
# Vérifier le support de l'hyperviseur natif (Virtualization.framework / HV.framework)
sysctl kern.hv_support
# 1 signifie que la virtualisation matérielle est supportée

# Vérifier si un moteur de conteneurs (Docker/Colima/OrbStack) tourne via une VM Linux
docker info --format 'OS={{.OperatingSystem}} Kernel={{.KernelVersion}} Arch={{.Architecture}}' 2>/dev/null \
  || echo "Aucun démon Docker actif sur ce poste"
```

### 3.2. Vérifier l'isolation réelle d'un conteneur Linux (si un moteur OCI est disponible)

Si Docker ou Podman est actif (sur Linux ou via VM Linux sur macOS) :
```bash
# Un processus dans un conteneur se voit comme PID 1 dans son namespace PID
# tout en partageant exactement la version du noyau (uname -r) de l'hôte Linux
docker run --rm alpine sh -c 'echo "PID interne=$$ | Noyau=$(uname -r) | Hostname=$(hostname)"'
```

---

## 4. Pièges courants, sécurité et compromis

### Pièges fréquents en production
- **Traiter un conteneur comme une VM** : installer `sshd`, `systemd` et plusieurs services dans un même conteneur annule la simplicité de supervision (1 processus principal par conteneur), complique les logs et agrandit la surface d'attaque.
- **Lancer des conteneurs sans limites cgroups (`memory` / `pids`)** : un conteneur victime d'une fuite mémoire ou d'une *fork bomb* sans limite `cgroups` peut épuiser la RAM ou la table des processus de tout le nœud hôte et provoquer le crash des autres conteneurs co-localisés.
- **Confondre conteneurisation et sécurité multi-locataire stricte** : parce que le noyau Linux est partagé, une vulnérabilité noyau critique (ex. CVE dans `io_uring`, `netfilter` ou `overlayfs`) peut permettre une évasion de conteneur (*container escape*).

### Sécurité
- **Ne jamais utiliser `--privileged` en production** : ce drapeau accorde au conteneur presque toutes les capabilities du noyau hôte et l'accès aux périphériques `/dev`, annulant l'isolation.
- **Exécuter le processus applicatif sous un UID non-root** (`USER 10001` dans le `Dockerfile`, `runAsNonRoot: true` et `readOnlyRootFilesystem: true` dans Kubernetes), avec `cap_drop: ["ALL"]` et un profil `seccomp` actif.
- **Combinaison en production (défense en profondeur)** : en pratique, les clusters Kubernetes cloud déploient des **conteneurs à l'intérieur de machines virtuelles** (nœuds EC2, GCE, Azure VM). Pour exécuter du code tiers non fiable (ex. fonctions serverless AWS Lambda, runners CI mutualisés), on utilise des **micro-VM** (**Firecracker**, **Kata Containers**) ou un noyau utilisateur (**gVisor**) afin de rétablir une frontière d'isolation forte.

### Compromis d'architecture
- **Densité et vélocité (conteneurs) vs isolation forte (VM / micro-VM)** : les conteneurs maximisent l'utilisation CPU/RAM et standardisent le packaging applicatif (images OCI immuables), tandis que les VM fournissent l'isolation noyau nécessaire entre locataires ou entre environnements critiques (ex. production vs staging sur des nœuds distincts).

---

## 5. Vérification

### Questions de compréhension
1. Quels sont les rôles respectifs des **namespaces** Linux et des **cgroups** dans le fonctionnement d'un conteneur ?
2. Si un processus exécute une faille provoquant un *kernel panic* à l'intérieur d'une VM KVM, quel est l'impact sur les autres VM du serveur physique ? Quel serait l'impact d'un *kernel panic* provoqué depuis un conteneur Linux classique ?
3. Pourquoi déploie-t-on très fréquemment des conteneurs *à l'intérieur* de machines virtuelles dans le cloud plutôt que directement sur du bare metal ?

### Mini-exercice de diagnostic
Sur votre machine :
1. Exécutez `systemd-detect-virt` et `ls -l /proc/$$/ns` (Linux) ou `sysctl kern.hv_support` (macOS).
2. Si vous avez accès à un serveur Linux (ou une VM Linux), créez un namespace utilisateur et PID temporaire sans privilège root grâce à `unshare` (commande standard `util-linux`) pour constater qu'un conteneur repose sur des appels système noyau ordinaires :
   ```bash
   # Linux uniquement : crée un nouveau namespace user + pid sans droits root
   unshare --user --map-root-user --pid --fork --mount-proc ps -ef
   ```
   Observez que `ps -ef` n'affiche que les processus de ce namespace isolé (en commençant au PID `1`).

---

## 6. À retenir

- Le **bare metal** offre un accès matériel direct sans surcoût, mais une granularité rigide.
- Une **machine virtuelle** virtualise le matériel via un hyperviseur (VT-x/AMD-V/EL2) et exécute un **noyau invité dédié**, assurant une frontière d'isolation forte.
- Un **conteneur Linux** partage le **noyau de l'hôte** et isole un processus via **namespaces** (visibilité), **cgroups** (limites de ressources), **OverlayFS** (système de fichiers en couches) et **capabilities/seccomp**.
- En architecture cloud moderne, VM (ou micro-VM) et conteneurs sont complémentaires : la VM isole l'infrastructure/les locataires, le conteneur standardise le packaging et l'orchestration applicative.

---

## Références

- Pages de manuel Linux : `man 7 namespaces`, `man 7 cgroups`, `man 7 capabilities`, `man 2 seccomp`, `man 1 unshare`.
- Open Container Initiative (OCI) — *OCI Runtime Specification* (`github.com/opencontainers/runtime-spec`).
- Documentation du noyau Linux — *Control Group v2* et *Overlay Filesystem* (`docs.kernel.org`).
- Documentation KVM (`linux-kvm.org`) et Firecracker MicroVM (`firecracker-microvm.github.io`).
