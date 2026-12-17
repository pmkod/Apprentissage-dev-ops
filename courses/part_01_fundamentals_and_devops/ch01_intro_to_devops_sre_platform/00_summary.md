# Synthèse — Chapitre 1 : Introduction au DevOps, au SRE et au Platform Engineering

- **Partie** : Partie 1 — Fondamentaux de l'informatique et du DevOps
- **Chapitre** : Chapitre 1 — Introduction au DevOps, au SRE et au Platform Engineering
- **Plan de référence** : [`sources/table_of_contents.md`](../../../sources/table_of_contents.md)

---

## Vue d'ensemble du chapitre

Ce premier chapitre pose le cadre d'ingénierie de l'ensemble de la formation : pourquoi le DevOps existe, quels principes organisationnels et techniques le rendent efficace, comment il s'intègre dans le cycle de vie logiciel et le CI/CD, comment mesurer objectivement la performance de livraison, et comment se répartissent les rôles modernes (Dev, SysAdmin, DevOps, SRE, Platform Engineer).

---

## Index des fiches du chapitre

| Point | Sujet | Fiche de cours | Pratique / Ressource associée |
| :--- | :--- | :--- | :--- |
| **1.1** | Qu'est-ce que le DevOps ? Problème résolu et origines | [01_what_is_devops/course.md](./01_what_is_devops/course.md) | Cartographie de flux et calcul d'efficacité de flux (*Flow Efficiency*) |
| **1.2** | Culture DevOps, principes CALMS et les trois voies (*The Three Ways*) | [02_devops_culture_calms_three_ways/course.md](./02_devops_culture_calms_three_ways/course.md) | Rédaction d'un mini-postmortem sans blâme orienté causes systèmes |
| **1.3** | Cycle de vie du développement logiciel (SDLC), Agile, Scrum et Kanban | [03_sdlc_agile_scrum_kanban/course.md](./03_sdlc_agile_scrum_kanban/course.md) | Conception d'un tableau Kanban avec limites WIP et *Definition of Done* DevOps |
| **1.4** | Intégration continue (CI), livraison continue (CD) et déploiement continu | [04_ci_cd_and_continuous_deployment/course.md](./04_ci_cd_and_continuous_deployment/course.md) | Workflow GitHub Actions CI + promotion Staging/Production |
| **1.5** | Métriques DORA et mesure de la performance logicielle | [05_dora_metrics/course.md](./05_dora_metrics/course.md) | Script exécutable [`exercises/dora_metrics.py`](./05_dora_metrics/exercises/dora_metrics.py) |
| **1.6** | Différences et complémentarités entre Dev, SysAdmin, DevOps, SRE et Platform Engineer | [06_dev_sysadmin_devops_sre_platform/course.md](./06_dev_sysadmin_devops_sre_platform/course.md) | Matrice de responsabilités (Dev / Platform / SRE) pour un service |
| **1.7** | Missions, responsabilités et écosystème technique d'un ingénieur DevOps | [07_devops_engineer_role_and_ecosystem/course.md](./07_devops_engineer_role_and_ecosystem/course.md) | Pile minimale cohérente de production et auto-évaluation par couche |

---

## Notions fondamentales à maîtriser

- **Problème résolu par le DevOps** : supprimer le conflit structurel entre vitesse de changement (Dev) et stabilité opérationnelle (Ops) par des livraisons petites, fréquentes, automatisées, observables et réversibles.
- **CALMS & Trois Voies** : l'outillage seul ne suffit pas ; il faut combiner **Culture, Automation, Lean, Measurement, Sharing** et organiser **Flux** (Dev → Prod), **Rétroaction** (Prod/CI → Dev) et **Apprentissage continu** (postmortems sans blâme, amélioration des causes systèmes).
- **SDLC, Agile, Scrum & Kanban** : Agile accélère le développement, mais sans automatisation CI/CD le flux bloque avant la production (*Water-Scrum-Fall*). Scrum cadence par sprints ; Kanban pilote un flux continu par limites WIP.
- **CI vs Continuous Delivery vs Continuous Deployment** : construire l'artefact une seule fois (*Build once, deploy everywhere*), externaliser la configuration, et distinguer déclenchement manuel contrôlé (*Delivery*) et déploiement automatique de bout en bout (*Deployment*).
- **Métriques DORA** : lire conjointement débit (*Deployment Frequency*, *Lead Time for Changes*) et stabilité (*Change Failure Rate*, *Failed Deployment Recovery Time*) pour diagnostiquer les goulots d'étranglement sans tomber dans la loi de Goodhart.
- **Rôles modernes** : le **SRE** implémente le DevOps par des objectifs mesurables de fiabilité (SLI, SLO, *Error Budget*) et la réduction du *toil* ; le **Platform Engineering** réduit la charge cognitive des équipes produit via une plateforme interne en libre-service (*IDP*).
- **Ordre d'apprentissage** : maîtriser d'abord les fondamentaux systèmes (Linux, réseau, scripting, Git) avant d'empiler les abstractions (conteneurs, cloud, IaC, Kubernetes).

---

## Checklist de validation avant le Chapitre 2

Avant de passer au **Chapitre 2 : Fondamentaux des systèmes informatiques**, vérifie que tu es capable de :

- [ ] Expliquer sans jargon inutile pourquoi des déploiements petits et fréquents réduisent le risque en production par rapport à des livraisons massives.
- [ ] Citer les 5 piliers **CALMS** et les **Trois Voies** en les reliant à des pratiques techniques concrètes (CI, limites WIP, télémétrie, postmortem sans blâme).
- [ ] Différencier **Scrum** et **Kanban** et expliquer le rôle d'une limite **WIP** et d'une *Definition of Done*.
- [ ] Distinguer précisément **CI**, **Continuous Delivery** et **Continuous Deployment**, et expliquer le principe *Build once, deploy everywhere*.
- [ ] Exécuter et modifier [`05_dora_metrics/exercises/dora_metrics.py`](./05_dora_metrics/exercises/dora_metrics.py) et interpréter les 4 métriques DORA sans les isoler les unes des autres.
- [ ] Définir **SLI**, **SLO**, **Error Budget**, **toil** et **Internal Developer Platform (IDP)**, et situer les rôles Dev, SysAdmin, DevOps, SRE et Platform Engineer.
- [ ] Identifier les 7 catégories de l'écosystème technique DevOps et justifier pourquoi éviter la sur-ingénierie (*Resume-Driven Development*).
