# 2.8. Introduction aux architectures distribuées et à leurs modes de défaillance

> **Rattachement au programme**
> - **Partie 1** : Fondamentaux de l'informatique et du DevOps
> - **Chapitre 2** : Fondamentaux des systèmes informatiques
> - **Point du sommaire** : `2.8. Introduction aux architectures distribuées et à leurs modes de défaillance`

---

## 1. Intuition

Sur une seule machine, un appel de fonction échoue ou réussit de façon déterministe et l'horloge système est unique. Dès qu'une application repose sur plusieurs nœuds reliés par un réseau (API stateless derrière un load balancer, base de données répliquée, cache distribué, file de messages), les pannes deviennent **partielles et ambiguës** : lorsqu'une requête expire après 2 secondes, le client ne sait pas si le paquet a été perdu avant d'arriver, si le serveur est mort en plein traitement, ou si le traitement a réussi et que seule la réponse s'est perdue sur le réseau.

Un ingénieur DevOps/SRE conçoit et opère ces systèmes en partant du principe que le réseau, les disques et les nœuds échoueront régulièrement : timeouts, retries bornés, backoff avec jitter, idempotence et découplage déterminent si une micro-panne reste invisible ou déclenche une panne globale en cascade.

---

## 2. Explication structurée

### 2.1. Pourquoi distribuer un système ?

Un système est réparti sur plusieurs machines pour deux raisons d'ingénierie distinctes :
1. **Disponibilité et tolérance aux pannes** : éliminer les points uniques de défaillance (**SPOF** — *Single Point of Failure*) en répliquant les instances applicatives et les données sur plusieurs zones de disponibilité (*Availability Zones*).
2. **Passage à l'échelle (*scalability*)** :
   - **Mise à l'échelle verticale (*scale-up*)** : augmenter CPU/RAM/disque d'un seul serveur (simple, mais bornée par le matériel et souvent liée à une coupure lors du redimensionnement).
   - **Mise à l'échelle horizontale (*scale-out*)** : ajouter des nœuds en parallèle derrière un répartiteur de charge ou partitionner (*sharding*) les données.

### 2.2. Les modes de défaillance propres aux systèmes distribués

Contrairement aux erreurs locales nettes, les systèmes distribués subissent cinq grandes classes de défaillances (cf. *Designing Data-Intensive Applications*, M. Kleppmann) :

1. **Pannes partielles et réseaux asynchrones** : les paquets peuvent être retardés, dupliqués, réordonnés ou perdus sans notification immédiate. L'absence de réponse est indistinguable d'une lenteur extrême.
2. **Partition réseau (*network partition* / *split-brain*)** : un lien réseau entre deux sous-ensembles de nœuds se coupe alors que chaque sous-ensemble reste en vie. Si deux nœuds de base de données s'élisent simultanément maître (*primary*) de chaque côté de la coupure et acceptent des écritures concurrentes, les données divergent (**split-brain**). Les systèmes distribués évitent ce scénario via un **quorum** (majorité stricte : `⌊N/2⌋ + 1`, d'où l'utilisation de clusters de 3 ou 5 nœuds pour etcd, Raft, ZooKeeper).
3. **Dérive d'horloges (*clock skew*)** : même avec NTP, les horloges physiques (`CLOCK_REALTIME`) de deux serveurs divergent de quelques millisecondes (voire sautent en arrière lors d'une resynchronisation). On ne peut pas se fier aux horodatages wall-clock seuls pour ordonner des événements distribués ; les mesures de durée locales doivent utiliser une horloge monotone (`CLOCK_MONOTONIC`).
4. **Pauses de processus** : une pause de ramasse-miettes (*garbage collection* JVM/Go), une migration de VM ou un swap disque peut figer un nœud pendant plusieurs secondes. Pendant cette pause, les autres nœuds le déclarent mort et réattribuent son bail (*lease*) ; à son réveil, l'ancien nœud peut tenter d'écrire avec un bail expiré.
5. **Défaillances en cascade et *retry storms*** : si un service aval ralentit, les clients sans timeout accumulent des threads/sockets bloqués jusqu'à saturer leurs propres ressources. Si tous les clients réessaient simultanément sans délai aléatoire (*thundering herd*), la charge sur le service déjà en difficulté est multipliée par 5 ou 10, empêchant toute reprise.

### 2.3. Compromis fondamentaux : CAP et PACELC

- **Théorème CAP** (Eric Brewer, formalisé par Seth Gilbert et Nancy Lynch) : en présence d'une **partition réseau (`P`)**, un système distribué répliqué doit choisir entre :
  - **Cohérence forte (`C` — *Consistency* / linéarisabilité)** : refuser certaines requêtes du côté minoritaire plutôt que de renvoyer ou accepter des données divergentes (ex. `etcd`, bases consensus Raft).
  - **Disponibilité (`A` — *Availability*)** : continuer à répondre sur chaque nœud joignable au risque de servir des données temporairement divergentes (cohérence à terme / *eventual consistency*).
- **Modèle PACELC** (Daniel Abadi) : complète CAP en rappelant que **même sans partition réseau (`E` — *Else*)**, il existe un compromis permanent entre **latence (`L`)** (répondre vite depuis le nœud local) et **cohérence (`C`)** (attendre la réplication synchrone sur les réplicas distants avant de répondre).

### 2.4. Mécanismes défensifs essentiels

| Mécanisme | Problème résolu | Mise en œuvre concrète |
| :--- | :--- | :--- |
| **Timeouts explicites** | Évite qu'un appel réseau ne bloque un thread/socket indéfiniment | Configurer séparément *connect timeout* (court, ex. 1–2 s) et *read/total timeout* |
| **Retries bornés** | Absorbe les micro-coupures et erreurs transitoires (`503`, `429`, reset TCP) | Limiter strictement le nombre de tentatives (ex. 3 à 5 max) et ne réessayer que sur erreurs transitoires |
| **Backoff exponentiel + Jitter** | Empêche la synchronisation des réessais (*thundering herd* / *retry storm*) | Plafond $t = \min(T_{\max}, T_{\text{base}} \cdot 2^{k-1})$ puis tirage aléatoire uniforme dans $[0, t]$ (*full jitter*) |
| **Idempotence** | Rend les retries sûrs même si la réponse s'est perdue après exécution côté serveur | Transmettre une **clé d'idempotence** (`Idempotency-Key`) stockée/dédupliquée côté serveur |
| **Circuit Breaker** | Évite d'envoyer du trafic vers un service aval manifestement en panne | Basculer en échec rapide (*fail fast*) après un seuil d'erreurs, puis sonder périodiquement (*half-open*) |
| **Sondes de santé & découplage** | Retire automatiquement un nœud défaillant du trafic | `readiness` vs `liveness` probes, files de messages asynchrones pour lisser les pics |

---

## 3. Pratique / Laboratoire

### 3.1. Laboratoire exécutable : timeout, retries bornés, backoff + jitter et idempotence

Le script [`exercises/retry_backoff_demo.py`](./exercises/retry_backoff_demo.py) simule un service distant subissant d'abord un dépassement de délai (*timeout*), puis une erreur transitoire `HTTP 503`, avant de répondre avec succès. Il démontre ensuite qu'une réémission avec la même clé d'idempotence (`Idempotency-Key`) renvoie le résultat mis en cache sans créer de doublon.

```bash
python3 exercises/retry_backoff_demo.py
```

Sortie vérifiée lors de l'exécution :
```text
=== 1. Appel initial avec défaillances transitoires ===
[Tentative 1/5] Appel avec timeout=0.15s, idempotency_key=dbec68e2...
  -> Échec transitoire : Délai expiré après 0.15s (latence distante estimée > 0.20s)
  -> Backoff exponentiel + full jitter : plafond=0.100s, attente réelle=0.064s
[Tentative 2/5] Appel avec timeout=0.15s, idempotency_key=dbec68e2...
  -> Échec transitoire : HTTP 503 Service Unavailable (surcharge temporaire)
  -> Backoff exponentiel + full jitter : plafond=0.200s, attente réelle=0.005s
[Tentative 3/5] Appel avec timeout=0.15s, idempotency_key=dbec68e2...
  -> Succès : ORDER_CREATED(key=dbec68e2)

=== 2. Démonstration d'idempotence (réémission avec la même clé) ===
Résultat initial  : ORDER_CREATED(key=dbec68e2)
Résultat réémis   : REPLAY_CACHE:ORDER_CREATED(key=dbec68e2)
```

### 3.2. Vérifier la synchronisation d'horloge NTP sur votre hôte

Les commandes suivantes sont en **lecture seule** :

**Sous Linux (Ubuntu/Debian avec `systemd-timesyncd` ou `chrony`) :**
```bash
# État de synchronisation NTP et décalage d'horloge (offset)
timedatectl status
# Si chrony est utilisé (courant sur serveurs production/cloud) :
chronyc tracking 2>/dev/null || true
```

**Sous macOS :**
```bash
# Vérifier le décalage horaire par rapport au serveur NTP configuré (lecture seule)
sntp time.apple.com 2>/dev/null || systemsetup -getusingnetworktime 2>/dev/null
```

---

## 4. Pièges courants, sécurité et compromis

### Pièges fréquents en production
- **Réessayer une opération non idempotente** : sans clé d'idempotence, un retry après un timeout sur `POST /payments` ou `POST /orders` peut facturer un client deux fois si la première requête avait bien été traitée mais que la réponse TCP a été perdue.
- **Multiplication des retries à travers plusieurs couches (*retry amplification*)** : si le service A fait 3 retries vers B, qui fait 3 retries vers C, qui fait 3 retries vers la base de données, une panne de la base multiplie le trafic par $3^3 = 27$. En pratique, il faut utiliser des **budgets de retries** (*retry budgets*) et propager une **échéance globale (*deadline*)** de bout en bout.
- **Réessayer sur des erreurs permanentes (`400 Bad Request`, `401`, `403`, `404`)** : consomme du CPU et du réseau inutilement ; seuls les échecs transitoires (`timeout`, `429`, `502`, `503`, `504`, coupure réseau) justifient un retry.
- **Cluster à nombre pair de nœuds (2 ou 4 nœuds) pour du consensus** : un cluster de 2 nœuds a un quorum de `2` (0 panne tolérée : pire qu'un seul nœud en disponibilité !). Un cluster de 3 nœuds tolère 1 panne (quorum = 2) ; 5 nœuds tolèrent 2 pannes (quorum = 3).

### Sécurité
- **Contrôle des dénis de service auto-infligés et externes** : limiter les tailles de requêtes, imposer des *timeouts* stricts sur la lecture des en-têtes/corps HTTP (protection contre les attaques de type *Slowloris*) et appliquer du *rate limiting* aux frontières réseau.
- **Authentification mutuelle entre services** : dans une architecture distribuée, le réseau interne n'est pas intrinsèquement fiable ; chiffrer et authentifier les flux inter-services (TLS / mTLS) protège contre l'écoute et l'usurpation en cas de compromission d'un nœud.

### Compromis d'architecture
- **Monolithe modulaire vs microservices distribués** : distribuer une application remplace des appels mémoire rapides (~nanosecondes, typés, fiables) par des appels réseau (millisecondes, sérialisation, pannes partielles, observabilité distribuée complexe). On n'introduit la distribution que lorsque les besoins réels de disponibilité, d'échelle indépendante ou d'organisation d'équipes justifient ce surcoût opérationnel.

---

## 5. Vérification

### Questions de compréhension
1. Pourquoi ajouter du **jitter** (aléa) au backoff exponentiel est-il indispensable lorsqu'un service redémarre après une panne de 30 secondes face à 2 000 clients connectés ?
2. Pourquoi un cluster consensus (ex. `etcd` dans Kubernetes) composé de 2 nœuds n'apporte-t-il **aucune** tolérance aux pannes par rapport à un cluster de 3 nœuds ?
3. Expliquez concrètement le scénario où un timeout côté client provoque une double écriture côté serveur si l'API n'est pas idempotente.

### Mini-exercice de diagnostic
Inspectez [`exercises/retry_backoff_demo.py`](./exercises/retry_backoff_demo.py) :
1. Exécutez le script tel quel et vérifiez à quelle tentative l'appel réussit.
2. Que se passe-t-il si vous instanciez temporairement `UnstableRemoteService(fail_first_n=10)` avec `max_attempts=5` ? Vérifiez que le client s'arrête proprement avec une erreur bornée au lieu de boucler à l'infini, puis rétablissez `fail_first_n=2`.

---

## 6. À retenir

- Les systèmes distribués améliorent la disponibilité et l'échelle horizontale, mais introduisent des pannes partielles, des partitions réseau, des dérives d'horloge et des cascades de défaillances.
- Un timeout ne prouve jamais que le serveur n'a pas exécuté l'opération : toute stratégie de retry doit s'appuyer sur l'**idempotence**.
- La résilience réseau de base combine **timeouts explicites**, **retries bornés sur erreurs transitoires uniquement**, **backoff exponentiel avec jitter** et **circuit breakers**.
- Les systèmes à consensus nécessitent un nombre impair de nœuds (3, 5) pour garantir un quorum strict et prévenir le *split-brain*.

---

## Références

- Martin Kleppmann — *Designing Data-Intensive Applications* (O'Reilly), chapitres 8 (*The Trouble with Distributed Systems*) et 9 (*Consistency and Consensus*).
- Marc Brooker — *Timeouts, retries, and backoff with jitter*, AWS Builders' Library (`aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/`).
- Betsy Beyer, Chris Jones, Jennifer Petoff, Niall Richard Murphy — *Site Reliability Engineering* (Google, `sre.google`), chapitres *Addressing Cascading Failures* et *Handling Overload*.
- Seth Gilbert, Nancy Lynch — *Brewer's Conjecture and the Feasibility of Consistent, Available, Partition-Tolerant Web Services* (ACM SIGACT News, 2002) ; Daniel Abadi — *Consistency Tradeoffs in Modern Distributed Database System Design* (IEEE Computer, 2012, PACELC).
