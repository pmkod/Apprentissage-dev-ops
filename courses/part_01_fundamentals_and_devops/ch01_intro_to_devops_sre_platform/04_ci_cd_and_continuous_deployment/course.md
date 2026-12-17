# 1.4. Intégration continue (CI), livraison continue (CD) et déploiement continu

- **Partie** : Partie 1 — Fondamentaux de l'informatique et du DevOps
- **Chapitre** : Chapitre 1 — Introduction au DevOps, au SRE et au Platform Engineering
- **Point du sommaire** : `1.4. Intégration continue (CI), livraison continue (CD) et déploiement continu`

---

## 1. Intuition

Lorsqu'une équipe développe plusieurs fonctionnalités en parallèle sur des branches Git longues (plusieurs semaines), le jour de la fusion (*merge*) concentre trois risques simultanés : conflits de code complexes, incompatibilités entre modules et bugs découverts tardivement juste avant la mise en production. Ensuite, si la construction de l'artefact et son déploiement sur les serveurs sont réalisés à la main, chaque livraison devient lente, non reproductible et source d'erreur humaine.

Les pratiques **CI/CD** répondent à ce problème en transformant l'intégration, la validation et la mise en production en un **pipeline automatisé, déterministe et exécuté à haute fréquence** :

- **Intégration continue (CI)** : fusionner fréquemment le code dans la branche principale et vérifier automatiquement chaque changement (build + tests + contrôles qualité/sécurité).
- **Livraison continue (*Continuous Delivery*)** : garantir que tout artefact validé par la CI est prêt à être déployé en production à tout moment, via un déclenchement manuel contrôlé.
- **Déploiement continu (*Continuous Deployment*)** : déployer automatiquement en production chaque changement qui passe l'ensemble des vérifications automatisées, sans validation manuelle intermédiaire.

---

## 2. Explication structurée

### 2.1. Distinction précise entre CI, Continuous Delivery et Continuous Deployment

L'acronyme **CD** désigne deux niveaux distincts d'automatisation du déploiement. La frontière exacte se situe au déclenchement de la mise en production :

```text
                       ┌────────────────── Intégration continue (CI) ──────────────────┐
Commit / Push ──► Build ──► Tests unitaires & lint ──► Scan sécu ──► Artefact versionné
                                                                             │
                       ┌────────────── Livraison continue (CD) ──────────────┤
                       ▼                                                     │
            Déploiement Staging ──► Tests d'intégration / E2E                │
                       │                                                     │
                       ├──► [Validation humaine] ──► Déploiement Production  │  (Continuous Delivery)
                       │                                                     │
                       └──► [Automatique si vert] ─► Déploiement Production  │  (Continuous Deployment)
```

| Pratique | Déclencheur principal | Automatisé jusqu'où ? | Condition de passage en production |
| :--- | :--- | :--- | :--- |
| **Intégration continue (CI)** | Chaque commit / Pull Request sur la branche principale (`main`). | Build, tests automatisés, analyses statiques et publication d'un artefact. | Hors périmètre de la CI seule. |
| **Livraison continue (*Continuous Delivery*)** | Chaque artefact validé par la CI. | Déploiement automatisé jusqu'en préproduction (*staging*) et tests de validation. | Décision métier ou opérationnelle explicite (clic, tag Git ou approbation) exécutant un déploiement entièrement automatisé. |
| **Déploiement continu (*Continuous Deployment*)** | Chaque commit fusionné sur `main` qui franchit toutes les étapes. | De bout en bout jusqu'à la production (incluant déploiement progressif et rollback automatique). | Aucune intervention humaine : les garde-fous automatisés (tests, canaris, métriques) font foi. |

### 2.2. Propriétés techniques d'un pipeline CI/CD fiable

Un pipeline CI/CD robuste (décrit par Jez Humble et David Farley dans *Continuous Delivery*) repose sur cinq règles d'ingénierie :

1. **Construire les binaires une seule fois (*Build once, deploy everywhere*)** : le même artefact immuable (binaire compilé, archive signée ou image OCI identifiée par son digest SHA-256) est promu du test vers le staging puis la production. On ne recompile jamais le code pour chaque environnement ; seule la configuration externe change (variables d'environnement, secrets, fichiers de config).
2. **Déploiement identique sur tous les environnements** : le mécanisme qui déploie en staging est exactement le même script, manifeste ou workflow que celui utilisé en production. Chaque déploiement en staging teste ainsi la procédure de mise en production elle-même.
3. **Intégration fréquente sur la branche principale** : la CI ne consiste pas seulement à installer GitHub Actions ou GitLab CI. Si les développeurs travaillent sur des branches isolées pendant trois semaines sans fusionner, l'intégration n'est pas continue (*Trunk-Based Development* et branches courtes < 1–2 jours sont des catalyseurs clés).
4. **Arrêt immédiat en cas d'échec (*Stop the line*)** : si une étape échoue, le pipeline s'arrête immédiatement et ne produit ni ne promeut aucun artefact. Réparer un pipeline rouge est prioritaire.
5. **Reproductibilité et versions épinglées** : les dépendances applicatives (`package-lock.json`, `uv.lock`, `go.sum`) et les versions d'outils du pipeline sont épinglées afin qu'un build relancé deux semaines plus tard produise le même résultat.

### 2.3. Découpler le déploiement de la mise à disposition (*Deploy vs Release*)

Le déploiement continu est souvent rendu sûr grâce au découplage entre :
- **le déploiement technique (*Deployment*)** : installer et exécuter une nouvelle version du binaire ou de l'image sur l'infrastructure de production ;
- **l'activation fonctionnelle (*Release*)** : rendre la nouvelle fonctionnalité visible aux utilisateurs finaux.

Ce découplage s'appuie sur :
- les **feature flags** (drapeaux de fonctionnalités) permettant d'activer une fonctionnalité pour 1 %, 10 %, puis 100 % des utilisateurs et de la désactiver instantanément sans redéployer ;
- les **stratégies de déploiement progressif** : *Rolling Update* (remplacement progressif d'instances), *Blue/Green* (bascule entre deux environnements complets) et *Canary* (routage d'un faible pourcentage du trafic vers la nouvelle version avec comparaison automatique des taux d'erreur et latences).

---

## 3. Pratique / Laboratoire

Voici un exemple minimal, lisible et fonctionnel de workflow **GitHub Actions** illustrant la séparation entre CI (validation sur toute Pull Request) et étape de livraison continue (déploiement uniquement sur `main` après succès des tests).

Fichier typique : `.github/workflows/ci-cd.yml` (cible : runner Linux `ubuntu-24.04`).

```yaml
name: CI-CD Pipeline

on:
  push:
    branches: ["main"]
  pull_request:
    branches: ["main"]

permissions:
  contents: read # Principe du moindre privilège sur le GITHUB_TOKEN

jobs:
  ci-validate:
    name: Build, Lint & Tests
    runs-on: ubuntu-24.04
    steps:
      - name: Récupérer le code source
        uses: actions/checkout@v4

      - name: Installer Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Installer les dépendances (versions épinglées)
        run: pip install --no-cache-dir -r requirements.txt

      - name: Lancer les tests unitaires
        run: pytest -q

  cd-deploy-staging:
    name: Déploiement Staging (Livraison continue)
    needs: ci-validate
    if: github.event_name == 'push' && github.ref == 'refs/heads/main'
    runs-on: ubuntu-24.04
    environment: staging
    steps:
      - name: Déployer l'artefact validé en staging
        run: echo "Déploiement reproductible de $GITHUB_SHA vers staging"

  cd-deploy-prod:
    name: Déploiement Production (avec validation manuelle d'environnement)
    needs: cd-deploy-staging
    runs-on: ubuntu-24.04
    environment: production # Peut exiger des reviewers dans les paramètres GitHub
    steps:
      - name: Promouvoir le même artefact en production
        run: echo "Promotion de $GITHUB_SHA vers production"
```

**Lecture technique du workflow** :
- Le job `ci-validate` tourne sur chaque Pull Request et chaque push sur `main`.
- Le mot-clé `needs` garantit qu'un échec de test bloque toute promotion.
- L'attribut `environment: production` permet, dans GitHub Actions, d'exiger une approbation humaine (passage en **Continuous Delivery**) ou, sans approbation configurée et avec des tests post-déploiement automatiques, d'opérer en **Continuous Deployment**.

---

## 4. Pièges courants, sécurité et compromis

### Pièges courants

1. **Recompiler l'artefact entre staging et production** : si la production relance un `npm install` ou `docker build` indépendant, une dépendance mineure mise à jour entre-temps peut casser la production alors que le staging était vert.
2. **Suite de tests trop lente ou non déterministe (*flaky*)** : une CI qui prend 45 minutes ou échoue aléatoirement incite les développeurs à espacer leurs commits ou à désactiver les vérifications.
3. **Oublier la compatibilité des migrations de base de données** : un déploiement automatisé avec retour arrière échoue si la nouvelle version applique immédiatement un `DROP COLUMN` incompatible avec la version précédente. La pratique standard est le motif **Expand and Contract** (ajouter la nouvelle colonne, déployer le code compatible avec les deux schémas, migrer les données, puis supprimer l'ancienne colonne dans un déploiement ultérieur).

### Sécurité et compromis

- **Sécurité de la chaîne logistique (*Software Supply Chain*)** : un pipeline CI/CD détient souvent des identifiants permettant de déployer en production. Il constitue donc une cible critique :
  - utiliser **OIDC** (jetons éphémères) plutôt que des clés cloud statiques longue durée stockées dans les secrets CI ;
  - limiter `permissions` au strict minimum ;
  - ne jamais exécuter de secrets de production sur des Pull Requests issues de forks externes non approuvés ;
  - épingler les actions tierces par commit SHA complet en environnement sensible.
- **Compromis Continuous Delivery vs Continuous Deployment** : le déploiement continu exige une excellente couverture de tests automatisés, une observabilité fine et un rollback rapide. Pour des produits soumis à des validations réglementaires ou à des contraintes commerciales synchronisées (ex. annonce produit à heure fixe), la **Livraison continue** (complétée par des *feature flags*) est souvent préférable.

---

## 5. Vérification

### Questions de compréhension

1. Quelle est la différence exacte entre *Continuous Delivery* (livraison continue) et *Continuous Deployment* (déploiement continu) ?
2. Pourquoi le principe *Build once, deploy everywhere* interdit-il de reconstruire un binaire ou une image Docker au moment de passer du staging à la production ?
3. Comment les *feature flags* permettent-ils de séparer le déploiement technique de l'activation fonctionnelle ?

### Mini-exercice concret

Une équipe met en place un pipeline GitLab CI / GitHub Actions pour une application web connectée à PostgreSQL. Actuellement :
- l'étape de déploiement en production exécute `git pull` sur le serveur, puis `pip install -r requirements.txt` (sans versions épinglées) ;
- un script de migration supprime une colonne renommée avant le redémarrage de l'application ;
- le pipeline utilise une clé d'administration cloud permanente valable sur tous les environnements.

Identifie les **trois risques majeurs** de ce pipeline et propose une correction précise pour chacun.

---

## 6. À retenir

- **CI** automatise la validation à chaque intégration sur la branche principale ; **Continuous Delivery** maintient un artefact déployable en permanence avec déclenchement manuel en production ; **Continuous Deployment** automatise jusqu'à la production.
- Un artefact immuable est construit une seule fois puis promu à travers les environnements avec une configuration externalisée.
- La sécurité du pipeline CI/CD (moindre privilège, OIDC, séparation des secrets, épinglage des dépendances) est critique car le pipeline dispose d'un accès privilégié vers la production.
- Les *feature flags*, les déploiements progressifs et les migrations compatibles (*Expand and Contract*) rendent les mises en production fréquentes et réversibles.

---

## Références

- Jez Humble, David Farley, *Continuous Delivery: Reliable Software Releases through Build, Test, and Deployment Automation* (Addison-Wesley, 2010).
- Martin Fowler, *Continuous Integration* : https://martinfowler.com/articles/continuousIntegration.html
- Martin Fowler, *Feature Toggles (Feature Flags)* : https://martinfowler.com/articles/feature-toggles.html
- Documentation officielle GitHub Actions (sécurité et déploiements) : https://docs.github.com/en/actions/security-for-github-actions
- Twelve-Factor App (Facteur III — Config, Facteur V — Build, release, run) : https://12factor.net/
