# 2.1. Architecture d'un ordinateur : CPU, mémoire RAM, cache, bus et stockage

> **Rattachement au programme**
> - **Partie 1** : Fondamentaux de l'informatique et du DevOps
> - **Chapitre 2** : Fondamentaux des systèmes informatiques
> - **Point du sommaire** : `2.1. Architecture d'un ordinateur : CPU, mémoire RAM, cache, bus et stockage`

---

## 1. Intuition

Lorsqu'une application web ralentit en production, une base de données sature ou un nœud Kubernetes devient instable, la cause racine correspond presque toujours à la saturation d'une ressource matérielle précise : temps de calcul processeur, bande passante mémoire, débit d'entrée/sortie disque ou latence d'accès au cache.

Un ingénieur DevOps ne peut pas dimensionner correctement une instance cloud, interpréter des métriques système (`iowait`, `cache miss`, `swap`, `steal time`) ni diagnostiquer une latence anormale sans connaître la chaîne matérielle exacte qui exécute les instructions d'un programme et déplace les données entre le stockage persistant, la mémoire vive et les cœurs du processeur.

---

## 2. Explication structurée

### 2.1. Les composants fondamentaux (architecture de von Neumann moderne)

Un serveur ou un poste de travail repose sur l'interaction de quatre sous-systèmes matériels reliés par des interconnexions (bus et liens point-à-point) :

1. **CPU (*Central Processing Unit*)** : exécute les instructions binaires (architecture x86_64 ou ARM64/AArch64). Un processeur moderne regroupe plusieurs **cœurs physiques** (*cores*), chacun disposant d'unités arithmétiques et logiques (ALU), d'unités de calcul flottant, de **registres** (stockage ultra-rapide directement dans le cœur) et d'un compteur ordinal (*Program Counter*) pointant vers l'instruction suivante. Avec le SMT (*Simultaneous Multithreading*, ex. Hyper-Threading chez Intel), un cœur physique expose deux threads matériels (CPU logiques) partageant ses unités d'exécution.
2. **Hiérarchie de caches (L1, L2, L3)** : mémoires SRAM intégrées au processeur, destinées à masquer l'écart de vitesse entre la fréquence du CPU et la latence de la RAM.
   - **L1** (divisé en `L1i` instructions et `L1d` données) : propre à chaque cœur, quelques dizaines de KiB, latence de l'ordre de ~1 ns (quelques cycles d'horloge).
   - **L2** : généralement propre à chaque cœur (ou partagé par grappe), de 256 KiB à quelques MiB, latence ~3–5 ns.
   - **L3 (LLC — *Last Level Cache*)** : partagé entre plusieurs ou tous les cœurs d'un socket, de quelques MiB à plusieurs centaines de MiB sur les processeurs serveur, latence ~10–25 ns.
3. **Mémoire vive (RAM — DRAM)** : mémoire volatile contenant le noyau, les processus en cours d'exécution, leurs piles (*stacks*), leurs tas (*heaps*) et le **page cache** du système d'exploitation (copie en RAM des blocs récemment lus ou écrits sur disque). Sa latence est typiquement de l'ordre de 50 à 100 ns.
4. **Stockage persistant (NVMe SSD, SATA SSD, HDD)** : conserve les données hors tension. Les SSD NVMe connectés en PCIe atteignent des latences de quelques dizaines de microsecondes (µs) et des centaines de milliers d'IOPS, alors qu'un disque mécanique (HDD) présente des latences de plusieurs millisecondes (ms) liées au déplacement physique des têtes et à la rotation des plateaux.

### 2.2. Hiérarchie mémoire et ordres de grandeur de latence

```text
CPU Registers  (~0,3 ns)   |<-- quelques centaines d'octets, accès à chaque cycle
Cache L1       (~1 ns)     |<-- 32 à 128 KiB / cœur
Cache L2       (~4 ns)     |<-- 256 KiB à 2 MiB / cœur
Cache L3       (~15 ns)    |<-- 8 à 256+ MiB partagés
RAM (DRAM)     (~70-100 ns)|<-- plusieurs GiB à TiB (volatile)
SSD NVMe       (~20-100 µs)|<-- persistant, accès via PCIe
HDD            (~5-10 ms)  |<-- persistant, mécanique (100 000x plus lent que la RAM)
```

*Note : ces ordres de grandeur varient selon la génération matérielle (DDR4/DDR5, PCIe Gen3/Gen4/Gen5, architecture x86_64/ARM64) et sont donnés à titre de repère comparatif.*

### 2.3. Bus, interconnexions, DMA et NUMA

- **Bus mémoire et contrôleur mémoire** : relient le CPU aux barrettes DRAM (canaux multiples, ex. 8 ou 12 canaux sur serveur) et déterminent la bande passante mémoire maximale (en Go/s).
- **PCIe (*Peripheral Component Interconnect Express*)** : interconnexion série point-à-point par lignes (*lanes* : x1, x4, x8, x16) reliant le CPU aux périphériques rapides (cartes réseau NIC 10/25/100 GbE, SSD NVMe, GPU).
- **DMA (*Direct Memory Access*)** : mécanisme matériel permettant à un contrôleur réseau ou de stockage de transférer des données directement entre le périphérique et la RAM sans occuper le CPU pour chaque octet copié. Le CPU est notifié à la fin du transfert par une **interruption matérielle (IRQ)**.
- **NUMA (*Non-Uniform Memory Access*)** : sur les serveurs multi-sockets (2 processeurs physiques ou plus), chaque socket dispose de ses propres bancs de RAM locaux. Accéder à la RAM attachée à un autre socket traverse l'interconnexion inter-CPU (UPI chez Intel, Infinity Fabric chez AMD), ce qui augmente la latence et réduit la bande passante.

### 2.4. Impact direct sur les charges DevOps

| Symptôme en production | Mécanisme matériel sous-jacent | Indicateur typique |
| :--- | :--- | :--- |
| CPU à 100 % en espace utilisateur | Saturation des ALU / cœurs logiques | `%usr` élevé, file d'attente CPU (*run queue*) longue |
| CPU occupé en `iowait` | Cœurs bloqués en attente de lectures/écritures disque | `%iowait` élevé, latence NVMe/EBS élevée |
| Dégradation brutale des performances mémoire | Épuisement RAM, pagination vers le disque (*swap*) | `si`/`so` non nuls (`vmstat`), *major page faults* |
| Performances erratiques sur serveur multi-socket | Accès mémoire inter-socket (NUMA distant) | `numastat` montrant des allocations `numa_miss` |

---

## 3. Pratique / Laboratoire

Toutes les commandes ci-dessous sont en **lecture seule** et ne modifient pas le système. Le comportement diffère nettement entre **Linux** et **macOS**.

### 3.1. Inspecter le CPU, la topologie et les caches

**Sous Linux (Ubuntu/Debian/Rocky) :**
```bash
# Architecture, nombre de sockets, cœurs physiques, threads matériels et tailles de caches L1/L2/L3
lscpu

# Détails complets des caches (L1d, L1i, L2, L3)
lscpu -C

# Vérifier les nœuds NUMA (si le paquet numactl est installé ou via sysfs)
ls -d /sys/devices/system/node/node*
```

**Sous macOS (Apple Silicon ou Intel) :**
```bash
# Informations CPU (cœurs physiques, logiques, architecture)
sysctl -n machdep.cpu.brand_string
sysctl hw.physicalcpu hw.logicalcpu hw.memsize

# Tailles des caches L1, L2 et ligne de cache (en octets)
sysctl hw.cachelinesize hw.l1icachesize hw.l1dcachesize hw.l2cachesize
```

### 3.2. Inspecter la RAM, le page cache et les disques

**Sous Linux :**
```bash
# Mémoire totale, utilisée, disponible et partagée avec buff/cache (page cache)
free -h

# Détails noyau sur la mémoire (MemTotal, MemAvailable, Cached, Dirty, SwapTotal)
head -n 25 /proc/meminfo

# Périphériques bloc (NVMe, SATA, partitions) et type (ROTA=0 pour SSD, ROTA=1 pour HDD)
lsblk -o NAME,SIZE,TYPE,ROTA,TRAN,MODEL
```

**Sous macOS :**
```bash
# Statistiques de pagination et répartition mémoire (pages de 16 KiB sur Apple Silicon, 4 KiB sur Intel)
vm_stat

# Liste des disques physiques et virtuels (APFS)
diskutil list
```

---

## 4. Pièges courants, sécurité et compromis

### Pièges fréquents en exploitation
- **Confondre mémoire `used` et mémoire saturée sous Linux** : le noyau utilise automatiquement la RAM libre pour le *page cache* afin d'accélérer les lectures disque. Cette mémoire est récupérable quasi instantanément par les applications. L'indicateur pertinent sous Linux est `available` (dans `free -h` ou `MemAvailable` dans `/proc/meminfo`), pas `free`.
- **Surestimer l'apport du SMT (Hyper-Threading)** : 8 vCPU sur 4 cœurs physiques n'offrent pas le double de puissance de calcul de 4 cœurs physiques ; le gain varie généralement de 15 % à 30 % selon le profil de la charge (calcul pur vs attentes mémoire).
- **Ignorer les limites IOPS / débit dans le cloud** : un volume réseau (EBS, Persistent Disk) peut saturer en IOPS ou en bande passante réseau de l'instance bien avant que le CPU atteigne 50 %.

### Sécurité matérielle
- **Attaques par canaux auxiliaires sur le cache et l'exécution spéculative** (Spectre, Meltdown, L1TF, MDS) : le partage des caches L1/L2/L3 ou des prédicteurs de branchement entre processus ou machines virtuelles co-localisés impose le maintien à jour du microcode CPU et des atténuations du noyau (au prix d'un léger surcoût sur les appels système).

### Compromis d'architecture
- **ARM64 (ex. AWS Graviton, Ampere) vs x86_64** : ARM64 offre souvent un meilleur rapport performance/coût et performance/watt pour les charges cloud-native, mais nécessite des images de conteneurs multi-architectures (`linux/amd64`, `linux/arm64`) et la vérification des dépendances binaires natives.
- **Disque local NVMe éphémère vs volume réseau persistant** : le NVMe local offre une latence minimale et un coût faible, mais ses données sont perdues en cas d'arrêt ou de panne matérielle de l'hôte ; il convient aux caches ou aux systèmes répliqués, pas au stockage unique sans réplication.

---

## 5. Vérification

### Questions de compréhension
1. Pourquoi un serveur Linux affichant seulement 200 Mio dans la colonne `free` de `free -h` sur 16 Gio de RAM n'est-il pas nécessairement en pénurie de mémoire ? Quelle colonne faut-il inspecter ?
2. Quelle est la différence fonctionnelle entre le cache L3 du CPU et le *page cache* du système d'exploitation ? Où réside physiquement chacun d'eux ?
3. Quel est le rôle du mécanisme DMA lors de la réception d'un flux réseau à haut débit ou de la lecture d'un gros fichier sur SSD NVMe ?

### Mini-exercice de diagnostic
Sur votre machine (Linux ou macOS), exécutez les commandes de la section 3 pour relever :
1. Le nombre de cœurs physiques vs cœurs logiques.
2. La taille d'une ligne de cache CPU (`cache line`, typiquement 64 ou 128 octets) et la quantité de RAM totale.
3. Si le stockage système est de type SSD (NVMe/SATA) ou HDD.

Documentez ensuite brièvement pourquoi une base de données dont l'ensemble de travail (*working set*) dépasse la RAM disponible voit sa latence p99 augmenter d'un facteur 100 à 1 000.

---

## 6. À retenir

- Les performances d'un serveur dépendent de l'écart d'ordres de grandeur entre registres/caches (ns), RAM (~100 ns), NVMe (µs) et HDD (ms).
- Le noyau Linux exploite la RAM inutilisée comme *page cache* : surveillez `MemAvailable` plutôt que `MemFree`.
- Les interconnexions (PCIe, bus mémoire, liens NUMA) et le DMA conditionnent le débit réel autant que la fréquence brute du CPU.
- Le dimensionnement cloud (vCPU, RAM, IOPS, architecture x86_64/ARM64) doit correspondre au goulot d'étranglement mesuré de la charge applicative.

---

## Références

- Randal E. Bryant, David R. O'Hallaron — *Computer Systems: A Programmer's Perspective* (CS:APP), chapitres 1 et 6 (*The Memory Hierarchy*).
- Brendan Gregg — *Systems Performance: Enterprise and the Cloud* (2e éd.), chapitres 6 (CPUs), 7 (Memory) et 9 (Disks).
- Documentation du noyau Linux — `/proc/meminfo` (`man 5 proc`) et topologie CPU (`/sys/devices/system/cpu`, `docs.kernel.org`).
- Pages de manuel : `man 1 lscpu`, `man 1 free`, `man 8 lsblk` (Linux) ; `man 8 sysctl`, `man 1 vm_stat` (macOS).
