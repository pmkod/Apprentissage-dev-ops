# 1.5. Métriques DORA et mesure de la performance logicielle

- **Partie** : Partie 1 — Fondamentaux de l'informatique et du DevOps
- **Chapitre** : Chapitre 1 — Introduction au DevOps, au SRE et au Platform Engineering
- **Point du sommaire** : `1.5. Métriques DORA et mesure de la performance logicielle`

---

## 1. Intuition

Améliorer une chaîne de livraison logicielle sans la mesurer revient à optimiser à l'aveugle. Les indicateurs naïfs utilisés historiquement — nombre de lignes de code écrites, nombre de commits par développeur, ou taux d'utilisation horaire des ingénieurs — ne mesurent pas la capacité réelle d'une organisation à livrer de la valeur de manière fiable en production, et incitent même à des comportements contre-productifs.

Les travaux de recherche du programme **DORA** (*DevOps Research and Assessment*, initié par Nicole Forsgren, Jez Humble et Gene Kim, puis intégré à Google Cloud) ont identifié, sur des milliers d'équipes à travers plusieurs années d'enquêtes empiriques (*State of DevOps Reports* et livre *Accelerate*), **quatre métriques clés** qui capturent conjointement la **vitesse de livraison** et la **stabilité opérationnelle** d'un système logiciel.

Un résultat majeur de ces recherches contredit une intuition répandue : **la vitesse et la stabilité ne s'opposent pas**. Les équipes qui obtiennent les meilleurs résultats en fréquence et en délai de livraison sont aussi, en moyenne, celles qui présentent le moins d'échecs de déploiement et les reprises après incident les plus rapides.

---

## 2. Explication structurée

### 2.1. Les quatre métriques DORA

Les quatre métriques forment deux paires complémentaires : deux métriques de **débit (*throughput*)** et deux métriques de **stabilité (*stability*)**.

| Catégorie | Métrique DORA | Définition opérationnelle | Ce qu'elle révèle en ingénierie |
| :--- | :--- | :--- | :--- |
| **Débit** | **Deployment Frequency** (Fréquence de déploiement) | Fréquence à laquelle une équipe déploie avec succès du code en production (pour l'application ou le service principal). | Taille des lots (*batch size*) et niveau d'automatisation de la mise en production. |
| **Débit** | **Lead Time for Changes** (Délai de mise en production) | Temps écoulé entre un commit validé (fusionné) et son exécution effective en production. | Fluidité des revues de code, rapidité de la CI, absence de files d'attente manuelles et de fenêtres de release rigides. |
| **Stabilité** | **Change Failure Rate — CFR** (Taux d'échec des changements) | Pourcentage de déploiements en production provoquant une dégradation du service nécessitant une remédiation (rollback, hotfix, correctif d'urgence). | Qualité des tests automatisés, représentativité du staging, découplage des changements et gestion des migrations. |
| **Stabilité** | **Failed Deployment Recovery Time** (anciennement *Time to Restore Service* / MTTR) | Temps nécessaire pour rétablir le service en production lorsqu'un déploiement défaillant provoque un incident ou une dégradation. | Qualité de l'observabilité (détection rapide), automatisation du rollback, *feature flags* et maturité des runbooks. |

> **Évolution de la nomenclature DORA** : dans les rapports DORA récents, l'indicateur historique *Time to Restore Service* (souvent abrégé *MTTR*) a été précisé sous le nom **Failed Deployment Recovery Time** afin de le lier explicitement aux déploiements, et DORA suit également des dimensions complémentaires comme la **fiabilité opérationnelle** (alignement sur les SLO) et le **Rework Rate** (part des déploiements destinés à corriger un défaut antérieur).

### 2.2. Ordres de grandeur qualitatifs et lecture des profils

DORA regroupe les organisations en profils de performance (*Low*, *Medium*, *High*, *Elite* selon les éditions des rapports). Les seuils exacts entre clusters évoluent d'une année sur l'autre en fonction des données d'enquête ; il convient de consulter le site officiel **`dora.dev`** pour les seuils chiffrés de l'année en cours.

Qualitativement, les ordres de grandeur qui distinguent les extrêmes sont les suivants :
- **Haute performance** : déploiements à la demande (quotidiens ou pluriquotidiens), *lead time* mesuré en heures (ou moins d'un jour), faible taux d'échec des changements, et reprise après incident en moins d'une heure (souvent via rollback automatisé ou désactivation de *feature flag*).
- **Faible performance** : déploiements rares (mensuels à semestriels), *lead time* mesuré en semaines ou en mois, taux d'échec élevé dû à la taille des lots, et reprise après incident pouvant prendre plusieurs jours.

### 2.3. Pourquoi utiliser la médiane plutôt que la moyenne seule ?

Les distributions de *Lead Time for Changes* et de *Recovery Time* sont généralement asymétriques (*right-skewed*) : la majorité des déploiements passe en 2 heures, mais un changement bloqué pendant un week-end ou un incident complexe de 18 heures peut fortement tirer la moyenne vers le haut.

En pratique d'ingénierie :
- la **médiane (p50)** indique le comportement typique du flux ;
- les **percentiles hauts (p90 / p95)** ou la **moyenne** complètent l'analyse pour repérer les valeurs extrêmes (*outliers*) et les blocages rares mais coûteux.

### 2.4. Comment collecter ces métriques sans saisie manuelle

Pour être fiables et non intrusives, les métriques DORA doivent être extraites automatiquement des événements réels de la chaîne logicielle :

```text
Git (horodatage commit / merge) ──┐
                                  ├──► Agrégateur de métriques ──► Tableaux de bord DORA
CI/CD (horodatage deploy prod)  ──┤    (par service / équipe)       (tendances dans le temps)
                                  │
Outil d'incident / alertes      ──┘
(horodatage détection & résolution)
```

---

## 3. Pratique / Laboratoire

Un script Python autonome et sans dépendance externe est fourni dans [`exercises/dora_metrics.py`](./exercises/dora_metrics.py). Il modélise 10 déploiements d'un service `orders-api` sur une fenêtre de 14 jours (2 semaines), valide la cohérence des horodatages UTC, puis calcule les 4 métriques DORA.

### Exécution (Linux / macOS / Windows avec Python 3.9+)

```bash
python3 exercises/dora_metrics.py
```

### Sortie exacte vérifiée

```text
=== Journal des déploiements (service: orders-api) ===
Fenêtre d'observation : 2025-03-03 -> 2025-03-17 (14 jours)

ID        Déployé (UTC)         Lead Time (h)   Incident  Reprise (min)
-----------------------------------------------------------------------
DEP-001   2025-03-03 11:30 UTC           2.50        non              -
DEP-002   2025-03-04 14:45 UTC           4.50        OUI           45.0
DEP-003   2025-03-05 10:00 UTC           1.50        non              -
DEP-004   2025-03-06 16:00 UTC           3.00        non              -
DEP-005   2025-03-07 15:00 UTC           6.00        non              -
DEP-006   2025-03-10 10:30 UTC           2.50        non              -
DEP-007   2025-03-11 13:00 UTC           2.00        OUI           25.0
DEP-008   2025-03-12 11:30 UTC           2.00        non              -
DEP-009   2025-03-13 17:30 UTC           3.50        non              -
DEP-010   2025-03-14 10:15 UTC           1.50        non              -

=== Synthèse des 4 métriques DORA ===
1. Deployment Frequency            : 10 déploiements (5.00/semaine, 0.71/jour)
2. Lead Time for Changes           : médiane = 2.50 h | moyenne = 2.90 h
3. Change Failure Rate (CFR)       : 20.0% (2/10 déploiements)
4. Failed Deployment Recovery Time : médiane = 35.0 min | moyenne = 35.0 min
```

### Interprétation technique de ce résultat

- **Débit** : 5 déploiements par semaine avec un *lead time* médian de 2,50 h indiquent un pipeline fluide et des lots de taille raisonnable.
- **Stabilité** : un temps de reprise médian de 35 min est court, mais un **CFR de 20 %** (1 déploiement sur 5 provoque un incident) signale un défaut de validation en amont (tests d'intégration manquants, dérive entre staging et production, ou absence de vérifications canari). C'est l'axe prioritaire à améliorer.

---

## 4. Pièges courants, sécurité et compromis

### Pièges courants

1. **Loi de Goodhart (« Lorsqu'une mesure devient un objectif managérial, elle cesse d'être une bonne mesure »)** : évaluer des équipes ou distribuer des primes sur le nombre de déploiements pousse à multiplier des déploiements vides ou artificiels et à ne plus déclarer les incidents mineurs pour faire baisser le CFR. Les métriques DORA servent à l'**amélioration continue par l'équipe**, jamais à la comparaison punitive entre équipes.
2. **Optimiser une seule métrique au détriment des trois autres** : pousser la *Deployment Frequency* en supprimant les tests automatisés fait exploser le *Change Failure Rate*. Les 4 métriques doivent toujours être lues ensemble comme un système équilibré.
3. **Comparer des systèmes de nature différente** : un microservice stateless web et un firmware embarqué ou un logiciel soumis à certification réglementaire n'ont pas les mêmes contraintes physiques de déploiement. La comparaison pertinente est l'**évolution d'un même système dans le temps**.

### Sécurité et compromis

- **Ne pas contourner les contrôles de sécurité pour réduire le *Lead Time*** : accélérer la mise en production en supprimant la revue de code, les scans de vulnérabilités ou la validation d'artefacts dégrade la posture de sécurité. La bonne approche consiste à automatiser et paralléliser ces contrôles dans la CI.
- **Compromis granularité vs complexité de mesure** : démarrer avec une collecte simple basée sur les tags/releases Git, les événements CI/CD et les tickets d'incident suffit largement avant d'investir dans des plateformes analytiques complexes.

---

## 5. Vérification

### Questions de compréhension

1. Pourquoi les métriques DORA doivent-elles toujours être analysées conjointement (débit + stabilité) plutôt qu'isolément ?
2. Quelle est la différence entre *Lead Time for Changes* (DORA) et le temps total depuis la création d'une idée métier dans le backlog ?
3. Pourquoi la médiane est-elle privilégiée pour analyser le *Lead Time* et le *Recovery Time*, et quel rôle joue encore la moyenne ou le p95 ?

### Mini-exercice concret

Modifie localement une copie de [`exercises/dora_metrics.py`](./exercises/dora_metrics.py) pour :
1. ajouter un onzième déploiement `DEP-011` dont le `lead_time` est de `48 h` (bloqué tout un week-end en attente de revue) et observer l'impact comparé sur la **médiane** et sur la **moyenne** ;
2. ajouter le calcul du **90e percentile** du *Lead Time* (ou de sa valeur maximale) afin de détecter ces blocages exceptionnels.

---

## 6. À retenir

- Les 4 métriques DORA mesurent conjointement le **débit** (*Deployment Frequency*, *Lead Time for Changes*) et la **stabilité** (*Change Failure Rate*, *Failed Deployment Recovery Time*).
- Les études empiriques DORA montrent que vitesse de livraison et stabilité opérationnelle se renforcent mutuellement grâce aux petits lots et à l'automatisation.
- Les seuils chiffrés évoluent selon les éditions annuelles : se référer à `dora.dev` pour les benchmarks actuels.
- Les métriques DORA sont des outils de diagnostic d'équipe pour identifier les goulots d'étranglement ; utilisées comme cibles punitives, elles produisent des effets pervers (loi de Goodhart).

---

## Références

- Nicole Forsgren, Jez Humble, Gene Kim, *Accelerate: The Science of Lean Software and DevOps* (IT Revolution, 2018).
- DORA — *DORA's software delivery metrics: the four keys* : https://dora.dev/guides/dora-metrics-four-keys/
- DORA — *Accelerate State of DevOps Reports* (site officiel et seuils annuels) : https://dora.dev/research/
- Google Cloud — *Four Keys* (approche open-source de collecte d'événements Git/CI/incidents) : https://github.com/dora-team/fourkeys
