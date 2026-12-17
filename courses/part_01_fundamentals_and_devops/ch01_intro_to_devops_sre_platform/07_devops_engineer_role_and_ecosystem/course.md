# 1.7. Missions, responsabilités et écosystème technique d'un ingénieur DevOps

- **Partie** : Partie 1 — Fondamentaux de l'informatique et du DevOps
- **Chapitre** : Chapitre 1 — Introduction au DevOps, au SRE et au Platform Engineering
- **Point du sommaire** : `1.7. Missions, responsabilités et écosystème technique d'un ingénieur DevOps`

---

## 1. Intuition

Lorsqu'on débute en DevOps, la quantité d'outils visibles sur le marché (des centaines de projets recensés dans le *CNCF Landscape*) donne l'impression qu'il faudrait tout apprendre en même temps. En réalité, un ingénieur DevOps compétent ne mémorise pas 100 outils : il maîtrise des **fondamentaux systèmes durables** (Linux, réseau, Git, scripting, sécurité, architecture distribuée) et sait assembler **un outil de référence par catégorie fonctionnelle** pour résoudre des problèmes de production précis.

Ce point cartographie les missions quotidiennes réelles d'un ingénieur DevOps, son écosystème technique organisé par couches fonctionnelles, et l'ordre logique dans lequel ces compétences seront acquises tout au long de cette formation.

---

## 2. Explication structurée

### 2.1. Missions et responsabilités concrètes au quotidien

Les responsabilités d'un ingénieur DevOps s'articulent autour de sept domaines opérationnels :

1. **Automatisation de la livraison logicielle (CI/CD)** : concevoir, maintenir et sécuriser des pipelines de build, tests automatisés, packaging d'artefacts et déploiement progressif.
2. **Infrastructure programmable (IaC et gestion de configuration)** : décrire réseaux, machines virtuelles, clusters, bases de données et droits IAM sous forme de code versionné, relu et idempotent.
3. **Conteneurisation et orchestration** : packager les applications de manière reproductible et sécurisée (images minimales non-root), puis gérer leur déploiement, leur mise à l'échelle et leur résilience.
4. **Observabilité et diagnostic** : collecter et corréler logs structurés, métriques et traces distribuées ; définir des alertes pertinentes ; diagnostiquer les pannes système, réseau ou applicatives en production.
5. **Sécurité opérationnelle (DevSecOps)** : gérer les secrets (jamais en clair dans Git), appliquer le moindre privilège IAM/RBAC, automatiser les scans de vulnérabilités et durcir les hôtes et conteneurs.
6. **Fiabilité et continuité d'activité** : concevoir et tester réellement les sauvegardes et restaurations (RPO/RTO), documenter les *runbooks*, participer à la gestion d'incidents et aux postmortems sans blâme.
7. **Maîtrise des coûts cloud (FinOps) et documentation** : dimensionner les ressources selon la charge réelle, suivre les dépenses par environnement/service, rédiger des ADR (*Architecture Decision Records*) et accompagner les équipes produit.

### 2.2. L'écosystème technique par catégorie fonctionnelle

Plutôt que d'apprendre des outils isolés, il faut classer l'écosystème par **problème résolu**. Les outils changent plus vite que les concepts sous-jacents :

| Couche / Catégorie | Problème technique résolu | Standards et outils représentatifs |
| :--- | :--- | :--- |
| **OS & Réseau** | Exécution de processus, isolation, connectivité, DNS, TLS, diagnostic bas niveau. | Linux (Ubuntu/Debian, Rocky/RHEL, Alpine), `systemd`, TCP/IP, HTTP/HTTPS, DNS, OpenSSH, `nftables`/pare-feu. |
| **Scripting & Versioning** | Automatisation système, glue logicielle, historique traçable et collaboratif. | Git, Bash (`set -euo pipefail`), Python, Go (écosystème cloud-native). |
| **CI/CD & Registres** | Validation, build reproductible, stockage immuable d'artefacts et déploiement. | GitHub Actions, GitLab CI, Jenkins, registres OCI (GHCR, ECR, Harbor). |
| **Conteneurs & Orchestration** | Packaging portable, isolation par namespaces/cgroups, ordonnancement distribué. | Docker, containerd, OCI, Docker Compose, Kubernetes, Helm, Argo CD / Flux (GitOps). |
| **Cloud & IaC** | Provisionnement déclarable et gestion de configuration reproductible. | AWS, GCP, Azure ; Terraform / OpenTofu ; Ansible ; Packer. |
| **Observabilité** | Mesure de l'état interne du système (métriques, logs, traces, alertes). | Prometheus, Grafana, Alertmanager, Loki / OpenSearch, OpenTelemetry, Jaeger / Tempo. |
| **Sécurité & Secrets** | Stockage sécurisé de secrets, contrôle de politiques, analyse de vulnérabilités. | HashiCorp Vault, SOPS, Trivy, Semgrep, OPA / Kyverno, cert-manager. |

### 2.3. Ordre d'apprentissage et dépendances techniques

Les couches de cet écosystème ne sont pas indépendantes : chaque couche supérieure s'appuie directement sur les mécanismes de la couche inférieure.

```text
  [1] Systèmes, Linux & Réseaux (processus, fichiers, TCP/IP, DNS, TLS)
                  │
                  ▼
  [2] Scripting (Bash, Python) & Git (automatisation et traçabilité)
                  │
                  ▼
  [3] CI/CD & Conteneurs (pipelines, images OCI, Docker Compose)
                  │
                  ▼
  [4] Cloud, Infrastructure as Code (Terraform/OpenTofu) & Ansible
                  │
                  ▼
  [5] Orchestration (Kubernetes, Helm, GitOps)
                  │
                  ▼
  [6] Observabilité, Sécurité (DevSecOps), SRE & FinOps (transversaux dès l'étape 1)
```

Vouloir déboguer un `CrashLoopBackOff` ou un problème `Ingress`/DNS dans Kubernetes sans maîtriser les processus Linux, les codes de sortie, les sockets TCP, le DNS et TLS conduit à diagnostiquer par essais-erreurs aléatoires.

---

## 3. Pratique / Laboratoire

### Exercice : inventorier la chaîne d'outils minimale d'un environnement de production réel

Pour passer du concept à la pratique, voici la **pile minimale cohérente** (*baseline*) capable d'opérer une application web en production de manière professionnelle, sans empiler d'outils superflus :

```text
Application (Python/Node/Go) + Base PostgreSQL
├── Code & Revue       : Git + dépôt distant (GitHub ou GitLab)
├── CI/CD              : GitHub Actions (ou GitLab CI) — lint, tests, scan, build, deploy
├── Packaging          : Dockerfile multi-stage (utilisateur non-root, digest épinglé)
├── Infrastructure     : Terraform/OpenTofu (réseau, VM/cluster, BDD managée, IAM)
├── Configuration OS   : Ansible (si VM) ou manifestes déclaratifs (si Kubernetes)
├── Secrets            : Gestionnaire dédié (Vault ou Secret Manager cloud, OIDC en CI)
├── Observabilité      : Prometheus + Grafana + logs structurés JSON + alertes SLO
└── Documentation      : README exécutable, runbooks d'incident, ADR versionnés dans Git
```

**Action concrète pour ton parcours** : crée dès maintenant dans ton espace de travail un tableau de suivi personnel indiquant, pour chacune des 7 catégories du tableau 2.2, ton niveau actuel (`Découverte` / `Pratique guidée` / `Autonome en debug`) afin de mesurer ta progression à la fin de chaque partie du sommaire.

---

## 4. Pièges courants, sécurité et compromis

### Pièges courants

1. **Le *Resume-Driven Development* (sur-ingénierie guidée par le CV)** : déployer Kubernetes, un *service mesh* (Istio) et Kafka pour une application interne utilisée par 50 personnes qui tournerait de manière plus fiable et moins coûteuse sur un service conteneurisé managé ou deux VM automatisées.
2. **Négliger les fondamentaux Linux et réseau** : copier-coller des manifestes YAML ou des modules Terraform sans comprendre les permissions UNIX, le routage IP, le DNS ou les certificats TLS bloque l'ingénieur dès la première panne non triviale.
3. **Automatiser sans documenter les décisions (absence d'ADR et de runbooks)** : un pipeline complexe sans documentation d'architecture ni procédure d'urgence crée un point de défaillance unique humain (*bus factor = 1*).

### Sécurité et compromis

- **Responsabilité sécurité élevée** : l'ingénieur DevOps manipule souvent des privilèges d'administration infrastructure, des registres d'images et des pipelines de déploiement. Une compromission de son poste ou d'un jeton CI expose l'ensemble de la production. Hygiène impérative : MFA matérielle ou forte, clés SSH protégées par phrase de passe, aucun secret commité dans Git, comptes cloud séparés (`dev`, `staging`, `prod`).
- **Compromis managé vs auto-hébergé** : exploiter soi-même une base PostgreSQL haute disponibilité ou un cluster Kubernetes sur VM brutes offre un contrôle total et une valeur pédagogique forte, mais impose un coût opérationnel élevé (mises à jour, sauvegardes, bascule, astreinte). En production, recourir à des services managés pour les composants critiques à état (*stateful*) libère du temps d'ingénierie pour la valeur produit, au prix d'un coût de licence et d'une dépendance fournisseur à évaluer.

---

## 5. Vérification

### Questions de compréhension

1. Pourquoi l'apprentissage de Linux et des réseaux (TCP/IP, DNS, TLS) constitue-t-il un prérequis direct avant Kubernetes ?
2. Cite trois risques majeurs associés à la sur-ingénierie (*Resume-Driven Development*) dans le choix d'un écosystème DevOps.
3. Quels sont les avantages et les inconvénients d'un service managé cloud par rapport à un déploiement auto-hébergé pour une base de données de production ?

### Mini-exercice concret

Une PME lance une application SaaS B2B (une API backend, un frontend statique, une base PostgreSQL, 500 utilisateurs actifs quotidiens) avec une équipe de 4 développeurs et 1 ingénieur DevOps.

Compare deux propositions d'architecture :
- **Proposition A** : cluster Kubernetes auto-hébergé sur 6 VM avec Istio, Kafka, Ceph, Vault auto-hébergé et 12 microservices.
- **Proposition B** : monolite modulaire conteneurisé déployé sur un service managé (ou 2 VM + reverse proxy), PostgreSQL managé avec sauvegardes automatisées testées, CI/CD GitHub Actions, Terraform et observabilité Prometheus/Grafana (ou managée).

Justifie en 5 points techniques laquelle retenir en évaluant la fiabilité, la charge opérationnelle, le temps de livraison, la sécurité et le coût.

---

## 6. À retenir

- Un ingénieur DevOps combine des **fondamentaux systèmes durables** (Linux, réseau, scripting, Git, sécurité) et la maîtrise d'un outil représentatif par couche fonctionnelle.
- Son rôle couvre la CI/CD, l'IaC, les conteneurs, l'observabilité, le DevSecOps, la fiabilité et le FinOps.
- La complexité d'une architecture doit toujours être proportionnée aux contraintes réelles (charge, taille d'équipe, exigences de disponibilité et de conformité).
- Les compétences s'empilent dans un ordre logique : maîtriser les couches basses garantit la capacité à diagnostiquer les pannes dans les couches d'abstraction supérieures.

---

## Références

- Cloud Native Computing Foundation (CNCF) Landscape : https://landscape.cncf.io/
- DevOps Roadmap communautaire de référence : https://roadmap.sh/devops
- Twelve-Factor App (méthodologie pour applications cloud-native) : https://12factor.net/
- Gene Kim, Jez Humble, Patrick Debois, John Willis, *The DevOps Handbook* (2e éd., IT Revolution, 2021).
- FinOps Foundation — *FinOps Framework* : https://www.finops.org/framework/
