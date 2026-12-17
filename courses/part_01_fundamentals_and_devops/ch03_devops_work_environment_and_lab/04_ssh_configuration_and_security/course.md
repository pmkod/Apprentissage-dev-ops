# 3.4. Configuration de SSH : clés asymétriques, `~/.ssh/config`, agent SSH et sécurité de base

> **Rattachement :** Partie 1 — Fondamentaux de l'informatique et du DevOps · Chapitre 3 — Environnement de travail et laboratoire DevOps local · Point `3.4` (`sources/table_of_contents.md`)

---

## 1. Intuition

L'administration à distance de serveurs Linux, les déploiements automatisés (Ansible, scripts CI/CD), les opérations Git et l'accès à travers des bastions réseau reposent sur **SSH** (*Secure Shell*, port TCP `22` par défaut).

L'authentification par mot de passe sur SSH pose trois problèmes majeurs en ingénierie :
1. **Vulnérabilité aux attaques par force brute et par bourrage d'identifiants** : tout serveur exposé sur Internet reçoit des milliers de tentatives de connexion automatisées par heure.
2. **Non-automatisabilité sécurisée** : stocker un mot de passe en clair dans un script ou une pipeline expose l'accès complet au serveur.
3. **Friction opérationnelle** : ressaisir des adresses IP, des ports, des utilisateurs et des chemins de clés pour chaque serveur multiplie les erreurs de cible.

La combinaison des **clés cryptographiques asymétriques** (`Ed25519`), de l'**agent SSH**, du fichier **`~/.ssh/config`** et d'un durcissement minimal du démon serveur (`sshd`) garantit des connexions chiffrées, fortement authentifiées et reproductibles.

---

## 2. Explication structurée

### 2.1. Fonctionnement cryptographique de l'authentification par clé publique

SSH v2 (RFC 4251 à RFC 4254) établit d'abord un canal chiffré et authentifie le **serveur** auprès du client grâce à sa clé d'hôte (*host key*), dont l'empreinte est mémorisée côté client dans `~/.ssh/known_hosts`. Cette étape empêche l'usurpation de serveur (*Man-in-the-Middle*).

Ensuite, pour authentifier le **client** sans jamais transmettre de secret sur le réseau, SSH utilise une paire de clés asymétriques générée sur le poste client :
- **Clé privée** (ex. `~/.ssh/id_ed25519_lab`) : reste exclusivement sur le poste client (chiffrée sur disque par une *passphrase*). Elle permet de produire une signature cryptographique.
- **Clé publique** (ex. `~/.ssh/id_ed25519_lab.pub`) : copiée dans `~/.ssh/authorized_keys` sur le serveur cible. Elle permet uniquement de vérifier une signature produite par la clé privée associée, sans permettre de la recalculer.

Déroulement de l'échange lors d'une connexion :

```text
Client (détient la clé privée)                          Serveur sshd (détient ~/.ssh/authorized_keys)
  │                                                        │
  │─── 1. Négociation TLS/KEX + vérification host key ────▶│  (empreinte vérifiée dans ~/.ssh/known_hosts)
  │─── 2. Propose l'identifiant de sa clé publique ───────▶│
  │                                                        │  Vérifie que la clé publique est autorisée
  │◀── 3. Envoie un défi (session ID + données) ───────────│
  │    Signe les données avec la clé privée                │
  │─── 4. Envoie la signature numérique ──────────────────▶│
  │                                                        │  Vérifie la signature avec la clé publique
  │◀── 5. Session shell chiffrée ouverte ──────────────────│
```

### 2.2. Choix de l'algorithme de clé

- **Ed25519** (`-t ed25519`) : algorithme recommandé par défaut depuis OpenSSH 6.5+. Courbe elliptique rapide, clés courtes (256 bits), résistant à plusieurs classes d'attaques par canaux auxiliaires.
- **RSA** (`-t rsa -b 4096`) : uniquement en repli si un équipement réseau ou serveur très ancien ne supporte pas Ed25519. Les clés RSA < 3072 bits et DSA (`ssh-dss`) sont obsolètes et rejetées par OpenSSH moderne.

### 2.3. Permissions Unix obligatoires

OpenSSH refuse délibérément d'utiliser une clé privée ou un fichier de configuration s'ils sont lisibles ou modifiables par d'autres utilisateurs locaux (`StrictModes yes` côté serveur, vérifications intégrées côté client) :

| Chemin | Permissions octales | Propriétaire | Justification |
| :--- | :--- | :--- | :--- |
| `~/.ssh` | `700` (`drwx------`) | Utilisateur courant | Empêche les autres utilisateurs de lister ou modifier le répertoire |
| `~/.ssh/id_ed25519*` (clé privée) | `600` (`-rw-------`) | Utilisateur courant | Lecture/écriture strictement réservée au propriétaire |
| `~/.ssh/id_ed25519*.pub` (clé publique) | `644` (`-rw-r--r--`) | Utilisateur courant | Données publiques non sensibles |
| `~/.ssh/config` | `600` (`-rw-------`) | Utilisateur courant | Évite l'injection de directives par un autre compte local |
| `~/.ssh/authorized_keys` (serveur) | `600` (`-rw-------`) | Utilisateur cible | Empêche un tiers local d'ajouter sa propre clé publique |

### 2.4. Rôle de `ssh-agent` et de `~/.ssh/config`

- **`ssh-agent`** : démon local en mémoire qui conserve les clés privées déchiffrées pendant la session utilisateur. Il répond aux requêtes de signature du client `ssh` sans réécrire la clé en clair sur disque et sans redemander la passphrase à chaque connexion.
- **`~/.ssh/config`** : fichier déclaratif côté client qui associe un alias court (`Host lab-srv01`) à une cible complète (`HostName`, `User`, `Port`, `IdentityFile`, `IdentitiesOnly yes`, `ProxyJump`). Un modèle complet et commenté est disponible dans [`exercises/ssh_config.example`](./exercises/ssh_config.example).

---

## 3. Pratique / Laboratoire

> **Systèmes cibles :** poste client macOS/Linux (étapes 3.1 à 3.4) et VM serveur Ubuntu/Debian de laboratoire (étape 3.5).
> **Avertissement :** ne modifiez pas vos propres clés ou configurations existantes sans sauvegarde préalable ; utilisez des noms de fichiers dédiés (`id_ed25519_lab`) pour le laboratoire.

### 3.1. Générer une paire de clés Ed25519 dédiée au labo (poste client)

```bash
# Générer une paire Ed25519 avec commentaire explicite et passphrase forte
# -a 100 augmente le nombre de tours KDF (bcrypt) pour ralentir le cassage hors-ligne de la passphrase
ssh-keygen -t ed25519 -a 100 -C "lab-devops@$(hostname)" -f ~/.ssh/id_ed25519_lab

# Vérifier les permissions des fichiers générés
ls -la ~/.ssh/id_ed25519_lab*
```

### 3.2. Déployer la clé publique sur la VM de laboratoire

```bash
# Remplacer 192.0.2.10 par l'adresse IP réelle de votre VM locale
ssh-copy-id -i ~/.ssh/id_ed25519_lab.pub devops@192.0.2.10

# Tester la connexion explicite avec cette clé (-o IdentitiesOnly=yes évite d'essayer d'autres clés)
ssh -i ~/.ssh/id_ed25519_lab -o IdentitiesOnly=yes devops@192.0.2.10
```

### 3.3. Charger la clé dans `ssh-agent`

```bash
# Linux (démarrer l'agent si non actif dans la session courante)
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519_lab

# macOS (stockage sécurisé de la passphrase dans le trousseau macOS)
ssh-add --apple-use-keychain ~/.ssh/id_ed25519_lab

# Lister les empreintes actuellement chargées en mémoire
ssh-add -l
```

### 3.4. Configurer `~/.ssh/config` à partir du modèle

Consultez le modèle commenté [`exercises/ssh_config.example`](./exercises/ssh_config.example) (utilisant les plages IP de documentation RFC 5737). Après avoir adapté un bloc `Host` dans votre `~/.ssh/config` (`chmod 600 ~/.ssh/config`), validez la configuration résolue sans ouvrir de connexion :

```bash
# Affiche la configuration effective évaluée par OpenSSH pour un alias donné
ssh -G lab-srv01 | grep -E '^(hostname|user|port|identityfile|identitiesonly|proxyjump) '
```

### 3.5. Durcissement minimal de `sshd` sur la VM serveur (Ubuntu/Debian)

> **Avertissement critique :** toute erreur dans la configuration `sshd` peut couper définitivement l'accès distant. **Avant** de désactiver l'authentification par mot de passe :
> 1. Vérifiez que la connexion par clé fonctionne déjà dans un **second terminal**.
> 2. Gardez votre session SSH active ouverte pendant tout le test.
> 3. Validez systématiquement la syntaxe avec `sudo sshd -t` avant de recharger le service.

```bash
# Sur la VM Ubuntu/Debian : créer un fichier dédié dans /etc/ssh/sshd_config.d/
# (évite d'éditer /etc/ssh/sshd_config directement et facilite l'automatisation)
sudo tee /etc/ssh/sshd_config.d/10-lab-hardening.conf > /dev/null <<'EOF'
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
AllowUsers devops
MaxAuthTries 3
EOF

# 1. OBLIGATOIRE : tester la syntaxe complète avant rechargement (code retour 0 = valide)
sudo sshd -t

# 2. Recharger sshd sans couper la session existante
sudo systemctl reload ssh

# 3. Depuis un AUTRE terminal sur votre poste hôte, vérifier la connexion par clé
#    avant de fermer cette session.
```

---

## 4. Pièges courants, sécurité et compromis

1. **Activer `ForwardAgent yes` sur des serveurs non fiables** : `ForwardAgent` expose le socket de votre `ssh-agent` local sur le serveur distant. Un utilisateur `root` compromis sur ce serveur intermédiaire peut utiliser votre agent pour s'authentifier auprès d'autres serveurs (tant que votre session reste ouverte). Pour rebondir via un bastion, utilisez **`ProxyJump`** (`ssh -J`), qui fait transiter un tunnel chiffré de bout en bout sans jamais exposer votre agent sur le bastion.
2. **Oublier `IdentitiesOnly yes` (`Too many authentication failures`)** : si votre agent SSH contient 6 clés, le client les propose une par une au serveur jusqu'à dépasser `MaxAuthTries` avant d'atteindre la bonne clé. Définir `IdentitiesOnly yes` force le client à ne présenter que la clé déclarée dans `IdentityFile`.
3. **Clé privée sans passphrase** : en cas de vol de poste ou de sauvegarde compromise, une clé sans passphrase donne un accès immédiat à tous les serveurs autorisés. Utiliser une passphrase forte + `ssh-agent` (ou trousseau OS) pour concilier sécurité et confort.
4. **Ignorer un avertissement `REMOTE HOST IDENTIFICATION HAS CHANGED!`** : ce message signale soit une réinstallation légitime de la VM de labo, soit une attaque *Man-in-the-Middle*. En production, ne jamais supprimer aveuglément l'entrée sans vérifier l'empreinte réelle du serveur auprès de l'équipe ou via la console cloud. En labo après reconstruction d'une VM, supprimer uniquement l'entrée concernée avec `ssh-keygen -R <ip_ou_hote>`.
5. **Compromis port SSH non standard (`Port 2222`)** : changer le port réduit le bruit des scans automatisés dans les logs, mais ne constitue pas une mesure de sécurité cryptographique. L'authentification par clé Ed25519, `PermitRootLogin no`, le pare-feu par IP source et les bastions restent les véritables défenses.

---

## 5. Vérification

### Questions de compréhension

1. Lors de l'authentification SSH par clé asymétrique, la clé privée transite-t-elle sur le réseau ? Décrivez comment le serveur vérifie l'identité du client.
2. Pourquoi `ProxyJump` est-il nettement plus sûr que `ForwardAgent yes` pour accéder à un serveur privé derrière un bastion ?
3. Quelle séquence exacte de vérifications faut-il appliquer avant et après avoir modifié `/etc/ssh/sshd_config.d/10-lab-hardening.conf` pour éviter de s'enfermer hors du serveur ?

### Mini-exercice pratique

1. À partir de [`exercises/ssh_config.example`](./exercises/ssh_config.example), écrivez un bloc `Host` pour votre VM de laboratoire locale.
2. Vérifiez la configuration effective avec `ssh -G <alias>` et confirmez que `identitiesonly` vaut `yes` et que `identityfile` pointe bien vers votre clé dédiée.
3. Connectez-vous avec `ssh -v <alias>` (mode verbeux) et repérez dans la sortie les lignes correspondant à : (a) la vérification de la clé d'hôte (`Host ... is known and matches`), (b) l'offre de la clé publique (`Offering public key`), et (c) l'acceptation (`Authenticated to ... using "publickey"`).

---

## 6. À retenir

- Générer des clés **Ed25519** protégées par passphrase (`ssh-keygen -t ed25519 -a 100`) et séparer les clés par contexte (labo, travail, Git).
- Respecter strictement les permissions : `700` sur `~/.ssh`, `600` sur les clés privées, `~/.ssh/config` et `authorized_keys`.
- Centraliser les connexions dans `~/.ssh/config` avec `IdentitiesOnly yes`, utiliser `ssh-agent` pour éviter les saisies répétées et privilégier **`ProxyJump`** plutôt que `ForwardAgent`.
- Sur le serveur (`sshd`), désactiver `PermitRootLogin` et `PasswordAuthentication` uniquement après avoir validé la connexion par clé, vérifié la syntaxe avec **`sshd -t`** et conservé une session ouverte.

---

## Références

- Pages de manuel OpenSSH : `man 1 ssh`, `man 1 ssh-keygen`, `man 1 ssh-agent`, `man 5 ssh_config`, `man 5 sshd_config`
- Documentation officielle OpenSSH : https://www.openssh.com/manual.html
- Spécifications IETF SSH v2 : RFC 4251 (Architecture), RFC 4252 (Authentication Protocol), RFC 4253 (Transport Layer Protocol)
- RFC 5737 : *IPv4 Address Blocks Reserved for Documentation* (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`)
