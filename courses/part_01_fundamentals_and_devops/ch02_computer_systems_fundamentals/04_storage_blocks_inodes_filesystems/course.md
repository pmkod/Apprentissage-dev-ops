# 2.4. Stockage, blocs, inodes et systèmes de fichiers

> **Rattachement au programme**
> - **Partie 1** : Fondamentaux de l'informatique et du DevOps
> - **Chapitre 2** : Fondamentaux des systèmes informatiques
> - **Point du sommaire** : `2.4. Stockage, blocs, inodes et systèmes de fichiers`

---

## 1. Intuition

En production, deux incidents de stockage reviennent régulièrement et déconcertent les ingénieurs qui ne connaissent pas le fonctionnement interne d'un système de fichiers :
1. Un serveur renvoie `No space left on device` alors que `df -h` affiche encore 40 % d'espace disque libre (saturation de la table d'**inodes** par des millions de petits fichiers).
2. Un administrateur supprime un fichier de log de 50 Go avec `rm`, mais `df -h` n'indique aucune libération d'espace disque tant que le processus qui écrit dans ce fichier n'est pas redémarré ou rechargé.

Comprendre les couches **périphérique bloc → partition/volume → système de fichiers → inodes → répertoires** explique immédiatement ces deux comportements et permet d'opérer les volumes, sauvegardes et conteneurs sans erreur.

---

## 2. Explication structurée

### 2.1. Chaîne logique du stockage

Du matériel physique jusqu'au chemin manipulé par une application (`/var/log/app.log`), les données traversent plusieurs couches d'abstraction :

1. **Périphérique bloc (*block device*)** : disque physique (`/dev/nvme0n1`, `/dev/sda` sous Linux ; `/dev/disk0` sous macOS) ou volume cloud réseau (AWS EBS, GCP Persistent Disk). Le matériel adresse les données par **secteurs** (historiquement 512 octets, aujourd'hui souvent 4 096 octets / 4K natif).
2. **Table de partitions et gestionnaire de volumes** : découpage logique via **GPT** (*GUID Partition Table*) ou MBR, éventuellement surmonté d'une couche d'agrégation/redimensionnement dynamique (**LVM** sous Linux, conteneur **APFS** sous macOS) ou de redondance logicielle/matérielle (**RAID**).
3. **Système de fichiers (*filesystem*)** : structure de données organisée sur une partition (ex. `ext4`, `XFS`, `Btrfs`, `ZFS` sous Linux ; `APFS` sous macOS ; `NTFS` sous Windows) qui regroupe les secteurs en **blocs** (souvent 4 KiB) et gère les métadonnées, les permissions, la journalisation et l'allocation d'espace.
4. **Point de montage (*mount point*)** : sous UNIX/Linux/macOS, il n'existe qu'une arborescence unique partant de `/`. Chaque système de fichiers est rattaché à un répertoire existant via l'appel système `mount()` (ex. `/var/lib/postgresql` monté sur un volume dédié).

### 2.2. Inodes, blocs de données et répertoires

Dans les systèmes de fichiers de type POSIX (`ext4`, `XFS`, etc.), le **nom** d'un fichier n'est pas stocké dans ses métadonnées :

- **Inode (*index node*)** : structure identifiée par un numéro unique au sein d'un système de fichiers. Elle stocke :
  - le type de fichier (fichier régulier, répertoire, lien symbolique, socket, FIFO, périphérique) ;
  - les permissions (mode `rwx`, SUID/SGID/sticky bit), le propriétaire (UID) et le groupe (GID) ;
  - la taille en octets et les horodatages (`atime`, `mtime`, `ctime`, et `crtime`/`btime` si supporté) ;
  - le **compteur de liens durs** (*link count*) ;
  - les pointeurs (ou *extents*) vers les **blocs de données** contenant les octets du fichier.
- **Répertoire (*directory*)** : c'est un fichier spécial dont le contenu est une table d'associations `(nom_de_fichier -> numéro_d_inode)`.

```text
Répertoire /etc/app/
  "source.conf"    ──────┐
                         ├──> Inode #133336717 (links=2, uid, gid, mode, taille)
  "hard_link.conf" ──────┘         └──> Blocs de données [bloc 48120, ...]

  "sym_link.conf"  ─────────> Inode #133336720 (links=1, type=symlink)
                                   └──> Contenu : chaîne de texte "source.conf"
```

### 2.3. Liens durs (*hard links*) vs liens symboliques (*symlinks*)

| Propriété | Lien dur (`ln src dst`) | Lien symbolique (`ln -s src dst`) |
| :--- | :--- | :--- |
| Numéro d'inode | Identique à la cible | Inode distinct |
| Traversée de systèmes de fichiers différents | **Impossible** (l'inode est local à un FS) | Possible (stocke un chemin) |
| Lien vers un répertoire | Interdit pour les utilisateurs (évite les boucles) | Autorisé |
| Suppression du nom d'origine (`rm src`) | Les données restent accessibles via le lien dur (`links` passe de 2 à 1) | Lien cassé (*dangling symlink*) |

### 2.4. Libération réelle de l'espace disque

Un système de fichiers POSIX ne libère les blocs et l'inode d'un fichier que lorsque **deux conditions** sont réunies simultanément :
1. `link_count == 0` (toutes les entrées de répertoire pointant vers cet inode ont été supprimées par `unlink`/`rm`).
2. `open_file_descriptors == 0` (aucun processus ne maintient de descripteur de fichier ouvert sur cet inode).

Si un démon maintient un descripteur ouvert sur un fichier supprimé (`(deleted)`), l'espace reste occupé jusqu'à la fermeture du descripteur (redémarrage, rechargement ou troncature).

### 2.5. Journalisation, *Copy-on-Write* et cohérence

- **Journalisation (*journaling*, ex. `ext4`, `XFS`)** : avant d'appliquer une modification de métadonnées (ou de données) sur place, le système de fichiers inscrit la transaction dans un journal circulaire. En cas de coupure électrique, le rejeu du journal évite une corruption globale et rend la reprise rapide.
- **Copy-on-Write (CoW, ex. `APFS`, `Btrfs`, `ZFS`)** : les blocs modifiés ne sont jamais écrasés en place ; ils sont écrits dans de nouveaux blocs libres, puis le pointeur racine est mis à jour atomiquement. Cela permet des **instantanés (*snapshots*)** quasi instantanés et des clones peu coûteux en espace.
- **Page cache et `fsync()`** : par défaut, `write()` copie les données dans le *page cache* en RAM et rend la main avant l'écriture physique sur disque. Les bases de données (PostgreSQL, MySQL, etcd) appellent explicitement `fsync()`/`fdatasync()` pour garantir la durabilité sur le support persistant avant de confirmer une transaction.

---

## 3. Pratique / Laboratoire

### 3.1. Inspecter les systèmes de fichiers et les inodes

**Sous Linux :**
```bash
# Espace disque utilisé/disponible par point de montage et type de système de fichiers
df -hT

# Consommation d'inodes par point de montage (indispensable face à "No space left on device")
df -i

# Métadonnées détaillées d'un fichier (GNU stat)
stat -c "nom=%n inode=%i liens=%h taille=%s octets type=%F" /etc/hosts

# Rechercher des fichiers supprimés mais encore ouverts par un processus (Linux)
# (Nécessite sudo pour voir les processus des autres utilisateurs)
lsof +L1
```

**Sous macOS :**
```bash
# Espace disque et inodes utilisés (iused / ifree / %iused affichés avec -i)
df -hi

# Métadonnées détaillées d'un fichier (BSD stat : option -f au lieu de -c)
stat -f "nom=%N inode=%i liens=%l taille=%z octets type=%HT" /etc/hosts
```

### 3.2. Laboratoire exécutable : inodes, lien dur et lien symbolique

Le script [`exercises/inspect_inodes.sh`](./exercises/inspect_inodes.sh) (compatible Linux et macOS, exécuté dans un répertoire temporaire `mktemp -d` nettoyé automatiquement par `trap`) crée un fichier source, un lien dur et un lien symbolique, puis supprime le fichier source pour démontrer l'évolution du compteur de liens et la survie des données.

```bash
bash exercises/inspect_inodes.sh
```

Extrait de la sortie vérifiée :
```text
=== 2. Création d'un lien dur (hard_link.conf) et d'un lien symbolique (sym_link.conf) ===
  source.conf      | inode=133336717    | links=2  | size=35   octets | type=Regular File
  hard_link.conf   | inode=133336717    | links=2  | size=35   octets | type=Regular File
  sym_link.conf    | inode=133336720    | links=1  | size=11   octets | type=Symbolic Link

=== 3. Suppression du fichier source (rm source.conf) ===
  hard_link.conf   | inode=133336717    | links=1  | size=35   octets | type=Regular File
  sym_link.conf    | inode=133336720    | links=1  | size=11   octets | type=Symbolic Link
```

---

## 4. Pièges courants, sécurité et compromis

### Pièges fréquents en production
- **Épuisement d'inodes sur `ext4`** : sur `ext4`, le nombre maximal d'inodes est fixé au formatage (`mkfs.ext4`). Des millions de petits fichiers (sessions PHP, cache applicatif non purgé, fichiers temporaires) peuvent atteindre 100 % d'inodes (`df -i`) alors que des dizaines de Go restent libres. `XFS` et `APFS` allouent les inodes dynamiquement, ce qui évite ce plafond statique.
- **Supprimer un fichier de log ouvert avec `rm`** : l'espace disque n'est pas libéré tant que le démon garde le descripteur ouvert. En urgence sur un log non géré par `logrotate`, tronquer le fichier sans changer son inode (`truncate -s 0 /chemin/app.log`) libère les blocs immédiatement tout en gardant le descripteur valide (ou mieux : déclencher `logrotate` + `copytruncate` / `SIGHUP`).
- **Remplissage de la partition racine `/`** : placer `/var/log`, `/var/lib/docker` ou `/var/lib/postgresql` sur des partitions ou volumes dédiés empêche une fuite de logs de bloquer le système d'exploitation et les connexions SSH.

### Sécurité
- **Options de montage défensives** : monter `/tmp` ou `/var/tmp` avec `noexec,nosuid,nodev` (dans `/etc/fstab` sous Linux) limite l'exécution de binaires malveillants déposés dans les répertoires temporaires.
- **Attaques par lien symbolique (*symlink following*)** : un script s'exécutant en `root` qui écrit vers un chemin prévisible dans `/tmp` peut être détourné si un utilisateur y place un symlink pointant vers `/etc/passwd`. Toujours utiliser `mktemp` / `mktemp -d` et activer `fs.protected_symlinks=1` (activé par défaut sur les distributions Linux modernes).

### Compromis d'architecture
- **`ext4` vs `XFS` sous Linux** : `ext4` est éprouvé, polyvalent et supporte la réduction de taille hors ligne (`resize2fs`) ; `XFS` excelle sur les gros fichiers, le parallélisme E/S et l'allocation dynamique d'inodes, mais ne peut pas être rétréci (uniquement agrandi).
- **Écriture asynchrone vs `fsync` strict** : désactiver la synchronisation disque augmente artificiellement le débit de benchmark, mais entraîne une perte ou corruption de données en cas de coupure d'alimentation.

---

## 5. Vérification

### Questions de compréhension
1. Quelle commande permet de vérifier si une erreur `No space left on device` provient d'un manque de blocs libres ou d'un épuisement d'inodes ?
2. Pourquoi la suppression d'un fichier de 30 Go avec `rm` peut-elle ne pas libérer d'espace dans `df -h`, et quelle commande permet d'identifier le processus qui retient l'inode ?
3. Pourquoi ne peut-on pas créer un lien dur (`ln`) entre `/tmp/a.txt` et `/var/lib/data/a.txt` si `/tmp` et `/var/lib/data` sont deux systèmes de fichiers différents ?

### Mini-exercice de diagnostic
1. Exécutez `bash exercises/inspect_inodes.sh` et vérifiez que `source.conf` et `hard_link.conf` partagent le même numéro d'inode.
2. Sur votre machine, comparez la sortie de `df -h` et `df -i` (Linux) ou `df -hi` (macOS). Identifiez le point de montage qui consomme le plus d'inodes et vérifiez la taille d'un fichier de 1 octet (`echo -n "a" > /tmp/test_1b`) comparée à l'espace réellement alloué en blocs (`du -h /tmp/test_1b` et `stat`), puis supprimez `/tmp/test_1b`.

---

## 6. À retenir

- Un système de fichiers associe des noms dans les répertoires à des **inodes** (métadonnées + pointeurs de blocs) stockés sur un périphérique bloc monté dans l'arborescence unique `/`.
- Un lien dur partage le même inode ; un lien symbolique est un inode séparé contenant un chemin cible.
- L'espace disque d'un fichier n'est libéré que lorsque son compteur de liens et le nombre de descripteurs ouverts atteignent tous deux zéro.
- La surveillance de production doit couvrir à la fois l'espace blocs (`df -h`), les inodes (`df -i`) et la latence d'écriture (`fsync`/IOPS).

---

## Références

- Remzi H. Arpaci-Dusseau, Andrea C. Arpaci-Dusseau — *Operating Systems: Three Easy Pieces* (OSTEP), chapitres *Files and Directories*, *File System Implementation* et *Crash Consistency: FSCK and Journaling*.
- Michael Kerrisk — *The Linux Programming Interface*, chapitres 14 (File Systems) et 18 (Directories and Links).
- Pages de manuel : `man 7 inode`, `man 5 ext4`, `man 1 stat`, `man 1 df`, `man 8 lsof` (Linux) ; `man 1 stat` (macOS).
- Documentation du noyau Linux — *Virtual Filesystem (VFS)* et *ext4 / XFS* (`docs.kernel.org`).
