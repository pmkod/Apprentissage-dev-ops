# 2.6. Architecture client-serveur, sockets et flux réseau

> **Rattachement au programme**
> - **Partie 1** : Fondamentaux de l'informatique et du DevOps
> - **Chapitre 2** : Fondamentaux des systèmes informatiques
> - **Point du sommaire** : `2.6. Architecture client-serveur, sockets et flux réseau`

---

## 1. Intuition

Presque toutes les opérations DevOps consistent à diagnostiquer ou sécuriser une communication réseau entre processus : un reverse proxy Nginx qui n'arrive pas à joindre un backend Python (`502 Bad Gateway` / `Connection refused`), un conteneur dont le service écoute sur `127.0.0.1` au lieu de `0.0.0.0` et reste injoignable depuis l'extérieur, ou un pool de connexions saturé par des milliers de sockets en état `TIME_WAIT` ou `CLOSE_WAIT`.

Pour dépanner ces pannes en quelques secondes au lieu de tâtonner, il faut comprendre exactement comment le modèle **client-serveur**, les **sockets** du noyau, le **quadruplet TCP** et les états de connexion gouvernent chaque flux réseau.

---

## 2. Explication structurée

### 2.1. Modèle client-serveur et cycle de vie d'un socket

Un **socket** est une interface fournie par le noyau (représentée en espace utilisateur par un **descripteur de fichier**) permettant à un processus d'émettre et de recevoir des octets sur le réseau (IPv4 `AF_INET`, IPv6 `AF_INET6`) ou en local sur la même machine (`AF_UNIX`, socket de domaine Unix sans passer par la pile IP).

Dans une architecture **client-serveur** sur **TCP** (`SOCK_STREAM`) :

```text
SERVEUR (passif)                                CLIENT (actif)
1. socket(AF_INET, SOCK_STREAM)                 1. socket(AF_INET, SOCK_STREAM)
2. bind(IP_locale, port_fixe ex. 8080)          2. connect(IP_serveur, 8080)
3. listen(backlog) -> état LISTEN                  (le noyau choisit un port éphémère ex. 54107)
                                                   ----- SYN ---------------------->
                                                   <---- SYN-ACK -------------------
                                                   ----- ACK ---------------------->
4. accept() -> nouveau fd (état ESTABLISHED)       connect() retourne (ESTABLISHED)
5. recv() / send()  <==== flux d'octets ====>   3. send() / recv()
6. close()          <---- FIN / ACK -------->   4. close()
```

### 2.2. Adresses d'écoute (`bind`), ports et quadruplet TCP

Une connexion TCP active est identifiée de manière unique par le noyau grâce à un **quadruplet (4-tuple)** :
`(IP_source, port_source, IP_destination, port_destination)`

- **Ports bien connus (`0–1023`)** : réservés sur Linux aux processus privilégiés (`root` ou capability `CAP_NET_BIND_SERVICE`), ex. SSH `22`, HTTP `80`, HTTPS `443`.
- **Ports enregistrés (`1024–49151`)** : couramment utilisés par les services applicatifs (ex. PostgreSQL `5432`, Redis `6379`, HTTP applicatif `8080`).
- **Ports éphémères** : alloués automatiquement par le noyau au client lors de `connect()` (ex. `32768–60999` par défaut sous Linux dans `/proc/sys/net/ipv4/ip_local_port_range`, `49152–65535` selon l'IANA et sous macOS).

Différence cruciale entre les adresses IP d'écoute (`bind`) :
- **`127.0.0.1` (`::1` en IPv6)** : interface de bouclage (*loopback*, `lo`/`lo0`). Seuls les processus situés dans le même espace réseau local peuvent se connecter.
- **`0.0.0.0` (`::` en IPv6)** : écoute sur **toutes** les interfaces réseau disponibles de la machine (ou du conteneur).
- **IP spécifique (ex. `10.0.1.15`)** : écoute uniquement sur l'interface portant cette adresse (ex. réseau privé interne).

### 2.3. TCP vs UDP

| Critère | TCP (`SOCK_STREAM`, RFC 9293) | UDP (`SOCK_DGRAM`, RFC 768) |
| :--- | :--- | :--- |
| Mode | Orienté connexion (handshake en 3 temps) | Sans connexion (datagrammes indépendants) |
| Fiabilité | Acquittements, retransmissions, ordre garanti | Aucune garantie de livraison ni d'ordre au niveau transport |
| Contrôle de flux et congestion | Oui (fenêtre glissante, CUBIC/BBR) | Non (géré par l'application si nécessaire, ex. QUIC) |
| Format | Flux continu d'octets (le protocole applicatif doit délimiter les messages) | Frontières de datagrammes préservées |
| Cas d'usage typiques | HTTP/1.1, HTTP/2, SSH, PostgreSQL, gRPC, TLS | DNS, NTP, syslog/métriques StatsD, WireGuard, HTTP/3 (QUIC) |

### 2.4. États TCP clés pour le diagnostic

- **`LISTEN`** : le serveur attend des connexions entrantes sur ce port.
- **`SYN_SENT` / `SYN_RECV`** : négociation TCP en cours. Un client bloqué en `SYN_SENT` signale généralement un pare-feu qui rejette silencieusement les paquets (`DROP`) ou un problème de routage.
- **`ESTABLISHED`** : connexion active, transfert bidirectionnel en cours.
- **`TIME_WAIT`** : état normal du côté qui a initié la fermeture active (*active close*), conservé pendant 2×MSL (60 s codés en dur sous Linux) pour éviter que d'anciens paquets retardés ne corrompent une nouvelle connexion réutilisant le même quadruplet.
- **`CLOSE_WAIT`** : le pair distant a envoyé `FIN` (il a fermé sa partie), le noyau a acquitté, mais l'application locale n'a pas encore appelé `close()`. Une accumulation de `CLOSE_WAIT` révèle presque toujours une **fuite de sockets** dans le code applicatif.

### 2.5. Traversée de la pile réseau

Lors d'un `send()` applicatif, le noyau encapsule les données successivement :
`Données applicatives (HTTP/SQL)` → `Segment TCP (ports, séquences)` → `Paquet IP (IP src/dst, routage)` → `Trame Ethernet (adresses MAC)` → tampon anneau (*ring buffer*) de la carte réseau (NIC) → transfert DMA vers le média physique. À la réception, la carte réseau déclenche une interruption (IRQ/NAPI) et la pile noyau désencapsule vers le tampon de réception du socket jusqu'à l'appel `recv()` du processus.

---

## 3. Pratique / Laboratoire

### 3.1. Inspecter les sockets en écoute et connexions actives

**Sous Linux (`ss`, outil moderne remplaçant `netstat`) :**
```bash
# Lister tous les sockets TCP et UDP en écoute avec le processus associé (-p nécessite sudo pour les autres users)
ss -tulnp

# Compter les connexions TCP par état (ESTABLISHED, TIME_WAIT, CLOSE_WAIT...)
ss -tan | awk 'NR>1 {print $1}' | sort | uniq -c

# Consulter la plage de ports éphémères Linux
cat /proc/sys/net/ipv4/ip_local_port_range
```

**Sous macOS (`ss` n'existe pas ; utiliser `lsof` ou `netstat`) :**
```bash
# Lister les sockets TCP en écoute (LISTEN) avec le nom du processus et le PID
lsof -nP -iTCP -sTCP:LISTEN

# Lister les connexions réseau TCP actives sans résolution DNS (-n)
netstat -an -p tcp | head -n 25

# Consulter la plage de ports éphémères macOS
sysctl net.inet.ip.portrange.first net.inet.ip.portrange.last
```

### 3.2. Laboratoire exécutable : flux client-serveur TCP complet

Le script [`exercises/tcp_echo_demo.py`](./exercises/tcp_echo_demo.py) crée un serveur TCP sur `127.0.0.1` avec le port `0` (le noyau attribue un port libre), le démarre dans un thread, établit une connexion depuis un client socket, affiche les deux extrémités du quadruplet TCP ainsi que les octets échangés, puis ferme les deux sockets.

```bash
python3 exercises/tcp_echo_demo.py
```

Sortie vérifiée lors de l'exécution :
```text
[SERVEUR] Socket en écoute sur 127.0.0.1:54106
[CLIENT]  Connecté : local=127.0.0.1:54107 -> distant=127.0.0.1:54106
[SERVEUR] Connexion acceptée : local=127.0.0.1:54106 <-> distant=127.0.0.1:54107
[CLIENT]  Envoyé (16 octets) : b'ping healthcheck'
[SERVEUR] Reçu (16 octets) : b'ping healthcheck'
[SERVEUR] Envoyé (20 octets) : b'ACK:PING HEALTHCHECK'
[CLIENT]  Reçu (20 octets) : b'ACK:PING HEALTHCHECK'
[SYSTÈME] Sockets client et serveur fermés proprement.
```

Observez que le noyau a attribué le port éphémère `54107` au client pour dialoguer avec le port `54106` du serveur : les deux processus partagent le même quadruplet inversé.

---

## 4. Pièges courants, sécurité et compromis

### Pièges fréquents en production
- **Service lié sur `127.0.0.1` dans un conteneur** : un conteneur possède son propre namespace réseau (`lo` privé). Si un serveur Flask, Node.js ou Go écoute sur `127.0.0.1:8080`, même en publiant `-p 8080:8080`, les requêtes arrivant sur l'interface `eth0` du conteneur reçoivent `Connection refused`. Il faut écouter sur `0.0.0.0:8080` à l'intérieur du conteneur, puis restreindre l'exposition sur l'hôte si nécessaire (`-p 127.0.0.1:8080:8080`).
- **Distinguer `Connection refused` (RST) et timeout (`SYN_SENT`)** :
  - `Connection refused` signifie que le paquet a atteint la machine cible mais qu'aucun processus n'écoute sur ce port (ou qu'un pare-feu répond activement par `REJECT`/RST).
  - Un timeout signifie généralement un filtrage silencieux (`DROP`), une route manquante ou un hôte éteint.
- **Épuisement des descripteurs de fichiers (`EMFILE: Too many open files`)** : chaque socket ouvert consomme un descripteur de fichier. Un serveur à forte concurrence bloqué à la limite par défaut (`ulimit -n`, souvent `1024`) refuse toute nouvelle connexion.
- **Épuisement de ports éphémères** : un reverse proxy ouvrant des milliers de courtes connexions TCP par seconde vers un même backend `(IP, port)` sans *connection pooling* (`keep-alive`) peut saturer la plage de ports éphémères en `TIME_WAIT`.

### Sécurité
- **Exposition involontaire sur `0.0.0.0`** : lier Redis, PostgreSQL ou une interface d'administration sur `0.0.0.0` sur un serveur doté d'une IP publique l'expose immédiatement à Internet. Combiner écoute sur l'IP privée (`127.0.0.1` ou sous-réseau privé), pare-feu (*Security Group* / `nftables`) et authentification + chiffrement **TLS**.
- **Saturation de la file `SYN` (*SYN flood*)** : envoi massif de `SYN` sans `ACK` pour remplir la file d'attente `listen()`. Le noyau Linux s'en protège notamment via `net.ipv4.tcp_syncookies=1`.

### Compromis d'architecture
- **Socket TCP loopback (`127.0.0.1`) vs socket Unix (`AF_UNIX`)** : entre deux processus sur le même hôte (ex. Nginx → PHP-FPM ou client local → démon Docker `/var/run/docker.sock`), un socket Unix évite l'en-tête TCP/IP et les ports éphémères, et bénéficie des permissions POSIX sur le fichier socket ; en revanche, il n'est pas routable entre deux machines distantes.
- **Connexions persistantes (*keep-alive* / pools) vs connexions éphémères** : la réutilisation de connexions économise le handshake TCP (1 RTT) et TLS (1 à 2 RTT) ainsi que le CPU, mais impose un équilibrage de charge adapté au niveau L7 (HTTP/gRPC) car un load balancer L4 ne rééquilibre pas une connexion déjà ouverte.

---

## 5. Vérification

### Questions de compréhension
1. Sur un serveur Linux, `ss -tan` montre 4 500 connexions en état `CLOSE_WAIT` vers une base de données. S'agit-il d'un problème réseau externe ou d'un bug dans l'application locale ? Justifiez par la mécanique TCP.
2. Un conteneur démarre correctement (`status Up`) mais un `curl http://localhost:8080` depuis l'hôte échoue alors que `-p 8080:8080` est configuré. Citez deux causes liées au `bind()` ou aux sockets à vérifier immédiatement.
3. Pourquoi le quadruplet TCP permet-il à un serveur web d'accepter simultanément 10 000 connexions entrantes sur le seul port `443` ?

### Mini-exercice de diagnostic
1. Exécutez `python3 exercises/tcp_echo_demo.py` et identifiez le port serveur, le port éphémère client et le nombre exact d'octets envoyés et reçus.
2. Sur votre machine, lancez `ss -tulnp` (Linux) ou `lsof -nP -iTCP -sTCP:LISTEN` (macOS). Repérez un service qui écoute uniquement sur `127.0.0.1` et un autre (le cas échéant) sur `*` / `0.0.0.0`, et expliquez la différence d'exposition réseau entre les deux.

---

## 6. À retenir

- Un socket est un descripteur de fichier géré par le noyau qui relie un processus en espace utilisateur à la pile réseau (ou à un autre processus local via `AF_UNIX`).
- Chaque connexion TCP est identifiée par le quadruplet `(IP_src, port_src, IP_dst, port_dst)` et suit une machine à états stricte (`LISTEN`, `ESTABLISHED`, `TIME_WAIT`, `CLOSE_WAIT`).
- L'adresse de `bind()` (`127.0.0.1` vs `0.0.0.0`) détermine directement l'accessibilité réseau et la surface d'attaque d'un service.
- En diagnostic réseau, la distinction entre `Connection refused`, timeout, `CLOSE_WAIT` et saturation de descripteurs (`ulimit -n`) permet d'isoler rapidement la couche responsable.

---

## Références

- James F. Kurose, Keith W. Ross — *Computer Networking: A Top-Down Approach*, chapitres 2 (Application Layer — Socket Programming) et 3 (Transport Layer).
- IETF RFC 9293 — *Transmission Control Protocol (TCP)* (remplace RFC 793) ; IETF RFC 768 — *User Datagram Protocol (UDP)*.
- Michael Kerrisk — *The Linux Programming Interface*, chapitres 56 à 61 (Sockets).
- Pages de manuel : `man 7 socket`, `man 7 tcp`, `man 8 ss` (Linux) ; `man 8 lsof`, `man 1 netstat` (macOS).
