# 1.6. Différences et complémentarités entre Dev, SysAdmin, DevOps, SRE et Platform Engineer

- **Partie** : Partie 1 — Fondamentaux de l'informatique et du DevOps
- **Chapitre** : Chapitre 1 — Introduction au DevOps, au SRE et au Platform Engineering
- **Point du sommaire** : `1.6. Différences et complémentarités entre Dev, SysAdmin, DevOps, SRE et Platform Engineer`

---

## 1. Intuition

Sur le marché du travail comme dans les équipes d'ingénierie, les titres *Développeur*, *Administrateur Système (SysAdmin)*, *Ingénieur DevOps*, *Site Reliability Engineer (SRE)* et *Platform Engineer* se chevauchent souvent et créent de la confusion. Deux entreprises peuvent publier une offre intitulée « Ingénieur DevOps » pour deux réalités très différentes : l'une cherche un administrateur Linux qui gère des déploiements, l'autre un ingénieur qui construit une plateforme interne en libre-service sur Kubernetes et Terraform.

Comprendre le périmètre précis, les objectifs mesurés et les interfaces de chacun de ces rôles permet de :
- situer clairement les responsabilités dans une organisation logicielle moderne ;
- éviter les redondances ou les zones sans propriétaire (*orphan services*) ;
- choisir son parcours de spécialisation technique en connaissance de cause.

---

## 2. Explication structurée

### 2.1. Comparaison détaillée des cinq rôles

| Rôle | Mission principale | Indicateurs / Objectifs typiques | Activités techniques cœur |
| :--- | :--- | :--- | :--- |
| **Développeur logiciel (Dev)** | Concevoir, implémenter et maintenir la logique métier et les API applicatives. | Valeur produit livrée, maintenabilité, couverture de tests, latence applicative, taux de bugs. | Langages applicatifs, conception logicielle, bases de données, tests unitaires/intégration, instrumentation (logs/métriques). |
| **Administrateur Système (SysAdmin)** | Installer, configurer, maintenir et sécuriser les serveurs, OS, réseaux et services d'infrastructure. | Disponibilité des serveurs, conformité sécurité, sauvegardes, gestion des correctifs OS. | Linux/Windows Server, réseau (DNS, pare-feu, VPN), stockage, virtualisation, supervision système, gestion des accès. |
| **Ingénieur DevOps** | Automatiser et fiabiliser la chaîne complète du code source à la production (CI/CD, IaC, conteneurs, déploiement, observabilité). | Métriques DORA (fréquence de déploiement, *lead time*, CFR, temps de reprise), reproductibilité des environnements. | Pipelines CI/CD, Terraform/OpenTofu, Ansible, Docker, Kubernetes, scripting Bash/Python, sécurité pipeline, observabilité. |
| **Site Reliability Engineer (SRE)** | Appliquer l'ingénierie logicielle aux problèmes d'exploitation pour garantir un niveau de fiabilité mesurable et maîtrisé. | **SLI / SLO / Error Budget**, réduction du *toil* (tâches manuelles répétitives), MTTR, capacité et résilience. | Gestion d'incidents, postmortems, observabilité avancée, *chaos testing*, *capacity planning*, automatisation pour éliminer le *toil*. |
| **Platform Engineer** | Concevoir et opérer une **plateforme interne de développement (IDP)** en libre-service utilisée comme produit par les équipes applicatives. | Adoption par les développeurs, *time-to-first-deploy* d'un nouveau service, réduction de la charge cognitive (*cognitive load*). | Modèles de services (*golden paths*), portails développeurs (ex. Backstage), modules IaC standardisés, opérateurs Kubernetes, gouvernance *by design*. |

### 2.2. Relations concrètes : comment ces rôles s'articulent

La phrase issue du livre *Site Reliability Engineering* de Google résume l'articulation entre DevOps et SRE : **« class SRE implements DevOps »**. Le DevOps définit des principes généraux (CALMS, Trois Voies, réduction des silos) ; le **SRE** propose une implémentation prescriptive centrée sur l'ingénierie de la fiabilité :

- **SLI (*Service Level Indicator*)** : mesure quantitative du comportement du service perçu par l'utilisateur (ex. pourcentage de requêtes HTTP répondant en moins de 300 ms avec un code non-5xx).
- **SLO (*Service Level Objective*)** : cible interne de fiabilité fixée sur un SLI (ex. 99,9 % sur 30 jours glissants).
- **Error Budget (budget d'erreur)** : marge d'indisponibilité tolérée (`100 % - SLO`). Tant que le budget n'est pas épuisé, l'équipe livre rapidement de nouvelles fonctionnalités ; s'il est consommé, les efforts basculent temporairement sur la fiabilité (tests, correctifs, résilience).

Ordres de grandeur d'un budget d'erreur calculé sur une fenêtre de 30 jours (43 200 minutes) :

| Cible SLO | Budget d'erreur (30 jours) | Implication d'architecture et d'exploitation |
| :--- | :--- | :--- |
| **99,0 %** | ~7 h 12 min | Service interne non critique ; maintenances simples acceptables. |
| **99,9 %** | ~43 min 12 s | Service web standard ; redondance de base et déploiements sans coupure. |
| **99,95 %** | ~21 min 36 s | Service critique ; bascule automatisée, observabilité fine et astreinte rapide. |
| **99,99 %** | ~4 min 19 s | Haute disponibilité multi-zones ; automatisation complète de la remédiation, coût élevé. |

- **Élimination du *toil*** : le *toil* désigne le travail opérationnel manuel, répétitif, automatisable et qui croît linéairement avec la taille du système. Chez Google SRE, un plafond indicatif historique est de consacrer au maximum 50 % du temps au travail opérationnel et au moins 50 % au travail d'ingénierie logicielle/automatisation.

Le **Platform Engineering** complète ce dispositif lorsque l'organisation grandit (plusieurs dizaines de développeurs et services) :

```text
           Équipes Produit (Dev / Stream-aligned teams)
             │  Utilisent les "Golden Paths" en libre-service
             ▼  (création de service, CI/CD, BDD, observabilité)
  ┌──────────────────────────────────────────────────────────┐
  │    Internal Developer Platform (IDP) — Platform Team     │
  │  Modules IaC, templates CI/CD, clusters, secrets, IAM    │
  └──────────────────────────┬───────────────────────────────┘
                             │  Garantie de fiabilité, SLO,
                             ▼  observabilité et gestion d'incidents
              Infrastructure Cloud / On-Premise + SRE
```

Selon la typologie de *Team Topologies* (Matthew Skelton et Manuel Pais), les équipes produit sont des *stream-aligned teams* (alignées sur un flux métier), soutenues par une *platform team* qui réduit leur charge cognitive en fournissant des services internes autonomes plutôt que des tickets manuels.

### 2.3. Évolution selon la taille de l'entreprise

- **Petite équipe / Startup (< 15 ingénieurs)** : pas de division stricte ; les développeurs et un ou deux profils polyvalents DevOps/SysAdmin gèrent code, cloud managé, CI/CD et astreinte.
- **Scale-up / PME tech (15 à 100 ingénieurs)** : apparition d'ingénieurs DevOps ou SRE dédiés à l'IaC, aux pipelines, à la sécurité cloud et à la fiabilité des services critiques.
- **Grande organisation (> 100 ingénieurs)** : spécialisation marquée entre équipes produit, **Platform Engineering** (fourniture de l'IDP et des standards) et **SRE** (fiabilité des systèmes critiques, réponse aux incidents majeurs, architecture de résilience).

---

## 3. Pratique / Laboratoire

### Exercice de répartition des responsabilités (matrice RACI technique)

Face à un nouveau microservice `payments-api` déployé en production, une erreur fréquente consiste à laisser flou « qui fait quoi ». Voici une matrice de responsabilité claire entre **Dev (équipe produit)**, **Platform/DevOps** et **SRE** (dans une organisation de taille moyenne) :

| Activité technique | Équipe Produit (Dev) | Platform / DevOps | SRE |
| :--- | :--- | :--- | :--- |
| Écriture du code métier et des tests unitaires | **Propriétaire** | Consulté | Informé |
| Maintenance du template de pipeline CI/CD et des modules Terraform | Utilisateur | **Propriétaire** | Consulté |
| Définition des SLI / SLO et du budget d'erreur | Co-propriétaire | Informé | **Co-propriétaire** |
| Instrumentation des logs structurés et métriques métier | **Propriétaire** | Fournit le SDK/collecteur | Valide l'exploitabilité |
| Provisionnement du cluster Kubernetes et de la gestion de secrets | Utilisateur (libre-service) | **Propriétaire** | Co-responsable sécurité/résilience |
| Réponse aux incidents de production et postmortem | Participe (astreinte service) | Support plateforme | **Coordination / fiabilité** |

**Point méthodologique** : dans cette organisation, l'équipe Platform/DevOps **ne déploie pas à la place des développeurs** ; elle construit et maintient les outils sécurisés permettant aux développeurs de déployer eux-mêmes en toute autonomie.

---

## 4. Pièges courants, sécurité et compromis

### Pièges courants

1. **L'équipe DevOps transformée en guichet à tickets** : si les développeurs doivent ouvrir un ticket Jira et attendre trois jours pour créer une base de données de test ou modifier une variable d'environnement, l'équipe DevOps redevient un goulot d'étranglement SysAdmin classique.
2. **Construire une plateforme interne sans consulter les utilisateurs (les développeurs)** : une IDP sur-dimensionnée ou rigide sera contournée par les équipes produit (*shadow IT*). Une équipe plateforme doit traiter sa plateforme comme un produit interne avec des retours utilisateurs mesurés.
3. **Imposer le modèle SRE de Google à une petite équipe** : recruter un SRE unique pour gérer l'astreinte de 10 services dont les développeurs ne se sentent pas responsables crée de l'épuisement professionnel et ne réduit pas le *toil*.

### Sécurité et compromis

- **Autonomie en libre-service vs gouvernance sécurité** : le Platform Engineering résout ce compromis par les **garde-fous intégrés (*paved roads* / *policy as code*)**. Un développeur peut provisionner un bucket de stockage via un module interne sans ticket, mais le module impose automatiquement le chiffrement au repos, le blocage d'accès public et l'étiquetage des coûts.
- **Spécialisation vs polyvalence** : multiplier les rôles trop tôt augmente le coût de coordination (loi de Conway, multiplication des interfaces entre équipes). Il est préférable de conserver des rôles polyvalents tant que la charge cognitive reste maîtrisable par l'équipe produit.

---

## 5. Vérification

### Questions de compréhension

1. Quelle distinction précise existe-t-il entre un **SLI**, un **SLO** et un **Error Budget** en SRE ?
2. Qu'est-ce que le *toil* en ingénierie SRE, et en quoi diffère-t-il du travail d'ingénierie de fiabilité ?
3. Quelle différence opérationnelle distingue une équipe **Platform Engineering** d'une équipe d'exploitation traditionnelle pilotée par tickets ?

### Mini-exercice concret

Une entreprise de 40 développeurs répartis en 5 équipes produit rencontre les symptômes suivants :
- chaque équipe crée ses propres scripts de déploiement et ses propres configurations AWS avec des niveaux de sécurité incohérents ;
- les deux ingénieurs « DevOps » passent 80 % de leur temps à répondre à des demandes manuelles urgentes sur Slack et n'ont plus le temps d'automatiser ;
- les pannes en production provoquent des tensions sur le choix entre livrer de nouvelles fonctionnalités et stabiliser l'existant.

Indique quelles pratiques emprunter respectivement au **Platform Engineering** et au **SRE** pour résoudre ces trois problèmes.

---

## 6. À retenir

- **Dev**, **SysAdmin**, **DevOps**, **SRE** et **Platform Engineer** ne s'opposent pas : ils couvrent des responsabilités complémentaires sur le cycle de vie logiciel et l'infrastructure.
- Le **SRE** concrétise les principes DevOps autour d'objectifs mesurables de fiabilité (SLI, SLO, *Error Budget*) et de la réduction systématique du *toil*.
- Le **Platform Engineering** vise à réduire la charge cognitive des équipes produit en fournissant des chemins standardisés et sécurisés en libre-service (*Internal Developer Platform*).
- Une organisation efficace adapte la spécialisation de ces rôles à sa taille réelle afin d'éviter autant les silos que la sur-ingénierie.

---

## Références

- Betsy Beyer, Chris Jones, Jennifer Petoff, Niall Richard Murphy, *Site Reliability Engineering: How Google Runs Production Systems* (O'Reilly, 2016) : https://sre.google/sre-book/table-of-contents/
- Betsy Beyer et al., *The Site Reliability Workbook* (O'Reilly, 2018) : https://sre.google/workbook/table-of-contents/
- Matthew Skelton, Manuel Pais, *Team Topologies: Organizing Business and Technology Teams for Fast Flow* (IT Revolution, 2019).
- CNCF Platforms White Paper (Platform Engineering) : https://tag-app-delivery.cncf.io/whitepapers/platforms/
- Google Cloud / SRE — *How SRE relates to DevOps* : https://sre.google/workbook/how-sre-relates/
