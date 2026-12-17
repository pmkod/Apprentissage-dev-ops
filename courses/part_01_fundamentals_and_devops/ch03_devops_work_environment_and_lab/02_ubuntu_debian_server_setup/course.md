# 3.2. Installation et prise en main d'un serveur Linux (Ubuntu Server / Debian)

> **Rattachement :** Partie 1 — Fondamentaux de l'informatique et du DevOps · Chapitre 3 — Environnement de travail et laboratoire DevOps local · Point `3.2` (`sources/table_of_contents.md`)

---

## 1. Intuition

Un serveur Linux en production ne possède presque jamais d'interface graphique (pas de GNOME, pas de KDE, pas de serveur d'affichage X11/Wayland). L'absence d'interface graphique répond à trois exigences opérationnelles :
1. **Réduction de la surface d'attaque** : moins de paquets installés signifie moins de bibliothèques vulnérables à corriger.
2. **Efficacité des ressources** : la RAM et le CPU restent entièrement disponibles pour les services applicatifs plutôt que pour le rendu graphique.
3. **Automatisation et reproductibilité** : toute opération réalisée en ligne de commande (CLI) peut être journalisée, scriptée et automatisée via SSH, cloud-init ou Ansible.

Savoir installer une image serveur minimale (Ubuntu Server LTS ou Debian Stable) et effectuer les vérifications de base dès le premier démarrage constitue le socle indispensable avant d'aborder l'administration système avancée (Partie 2).

---

## 2. Explication structurée

### 2.1. Ubuntu Server LTS vs Debian Stable en laboratoire et en production

Les deux distributions partagent le gestionnaire de paquets `dpkg` / `apt` et la même organisation générale sous `/etc`, mais répondent à des cycles de vie différents :

| Critère | Ubuntu Server LTS (ex. 24.04 Noble) | Debian Stable (ex. 12 Bookworm / 13 Trixie) |
| :--- | :--- | :--- |
| **Cycle de sortie** | Tous les 2 ans (avril des années paires) | Environ tous les 2 ans (sans date fixe, publié quand prêt) |
| **Support standard** | 5 ans (mises à jour de sécurité principales) | ~3 ans + ~2 ans LTS communautaire |
| **Fraîcheur des paquets** | Noyau et paquets plus récents ; support matériel récent | Paquets très conservateurs, priorité maximale à la stabilité |
| **Outils préinstallés** | `cloud-init`, `netplan`, `snapd` (sur image standard) | Installation extrêmement minimale par défaut (très peu de services actifs) |
| **Usage courant** | Images cloud (AWS/GCP/Azure), nœuds Kubernetes, labs rapides | Serveurs critiques, images de conteneurs de base (`debian:bookworm-slim`) |

### 2.2. Paramètres critiques lors d'une installation manuelle (ISO)

Lorsqu'on installe Debian ou Ubuntu Server depuis une image ISO (par exemple dans UTM, VirtualBox ou KVM) :
- **Mode d'installation** : choisir l'installation **minimale** (*Ubuntu Server minimized* ou Debian sans environnement de bureau — décocher *Debian desktop environment* dans `tasksel`, cocher uniquement *SSH server* et *standard system utilities*).
- **Réseau** : DHCP par défaut pour un premier labo (adresse IP statique étudiée en Partie 2). Vérifier que le nom d'hôte (*hostname*) est explicite (ex. `lab-ubuntu-01`).
- **Partitionnement** : le partitionnement guidé sur tout le disque (avec LVM si proposé) convient pour un premier labo ; en production, on isole souvent `/var`, `/var/log` et `/tmp` pour éviter qu'un log saturé bloque le système entier.
- **Compte utilisateur** : créer un utilisateur standard non-root dès l'installation. Sur Ubuntu, le compte `root` est verrouillé par défaut et l'utilisateur créé appartient au groupe `sudo`. Sur Debian, si un mot de passe `root` est défini lors de l'installation, le paquet `sudo` n'est pas configuré automatiquement pour l'utilisateur standard (si le mot de passe `root` est laissé vide, l'installeur installe et configure `sudo` automatiquement).
- **Serveur OpenSSH** : cocher l'installation de `openssh-server` afin de pouvoir administrer la VM depuis le terminal de l'hôte plutôt que depuis la console graphique de l'hyperviseur (qui gère mal le copier-coller).

### 2.3. Séquence de premier démarrage (baseline d'un serveur neuf)

Dès la première connexion sur un serveur nouvellement provisionné, quatre étapes systématiques s'imposent :
1. **Mettre à jour l'index et les paquets de sécurité** via `apt`.
2. **Vérifier ou créer un utilisateur dédié avec élévation `sudo`** afin de ne jamais travailler en session `root` permanente.
3. **Inspecter l'état matériel, système et réseau** (version OS/noyau, CPU, RAM, disques, IP, routes, ports ouverts).
4. **Activer les mises à jour de sécurité automatiques** (`unattended-upgrades`) et installer le strict minimum d'outils de diagnostic (`curl`, `ca-certificates`, `gnupg`, `iproute2`, `less`, `vim` ou `nano`).

---

## 3. Pratique / Laboratoire

> **Système cible :** VM Ubuntu Server 24.04 LTS ou Debian 12+ (exécuté dans la VM de laboratoire, jamais sur le poste hôte).
> **Avertissement :** les commandes avec `sudo` modifient l'état du système invité (paquets, utilisateurs, permissions).

### 3.1. Mise à jour du système et outils de diagnostic de base

```bash
# 1. Mettre à jour l'index local des dépôts (ne modifie aucun paquet installé)
sudo apt update

# 2. Appliquer les mises à jour disponibles (correctifs de sécurité inclus)
sudo apt upgrade -y

# 3. Installer uniquement les outils essentiels de diagnostic et de gestion
sudo apt install -y ca-certificates curl gnupg sudo less tmux unattended-upgrades

# 4. Nettoyer les paquets devenus inutiles et le cache d'archives
sudo apt autoremove -y
```

### 3.2. Créer un utilisateur non-root avec accès `sudo`

À exécuter si vous êtes connecté en `root` (cas fréquent sur Debian minimal ou certains VPS) :

```bash
# Créer l'utilisateur interactivement (définit mot de passe, répertoire /home/devops, shell /bin/bash)
sudo adduser devops

# Ajouter l'utilisateur au groupe sudo
sudo usermod -aG sudo devops

# Vérifier l'appartenance aux groupes
id devops

# Tester la bascule vers le nouvel utilisateur et l'élévation de privilèges
su - devops
sudo whoami   # Doit retourner : root
```

> **Note :** Pour modifier manuellement le fichier `/etc/sudoers`, toujours utiliser `sudo visudo` (ou un fichier dans `/etc/sudoers.d/` vérifié avec `sudo visudo -cf /etc/sudoers.d/mon_fichier`). Une erreur de syntaxe dans `/etc/sudoers` casse complètement la commande `sudo`.

### 3.3. Vérification de l'identité système, des ressources et du réseau

Toutes les commandes suivantes sont en **lecture seule** :

```bash
# Identité de la machine, OS et noyau
hostnamectl
uname -r

# Ressources CPU, mémoire et stockage
lscpu | grep -E 'Architecture|Model name|CPU\(s\):'
free -h
df -hT -x tmpfs -x devtmpfs

# Charge système et temps de fonctionnement
uptime

# Interfaces réseau, adresses IP et table de routage
ip -br addr show
ip route show

# Vérifier la résolution DNS et la connectivité sortante
getent hosts debian.org
curl -I --max-time 5 https://deb.debian.org

# Lister les ports TCP/UDP actuellement en écoute (surface d'exposition locale)
sudo ss -tulnp
```

---

## 4. Pièges courants, sécurité et compromis

1. **Travailler en permanence sous `root`** : toute erreur de frappe (chemin erroné, redirection mal placée) s'exécute sans aucune barrière de permission et aucune trace d'imputabilité par utilisateur dans les logs `sudo` (`/var/log/auth.log` ou `journalctl -u sudo`). Toujours utiliser un compte non-root et invoquer `sudo` ponctuellement.
2. **Confusion entre `apt upgrade` et `apt full-upgrade` (`dist-upgrade`)** : `apt upgrade` ne supprime jamais de paquets existants pour résoudre un conflit de dépendances ; `apt full-upgrade` peut supprimer des paquets (ex. transitions de bibliothèques). En production, toujours exécuter `apt upgrade --simulate` (ou inspecter la liste sans `-y`) avant d'accepter une suppression de paquets.
3. **Oublier de redémarrer après une mise à jour du noyau** : `apt upgrade` installe le nouveau noyau dans `/boot`, mais le noyau en mémoire reste l'ancien jusqu'au redémarrage. Sur Ubuntu/Debian, la présence du fichier `/var/run/reboot-required` indique qu'un redémarrage est nécessaire pour activer les correctifs noyau/libc.
4. **Services réseau exposés par inadvertance** : dès le premier démarrage, vérifier `sudo ss -tulnp`. Sur un serveur minimal, seul `sshd` (port `22/tcp`) — et éventuellement un résolveur local sur `127.0.0.53` (`systemd-resolved`) — doit écouter. Tout service écoutant sur `0.0.0.0` ou `[::]` sans justification doit être arrêté ou lié à `127.0.0.1`.
5. **Compromis `unattended-upgrades` automatique vs maintenance planifiée** : activer les correctifs de sécurité automatiques réduit fortement la fenêtre d'exposition aux CVE, mais sur des serveurs critiques en production, un redémarrage automatique non coordonné peut provoquer une indisponibilité. En pratique : mises à jour de sécurité automatiques activées, mais redémarrage contrôlé par fenêtre de maintenance ou reconstruction immuable d'image.

---

## 5. Vérification

### Questions de compréhension

1. Quelle différence fonctionnelle existe-t-il entre `sudo apt update` et `sudo apt upgrade` ?
2. Pourquoi faut-il utiliser `visudo` au lieu d'éditer directement `/etc/sudoers` avec `nano` ou `vim` ?
3. Comment vérifier sur un serveur Ubuntu/Debian fraîchement installé quels processus écoutent sur des ports réseau et sur quelles adresses IP ils sont liés ?

### Mini-exercice pratique

Connectez-vous à votre VM Ubuntu Server ou Debian de laboratoire, puis produisez un état des lieux en une seule passe :
1. Vérifiez si des mises à jour sont en attente sans rien modifier (`apt list --upgradable`).
2. Vérifiez l'utilisateur courant (`id`), l'espace disque disponible sur `/` (`df -h /`) et la mémoire disponible (`free -h`).
3. Listez tous les sockets en écoute (`sudo ss -tulnp`) et identifiez le nom du processus qui écoute sur le port `22`.
4. Vérifiez si le fichier `/var/run/reboot-required` existe.

---

## 6. À retenir

- Un serveur Linux DevOps s'installe **sans interface graphique**, avec le strict minimum de paquets (`openssh-server` + utilitaires standard).
- Les premières actions sur toute machine neuve sont : `apt update && apt upgrade`, création/vérification d'un compte **non-root avec `sudo`**, et audit initial des ressources et ports ouverts (`ss -tulnp`).
- Ne jamais travailler dans un shell `root` persistant : utiliser `sudo` pour conserver la traçabilité et limiter l'impact des erreurs humaines.
- Vérifier `/var/run/reboot-required` après une mise à jour pour savoir si un nouveau noyau ou une mise à jour critique de `glibc` attend un redémarrage.

---

## Références

- Documentation officielle Ubuntu Server : https://ubuntu.com/server/docs
- Manuel de l'administrateur Debian (*The Debian Administrator's Handbook*) : https://debian-handbook.info/
- Pages de manuel Linux : `man 8 apt`, `man 8 visudo`, `man 8 ss`, `man 8 ip`, `man 1 hostnamectl`
- *UNIX and Linux System Administration Handbook* (Evi Nemeth et al., 5e éd.) — installation, gestion des paquets et privilèges `sudo`.
