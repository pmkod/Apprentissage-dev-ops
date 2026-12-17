# 1.1. Qu'est-ce que le DevOps ? Problème résolu et origines

- **Partie** : Partie 1 — Fondamentaux de l'informatique et du DevOps
- **Chapitre** : Chapitre 1 — Introduction au DevOps, au SRE et au Platform Engineering
- **Point du sommaire** : `1.1. Qu'est-ce que le DevOps ? Problème résolu et origines`

---

## 1. Intuition

Dans une organisation informatique classique, deux groupes poursuivent des objectifs opérationnels contradictoires :

- Les **développeurs (Dev)** sont évalués sur la vitesse à laquelle ils livrent de nouvelles fonctionnalités et corrigent des anomalies applicatives. Chaque changement de code est pour eux un progrès.
- Les **équipes d'exploitation et d'infrastructure (Ops)** sont évaluées sur la disponibilité, la stabilité et la sécurité des systèmes en production. Chaque changement de code, de dépendance ou de configuration représente un risque d'incident.

Lorsque ces deux équipes travaillent en silos séparés, avec des outils, des tickets et des environnements différents, les mises en production deviennent rares, volumineuses, manuelles et risquées. Un déploiement trimestriel agrège des centaines de commits : si un bug survient, l'origine exacte de la défaillance est difficile à isoler, le retour arrière (*rollback*) est lent ou incertain, et la production reste dégradée.

Le **DevOps** n'est ni un outil spécifique ni un simple intitulé de poste. C'est un **ensemble de pratiques d'ingénierie, de principes organisationnels et d'outillages automatisés** visant à supprimer cette friction entre développement et exploitation afin de livrer des changements logiciels fréquents, fiables, sécurisés et réversibles en production.

---

## 2. Explication structurée

### 2.1. Le conflit structurel avant le DevOps

Dans le modèle historique cloisonné, le transfert d'une application du développement vers la production reposait sur des tickets manuels, des documents d'installation (parfois obsolètes) et des interventions humaines sur les serveurs. En littérature DevOps, cette frontière organisationnelle est désignée par l'expression historique *Wall of Confusion* (terme popularisé dès les débuts du mouvement pour nommer la séparation des responsabilités et des incitations entre Dev et Ops).

Les conséquences techniques directes de cette séparation sont mesurables :

| Symptôme en production | Cause technique et organisationnelle |
| :--- | :--- |
| « Ça marche sur ma machine » | Différences de version d'OS, de bibliothèques système, de variables d'environnement ou de configuration réseau entre le poste de développement et le serveur de production. |
| Déploiements nocturnes ou le week-end | Procédures manuelles longues, non testées de manière répétée, générant des interruptions de service (*downtime*). |
| Dérive de configuration (*configuration drift*) | Modifications manuelles réalisées en urgence sur des serveurs via SSH sans mise à jour du code source ou de la documentation. |
| Temps de diagnostic élevé | Absence de logs structurés, de métriques applicatives partagées et de corrélation entre un commit précis et un incident de production. |
| Accumulation de lots volumineux (*large batches*) | Plus le délai entre deux livraisons est long, plus le volume de changements cumulés augmente, ce qui multiplie les interactions imprévues au moment du déploiement. |

### 2.2. Origines historiques du mouvement DevOps

Le DevOps résulte de la convergence de plusieurs mouvements techniques apparus entre 2001 et 2010 :

1. **Manifeste Agile (2001)** : accélération des itérations de développement (sprints courts, livraison incrémentale), ce qui a déplacé le goulot d'étranglement vers les phases de test, d'intégration et de mise en production.
2. **Infrastructure programmable et cloud (années 2000)** : l'apparition de la virtualisation, d'outils de gestion de configuration (CFEngine, Puppet, Chef) et du cloud public (lancement d'AWS EC2 et S3 en 2006) a permis de traiter les serveurs et les réseaux par API et par code.
3. **Conférence Velocity 2009** : John Allspaw et Paul Hammond (Flickr) présentent *10+ Deploys Per Day: Dev and Ops Cooperation at Flickr*, démontrant qu'une fréquence de déploiement élevée combinée à l'automatisation et aux drapeaux de fonctionnalités (*feature flags*) améliore la stabilité au lieu de la dégrader.
4. **DevOpsDays Gand (2009)** : Patrick Debois organise en Belgique la première conférence *DevOpsDays* (octobre 2009), donnant son nom au mouvement à partir de la contraction de *Development* et *Operations*.
5. **Formalisation des pratiques (2010–2018)** : publication de *Continuous Delivery* (Jez Humble et David Farley, 2010), *The Phoenix Project* (Gene Kim et al., 2013), *The DevOps Handbook* (2016) et *Accelerate* (Nicole Forsgren, Jez Humble, Gene Kim, 2018).

### 2.3. Définition opérationnelle pour un ingénieur

Sur le plan technique, appliquer le DevOps consiste à unifier le cycle de vie logiciel autour de cinq propriétés vérifiables :

```text
Code source + Configuration + Infrastructure (versionnés dans Git)
        │
        ▼
  Tests automatisés + Build reproductible (CI)
        │
        ▼
  Déploiement automatisé et réversible (CD)
        │
        ▼
  Exécution en production + Télémétrie (logs, métriques, traces)
        │
        └──────────► Boucle de rétroaction rapide vers Dev et Ops
```

- **Reproductibilité** : les artefacts applicatifs et l'infrastructure sont décrits en code (*Infrastructure as Code*) plutôt que configurés manuellement.
- **Petits lots (*small batches*)** : chaque mise en production embarque un changement limité, plus facile à tester, à observer et à annuler.
- **Automatisation des tâches répétitives** : compilation, tests, analyse de sécurité, provisionnement et déploiement sont exécutés par des pipelines déterministes.
- **Responsabilité partagée** : l'équipe qui écrit le code participe à sa mise en production, à son observabilité et à la compréhension de son comportement en exploitation.
- **Amélioration continue guidée par les données** : les décisions d'architecture et de processus s'appuient sur des métriques mesurées et des analyses post-incident factuelles.

---

## 3. Pratique / Laboratoire

Même avant d'installer des outils complexes, il est possible d'auditer concrètement la chaîne de livraison d'un projet réel ou personnel en cartographiant son flux de valeur (*Value Stream Mapping* minimal).

### Exercice de diagnostic d'un flux de livraison (sans outil externe)

Sur un projet existant (ou sur un scénario d'application web classique : dépôt Git + serveur Linux + base de données), mesure ou estime les étapes entre un `git commit` et l'exécution en production :

```markdown
| Étape | Action réalisée | Manuel ou Automatisé ? | Temps d'exécution | Temps d'attente |
| :--- | :--- | :--- | :--- | :--- |
| 1. Validation code | Tests unitaires + lint | Automatisé (CI) | 3 min | 0 min |
| 2. Revue | Pull Request relue par un pair | Manuel | 15 min | 6 h |
| 3. Packaging | Build de l'artefact / image | Automatisé | 4 min | 0 min |
| 4. Provisionnement | Préparation environnement staging | Manuel (ticket) | 30 min | 2 jours |
| 5. Mise en prod | Copie binaire + redémarrage service | Manuel (SSH) | 20 min | 1 jour |
```

Calcul de l'efficacité de flux (*Flow Efficiency*) :

$$\text{Efficacité de flux} = \frac{\text{Somme des temps d'exécution}}{\text{Temps total (exécution + attente)}}$$

Dans cet exemple :
- Temps d'exécution cumulé : $3 + 15 + 4 + 30 + 20 = 72\text{ min}$ ($1{,}2\text{ h}$).
- Temps d'attente cumulé : $6 + 48 + 24 = 78\text{ h}$.
- Temps total de traversée (*lead time*) : $79{,}2\text{ h}$, soit une efficacité de flux d'environ **1,5 %**.

**Enseignement d'ingénierie** : optimiser un build de 4 min à 2 min ne réduit quasiment pas le délai global. Le véritable gain vient de l'élimination des files d'attente (tickets manuels de provisionnement et fenêtres de déploiement manuelles).

---

## 4. Pièges courants, sécurité et compromis

### Pièges courants

1. **Réduire le DevOps à une liste d'outils** : installer Kubernetes, Jenkins ou Terraform dans une organisation où les déploiements nécessitent encore trois comités de validation manuels ne résout pas le délai de livraison. L'outil automatise un processus ; s'il automatise un processus défaillant, il en amplifie la complexité.
2. **Créer un nouveau silo nommé « équipe DevOps »** : renommer l'équipe SysAdmin en « équipe DevOps » tout en maintenant la séparation stricte entre ceux qui codent et ceux qui déploient recrée exactement le problème initial sous une autre étiquette.
3. **Confondre vitesse de déploiement et précipitation** : déployer fréquemment sans tests automatisés, sans environnement représentatif ni capacité de retour arrière accélère uniquement l'introduction d'incidents en production.

### Sécurité et compromis

- **Sécurité dès la conception (DevSecOps)** : l'accélération des mises en production impose d'automatiser les contrôles de sécurité dans le pipeline (analyse statique de code, scan de dépendances, détection de secrets, principe du moindre privilège) plutôt que de les reporter à un audit manuel de fin de projet.
- **Compromis vitesse vs contrôle du risque** : en environnement fortement réglementé (finance, santé, industrie critique), la séparation des tâches (*segregation of duties*) reste exigée. Le DevOps y répond par la revue de code obligatoire (*pull request*), les pipelines reproductibles et les journaux d'audit immuables plutôt que par des transferts manuels opaques.

---

## 5. Vérification

### Questions de compréhension

1. Pourquoi la réduction de la taille des lots (*small batches*) diminue-t-elle généralement le risque d'un déploiement en production ?
2. Dans un flux de livraison logiciel, quelle différence existe-t-il entre le temps d'exécution et le temps d'attente, et lequel domine habituellement dans les organisations cloisonnées ?
3. Pourquoi le simple recrutement d'une « équipe DevOps » séparée des développeurs et des exploitants peut-il être contre-productif ?

### Mini-exercice concret

Une équipe de 6 développeurs livre une API Python en production une fois par mois. Le déploiement dure 2 heures un dimanche soir, s'effectue manuellement via `git pull` et `systemctl restart` sur un serveur unique, et provoque un incident critique environ une fois sur trois.

1. Identifie **trois causes structurelles** de cette instabilité.
2. Propose **trois premières actions techniques ordonnées** (sans introduire Kubernetes) pour réduire le risque dès le mois suivant.

---

## 6. À retenir

- Le DevOps résout le conflit structurel entre la fréquence de changement (Dev) et la stabilité opérationnelle (Ops).
- Il combine pratiques d'ingénierie, organisation collaborative, automatisation et boucles de rétroaction mesurées ; il ne se réduit pas à un outil.
- Des livraisons petites, fréquentes, automatisées et réversibles réduisent le risque opérationnel par rapport aux livraisons rares et massives.
- Dans un flux de livraison, les temps d'attente entre équipes dominent généralement les temps d'exécution techniques.
- La sécurité et la traçabilité doivent être intégrées dans le flux automatisé dès le départ.

---

## Références

- Gene Kim, Jez Humble, Patrick Debois, John Willis, *The DevOps Handbook* (2e éd., IT Revolution, 2021).
- Nicole Forsgren, Jez Humble, Gene Kim, *Accelerate: The Science of Lean Software and DevOps* (IT Revolution, 2018).
- Jez Humble, David Farley, *Continuous Delivery: Reliable Software Releases through Build, Test, and Deployment Automation* (Addison-Wesley, 2010).
- John Allspaw, Paul Hammond, *10+ Deploys Per Day: Dev and Ops Cooperation at Flickr*, conférence O'Reilly Velocity (2009).
- DORA (DevOps Research and Assessment) : https://dora.dev/
