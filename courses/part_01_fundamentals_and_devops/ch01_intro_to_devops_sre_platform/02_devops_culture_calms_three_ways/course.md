# 1.2. Culture DevOps, principes CALMS et les trois voies (*The Three Ways*)

- **Partie** : Partie 1 — Fondamentaux de l'informatique et du DevOps
- **Chapitre** : Chapitre 1 — Introduction au DevOps, au SRE et au Platform Engineering
- **Point du sommaire** : `1.2. Culture DevOps, principes CALMS et les trois voies (The Three Ways)`

---

## 1. Intuition

Deux équipes utilisant exactement la même pile technique (Git, CI/CD, Docker, Terraform, Prometheus) obtiennent parfois des résultats opposés en production : l'une déploie plusieurs fois par jour avec peu d'incidents, tandis que l'autre accumule des pannes, des régressions et des blocages de mise en production.

La différence ne vient pas de la syntaxe des outils, mais des **règles opérationnelles et comportementales** qui régissent le travail quotidien : comment les incidents sont analysés, comment les décisions de mise en production sont prises, quelles données sont partagées entre équipes, et comment les goulots d'étranglement sont traités.

Deux cadres de référence structurent cette approche de manière concrète et mesurable :
- le modèle **CALMS**, qui identifie les cinq dimensions à faire progresser conjointement ;
- **les Trois Voies (*The Three Ways*)**, formalisées par Gene Kim, qui décrivent la mécanique de flux, de rétroaction et d'apprentissage continu d'un système sociotechnique d'ingénierie.

---

## 2. Explication structurée

### 2.1. Le modèle CALMS

Initialement proposé sous l'acronyme CAMS par John Willis et Damon Edwards (2010), puis étendu en **CALMS** par Jez Humble avec l'ajout du **L** (*Lean*), ce cadre sert de grille d'évaluation d'une démarche DevOps :

| Pilier | Signification technique et organisationnelle | Manifestations concrètes en ingénierie |
| :--- | :--- | :--- |
| **C — Culture** | Responsabilité partagée du service en production, transparence sur les incidents, sécurité psychologique. | Postmortems sans blâme (*blameless postmortems*), revues de code constructives, rotation d'astreinte assumée par l'équipe produit. |
| **A — Automation** | Exécution déterministe et répétable des opérations de build, test, provisionnement et déploiement. | Pipelines CI/CD, Infrastructure as Code (Terraform/OpenTofu, Ansible), tests automatisés, renouvellement automatique de certificats TLS. |
| **L — Lean** | Réduction des tâches sans valeur ajoutée, limitation du travail en cours (*WIP*), livraison par petits lots. | Pull Requests de taille réduite, suppression des approbations redondantes, suivi des temps d'attente dans le pipeline. |
| **M — Measurement** | Décisions basées sur des données objectives plutôt que sur des impressions. | Métriques DORA, SLO/SLI, taux d'erreur HTTP, latence p95/p99, temps de build CI, coûts cloud par service. |
| **S — Sharing** | Circulation libre des connaissances, des diagnostics et des outils entre développeurs, ops et sécurité. | Runbooks versionnés dans Git, tableaux de bord d'observabilité accessibles à tous, bibliothèques et modules IaC internes réutilisables. |

### 2.2. Les Trois Voies (*The Three Ways*)

Présentées dans *The Phoenix Project* puis détaillées dans *The DevOps Handbook*, les Trois Voies décrivent trois principes de fonctionnement complémentaires.

```text
  [1re Voie : Flux (Flow)]
  Développement ──► Intégration/Tests ──► Déploiement ──► Production
        ▲                                                      │
        │        [2e Voie : Rétroaction (Feedback)]            │
        └──────── Alertes, métriques, logs, résultats CI ──────┘
                                 │
                                 ▼
         [3e Voie : Apprentissage continu et expérimentation]
         Postmortems sans blâme, tests de résilience, amélioration continue
```

#### Première Voie : Principes du flux (*Flow*)
Accélérer et fiabiliser la circulation du travail de gauche à droite (du commit vers la production) :
- rendre tout le travail visible (tableaux Kanban, issues, pipelines) ;
- limiter la taille des lots (*small batch sizes*) et le travail en cours (*Work In Progress* — WIP) ;
- réduire le nombre de transferts entre équipes (*handoffs*) qui provoquent pertes de contexte et délais ;
- identifier et éliminer les goulots d'étranglement (par exemple une suite de tests manuels de 3 jours avant chaque release).

#### Deuxième Voie : Principes de rétroaction (*Feedback*)
Créer des boucles de retour rapides, automatisées et précises de droite à gauche (de la production et des tests vers les développeurs) :
- détecter les défauts au plus tôt (*shift-left*) : linting et tests unitaires locaux, puis tests d'intégration en CI avant toute fusion ;
- arrêter et corriger immédiatement un pipeline cassé plutôt que d'empiler de nouveaux commits dessus ;
- exposer en temps réel la télémétrie de production (logs, métriques, traces) aux équipes qui modifient le code ;
- déclencher des alertes actionnables liées à l'impact utilisateur plutôt que des alertes bruyantes ignorées.

#### Troisième Voie : Apprentissage continu et expérimentation (*Continual Learning and Experimentation*)
Institutionnaliser l'amélioration quotidienne du système :
- conduire des **postmortems sans blâme** (*blameless postmortems*) après chaque incident majeur : on cherche quelle défaillance du système (manque de garde-fou, absence de test, alerte tardive, procédure ambiguë) a permis l'erreur, plutôt que de sanctionner l'opérateur ;
- convertir les découvertes locales d'une équipe en améliorations globales (modules partagés, vérifications automatiques ajoutées en CI, mise à jour de runbooks) ;
- réserver du temps planifié pour la réduction de la dette technique et l'exercice de reprise après incident (*Game Days*, tests de restauration de sauvegardes).

### 2.3. Typologie culturelle de Westrum (validée par DORA)

Les recherches DORA (*Accelerate*) utilisent la typologie des cultures organisationnelles du sociologue Ron Westrum pour mesurer la circulation de l'information :

| Type de culture | Traitement des incidents | Circulation de l'information | Impact mesuré par DORA |
| :--- | :--- | :--- | :--- |
| **Pathologique** (orientée pouvoir) | Recherche de coupables, dissimulation des erreurs. | Rétention d'information, cloisonnement fort. | Corrélée à une faible performance logicielle et opérationnelle. |
| **Bureaucratique** (orientée règles) | Respect strict des procédures, responsabilité segmentée par service. | Transmission lente par voies hiérarchiques formelles. | Niveau intermédiaire, forte inertie face aux incidents imprévus. |
| **Générative** (orientée performance/mission) | Enquête sur les causes systèmes, apprentissage collectif. | Partage actif, coopération transversale, signalement précoce des risques. | Fortement corrélée à de hautes performances de livraison et de stabilité. |

---

## 3. Pratique / Laboratoire

### Exercice : rédiger un mini-postmortem sans blâme orienté causes systèmes

Un ingénieur exécute par erreur un script de purge de base de données sur l'environnement de production au lieu de l'environnement de préproduction, provoquant 35 minutes d'indisponibilité.

Compare deux formulations de compte rendu et applique la structure d'un postmortem technique exploitable :

- **Formulation orientée blâme (à proscrire)** : *« L'ingénieur X n'a pas relu sa commande avant de l'exécuter. Action : demander à l'équipe d'être plus attentive. »*
- **Formulation orientée système (pratique SRE/DevOps)** :

```markdown
# Postmortem INC-2025-042 — Purge accidentelle sur base de production

## Résumé et impact
- Durée : 35 min (14h12 -> 14h47 UTC).
- Impact : erreurs HTTP 500 sur le service `orders-api` pendant la restauration.

## Chronologie factuelle (extrait)
- 14h12 : Exécution de `purge_old_records.sh` depuis un poste d'administration connecté au cluster prod.
- 14h14 : Alerte `HighErrorRate` déclenchée (latence de détection : 2 min).
- 14h20 : Identification de la table vidée et démarrage de la restauration PITR (Point-in-Time Recovery).
- 14h47 : Vérification d'intégrité terminée et trafic rétabli.

## Causes contributives (système)
1. Les variables d'environnement de préproduction et de production partagent le même profil d'accès administrateur.
2. Le script `purge_old_records.sh` ne vérifie ni le nom d'hôte cible ni un drapeau explicite `--confirm-prod`.
3. L'utilisateur SQL utilisé au quotidien dispose des droits `DROP`/`TRUNCATE` en production.

## Actions correctives (avec responsable et échéance)
- [P0] Restreindre le rôle SQL opérationnel (principe du moindre privilège : lecture seule par défaut).
- [P1] Ajouter un garde-fou d'environnement dans le script et exécuter les maintenances via pipeline CI audité.
- [P2] Séparer les comptes/sessions cloud et afficher un prompt terminal distinctif pour la production.
```

---

## 4. Pièges courants, sécurité et compromis

### Pièges courants

1. **Automatiser sans mesurer** : multiplier les scripts et pipelines sans suivre le taux d'échec CI, la durée des déploiements ou les causes d'incidents masque les vrais goulots d'étranglement.
2. **Postmortem sans suivi des actions** : rédiger un document post-incident sans prioriser ni exécuter les actions correctives transforme la 3e Voie en exercice purement administratif.
3. **Confondre culture sans blâme et absence de responsabilité** : *blameless* ne signifie pas que tout est permis ; la responsabilité individuelle consiste à signaler rapidement les erreurs, respecter les garde-fous techniques et contribuer aux correctifs durables.

### Sécurité et compromis

- **Transparence (Sharing) vs moindre privilège** : partager les dashboards, logs anonymisés et runbooks est souhaitable ; en revanche, l'accès en écriture à la production, aux secrets ou aux données personnelles (PII) doit rester strictement cloisonné et audité (RBAC, accès juste-à-temps).
- **Vitesse de rétroaction vs coût de calcul** : exécuter l'intégralité des tests end-to-end sur chaque commit fournit un retour riche, mais peut allonger la CI à 45 minutes. Le compromis standard consiste à étager les contrôles : vérifications rapides (< 5 min) à chaque push, suites lourdes avant fusion ou en déploiement progressif.

---

## 5. Vérification

### Questions de compréhension

1. Quel pilier du modèle CALMS fait défaut lorsqu'une équipe possède une CI/CD entièrement automatisée mais ignore son taux d'échec de déploiement et son temps de reprise ?
2. Quelle différence existe-t-il entre la Première Voie (Flux) et la Deuxième Voie (Rétroaction) ? Donne un exemple technique concret pour chacune.
3. Pourquoi demander aux ingénieurs « de faire plus attention » après une erreur manuelle en production est-il inefficace sur le plan de la fiabilité ?

### Mini-exercice concret

Tu rejoins une équipe dont le pipeline CI est en échec (*rouge*) depuis 4 jours. Les développeurs continuent de fusionner leurs branches en contournant la vérification CI parce qu'un test d'intégration échoue de manière intermittente (*flaky test*).

1. Identifie quelles Voies et quels piliers CALMS sont rompus dans cette situation.
2. Propose un plan d'action en 3 étapes pour restaurer la confiance dans la boucle de rétroaction.

---

## 6. À retenir

- Le modèle **CALMS** (Culture, Automation, Lean, Measurement, Sharing) rappelle que l'outillage seul ne suffit pas sans organisation, mesure et partage.
- Les **Trois Voies** structurent l'ingénierie DevOps : optimiser le **flux** (Dev → Prod), raccourcir la **rétroaction** (Prod/CI → Dev) et systématiser l'**apprentissage continu**.
- Une culture organisationnelle **générative** (au sens de Westrum) favorise la remontée rapide des problèmes et l'analyse des causes systèmes.
- Les **postmortems sans blâme** transforment chaque incident en amélioration technique durable (garde-fous, tests, réduction de privilèges).

---

## Références

- Gene Kim, Jez Humble, Patrick Debois, John Willis, *The DevOps Handbook* (2e éd., IT Revolution, 2021).
- Gene Kim, Kevin Behr, George Spafford, *The Phoenix Project* (IT Revolution, 2013).
- Nicole Forsgren, Jez Humble, Gene Kim, *Accelerate* (IT Revolution, 2018), chapitre sur la culture organisationnelle (modèle de Westrum).
- Google SRE Book, chapitre *Postmortem Culture: Learning from Failure* : https://sre.google/sre-book/postmortem-culture/
- DORA Capabilities — *Westrum organizational culture* : https://dora.dev/capabilities/westrum-organizational-culture/
