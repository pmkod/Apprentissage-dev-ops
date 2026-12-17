# 1.3. Cycle de vie du développement logiciel (SDLC), Agile, Scrum et Kanban

- **Partie** : Partie 1 — Fondamentaux de l'informatique et du DevOps
- **Chapitre** : Chapitre 1 — Introduction au DevOps, au SRE et au Platform Engineering
- **Point du sommaire** : `1.3. Cycle de vie du développement logiciel (SDLC), Agile, Scrum et Kanban`

---

## 1. Intuition

Un ingénieur DevOps ne travaille pas isolément sur des serveurs : il automatise et fiabilise le **cycle de vie complet d'un logiciel**, de la spécification d'un besoin jusqu'à son exploitation et son retrait en production.

Comprendre la manière dont une équipe planifie, découpe et fait avancer son travail (cycle en cascade, Agile, Scrum ou Kanban) est indispensable pour concevoir des pipelines CI/CD, des stratégies de branches Git et des environnements adaptés. Par exemple, une équipe qui fonctionne en sprints Scrum de deux semaines n'a pas exactement les mêmes besoins de planification de release qu'une équipe plateforme ou SRE qui traite un flux continu de tickets et d'incidents en Kanban.

---

## 2. Explication structurée

### 2.1. Le cycle de vie du développement logiciel (SDLC)

Le **SDLC** (*Software Development Life Cycle*) décrit l'enchaînement des phases nécessaires pour concevoir, construire, livrer et maintenir un système logiciel :

```text
1. Planification & Analyse des exigences
        │
        ▼
2. Conception (architecture, API, modèle de données, menaces sécurité)
        │
        ▼
3. Implémentation (code applicatif + code d'infrastructure + tests)
        │
        ▼
4. Vérification & Tests (unitaires, intégration, sécurité, performance)
        │
        ▼
5. Déploiement & Mise en production (release, migrations, bascule trafic)
        │
        ▼
6. Exploitation & Observabilité (monitoring, gestion d'incidents, patching, FinOps)
        │
        └──────────► Retours utilisateurs & métriques vers l'étape 1
```

Dans un modèle **en cascade (*Waterfall*)**, chaque phase doit être entièrement terminée et validée avant de démarrer la suivante. Ce modèle fonctionne mal lorsque les exigences évoluent ou que les problèmes d'intégration n'apparaissent qu'au moment tardif des tests et du déploiement.

### 2.2. Les principes Agile

Le **Manifeste Agile** (2001) répond aux limites du cycle en cascade par un développement itératif et incrémental :
- livrer régulièrement du logiciel fonctionnel par incréments courts ;
- recueillir rapidement le retour des utilisateurs et adapter la conception ;
- privilégier la collaboration continue entre métiers et développeurs.

**Point clé pour le DevOps** : Agile optimise principalement la boucle *Planification → Code → Vérification* côté développement. Sans pratiques DevOps (automatisation du build, des tests et du déploiement), une équipe « Agile » finit souvent en mode *Water-Scrum-Fall* : développement rapide en sprints, suivi d'une phase longue et manuelle de validation et de mise en production.

### 2.3. Scrum : cadence fixe par itérations (*Sprints*)

**Scrum** est un cadre (*framework*) Agile structuré autour d'itérations à durée fixe appelées **Sprints** (généralement 1 à 4 semaines, le plus souvent 2 semaines), définies dans *The Scrum Guide* :

- **Rôles (redevabilités)** :
  - *Product Owner* : priorise le *Product Backlog* selon la valeur métier et technique ;
  - *Developers* : conçoivent, implémentent, testent et livrent l'incrément ;
  - *Scrum Master* : veille à l'application du cadre et aide à lever les obstacles organisationnels.
- **Artefacts** : *Product Backlog* (besoins priorisés), *Sprint Backlog* (travail sélectionné pour le sprint), *Increment* (logiciel potentiellement livrable respectant la *Definition of Done*).
- **Événements** : *Sprint Planning*, *Daily Scrum* (synchronisation courte de 15 min max), *Sprint Review* (inspection de l'incrément), *Sprint Retrospective* (amélioration des pratiques d'équipe).

La **Definition of Done (DoD)** est un levier majeur pour le DevOps : elle peut exiger que chaque changement soit couvert par des tests automatisés, analysé sans vulnérabilité critique, packagé en artefact immuable et déployé en environnement de staging (voire en production).

### 2.4. Kanban : flux continu et limitation du travail en cours

**Kanban** est une méthode de gestion de flux continu sans itérations obligatoires à durée fixe. Elle repose sur quatre pratiques opérationnelles :

1. **Visualiser le flux** : un tableau découpé en colonnes représentant les états réels du travail (`Backlog` → `En cours` → `En revue` → `Staging` → `Production`).
2. **Limiter le travail en cours (WIP — *Work In Progress*)** : chaque colonne possède un plafond explicite (par exemple 3 tâches maximum en revue). Lorsque la limite est atteinte, l'équipe résout le blocage avant de démarrer une nouvelle tâche.
3. **Mesurer et gérer le flux** : suivi du *Cycle Time* (temps entre le démarrage d'une tâche et sa mise en production) et du *Throughput* (nombre de tâches livrées par semaine).
4. **Améliorer continuellement** à partir des goulots d'étranglement observés.

### 2.5. Comparaison Scrum vs Kanban dans un contexte DevOps/SRE

| Critère | Scrum | Kanban |
| :--- | :--- | :--- |
| **Cadence de travail** | Itérations fixes (*Sprints* de 1 à 4 semaines). | Flux continu, tiré selon la capacité disponible. |
| **Gestion des changements en cours** | Éviter de modifier le périmètre d'un sprint en cours sauf urgence critique. | Priorités réordonnables à tout moment dans le backlog avant démarrage. |
| **Mécanisme de limitation** | Engagement sur un volume de sprint. | Limites WIP explicites par colonne d'état. |
| **Métriques typiques** | Atteinte des objectifs de sprint, vélocité (usage interne uniquement). | *Cycle Time*, *Lead Time*, débit (*Throughput*), âge des éléments en cours. |
| **Usage fréquent en DevOps** | Équipes produit / plateforme livrant des fonctionnalités planifiées (ex. nouveau module Terraform, migration planifiée). | Équipes SRE, support plateforme, exploitation et traitement de flux mixtes (incidents, demandes internes, maintenance). |

Beaucoup d'équipes combinent les deux approches (**Scrumban**) : des limites WIP strictes et un flux continu pour la mise en production, complétés par des rétrospectives régulières et une revue périodique de la feuille de route.

---

## 3. Pratique / Laboratoire

### Exercice : concevoir une *Definition of Done* (DoD) compatible DevOps et un tableau de flux

Voici un modèle concret de tableau Kanban avec limites WIP pour une équipe gérant une API et son infrastructure :

```text
+-------------+-------------+--------------+-------------+------------+
|   À faire   |  En cours   |  En revue PR |   Staging   | Production |
| (priorisé)  |  (WIP: 3)   |   (WIP: 2)   |  (WIP: 2)   |  (Terminé) |
+-------------+-------------+--------------+-------------+------------+
| - Ticket #8 | - Ticket #5 | - PR #102    | - Release   | - PR #99   |
| - Ticket #9 | - Ticket #6 | - PR #103    |   v1.4.2    | - PR #100  |
|             |             | [PLEIN !]    |             |            |
+-------------+-------------+--------------+-------------+------------+
```

**Règle d'exploitation observée sur ce tableau** : la colonne `En revue PR` a atteint sa limite WIP de `2`. Plutôt que de commencer le `Ticket #8`, un ingénieur disponible relit `PR #102` ou `PR #103` afin d'éviter l'accumulation de code non intégré (qui augmente le risque de conflits Git et de lots trop volumineux).

Exemple de **Definition of Done (DoD)** technique versionnable dans un dépôt (`CONTRIBUTING.md` ou template de Pull Request `.github/pull_request_template.md`) :

```markdown
## Checklist Definition of Done (DoD)
- [ ] Code applicatif et/ou IaC relu et approuvé par au moins un pair.
- [ ] Pipeline CI vert : lint, tests unitaires et tests d'intégration passants.
- [ ] Aucun secret en clair détecté et aucune vulnérabilité critique nouvelle.
- [ ] Logs structurés, métriques ou alertes mis à jour si le comportement change.
- [ ] Documentation / runbook mis à jour si la procédure d'exploitation évolue.
- [ ] Déploiement validé en staging et stratégie de rollback vérifiée.
```

---

## 4. Pièges courants, sécurité et compromis

### Pièges courants

1. **Anti-pattern *Water-Scrum-Fall*** : travailler en sprints de 2 semaines côté développement, mais accumuler 6 sprints avant de lancer un cycle manuel de recette et de mise en production. Les bénéfices de l'itération courte sont perdus.
2. **Utiliser la vélocité Scrum comme indicateur de performance individuelle** : comparer des points d'histoire (*story points*) entre équipes ou évaluer des ingénieurs sur ce critère entraîne une inflation artificielle des estimations et une négligence de la qualité, des tests et de la sécurité.
3. **Absence de limites WIP en Kanban** : un tableau sans plafond de travail en cours devient une simple liste de tâches où chaque ingénieur mène 5 sujets en parallèle, allongeant le *cycle time* par changements de contexte incessants.

### Sécurité et compromis

- **Intégration de la sécurité dans le SDLC (SSDLC — *Secure SDLC*)** : la modélisation des menaces (*threat modeling*) intervient dès la phase de conception, le linting de sécurité (SAST) et l'analyse de dépendances (SCA) en phase de build, et les tests dynamiques (DAST) en préproduction.
- **Compromis prévisibilité vs réactivité** : Scrum offre une meilleure visibilité à court terme pour les parties prenantes métier, mais supporte mal un taux élevé d'interruptions non planifiées (incidents de production, tickets d'infrastructure urgents). Dans une équipe soumise à de nombreux aléas d'exploitation, Kanban (ou la réservation explicite d'une capacité tampon pour l'exploitation) évite l'échec répété des sprints.

---

## 5. Vérification

### Questions de compréhension

1. Pourquoi une équipe qui pratique Scrum sans automatisation CI/CD risque-t-elle de tomber dans le schéma *Water-Scrum-Fall* ?
2. Quel effet concret produit une limite WIP sur la colonne « En revue de code » d'un tableau Kanban ?
3. Dans le SDLC, pourquoi est-il moins coûteux de détecter un défaut d'architecture ou une faille de sécurité en phase de conception ou d'implémentation plutôt qu'en production ?

### Mini-exercice concret

Une équipe Plateforme/DevOps de 4 ingénieurs gère à la fois :
- des projets planifiés sur le trimestre (migration vers Terraform, mise en place de Prometheus) ;
- des demandes quotidiennes des équipes développeurs (ouverture de flux réseau, débogage de pipelines CI, incidents de cluster).

Ils utilisent actuellement Scrum avec des sprints de 2 semaines, mais 50 % des tâches planifiées ne sont jamais terminées à cause des urgences.

Propose une organisation concrète (choix Scrum, Kanban ou hybride, gestion des limites WIP et traitement des interruptions) en justifiant les compromis retenus.

---

## 6. À retenir

- Le **SDLC** couvre l'ensemble du cycle de vie d'un système : planification, conception, code, tests, déploiement, exploitation et boucle de retour.
- **Agile** raccourcit les cycles de conception et de développement ; le **DevOps** prolonge cette fluidité jusqu'à la production et l'exploitation.
- **Scrum** structure le travail en itérations fixes (*sprints*) avec une *Definition of Done* explicite ; **Kanban** optimise un flux continu grâce aux limites WIP et au suivi du *Cycle Time*.
- Le choix entre Scrum, Kanban ou une approche hybride dépend du niveau d'imprévisibilité et d'interruptions opérationnelles de l'équipe.

---

## Références

- *Manifesto for Agile Software Development* (2001) : https://agilemanifesto.org/
- Ken Schwaber, Jeff Sutherland, *The Scrum Guide* (édition officielle) : https://scrumguides.org/
- David J. Anderson, *Kanban: Successful Evolutionary Change for Your Technology Business* (Blue Hole Press, 2010).
- NIST Special Publication 800-218, *Secure Software Development Framework (SSDF)* : https://csrc.nist.gov/projects/ssdf
- Gene Kim, Jez Humble, Patrick Debois, John Willis, *The DevOps Handbook* (2e éd., IT Revolution, 2021).
