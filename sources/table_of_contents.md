# SOMMAIRE COMPLET — FORMATION INGÉNIEUR DEVOPS

## PARTIE 1 — FONDAMENTAUX DE L'INFORMATIQUE ET DU DEVOPS

### Chapitre 1 : Introduction au DevOps, au SRE et au Platform Engineering

1.1. Qu'est-ce que le DevOps ? Problème résolu et origines

1.2. Culture DevOps, principes CALMS et les trois voies (*The Three Ways*)

1.3. Cycle de vie du développement logiciel (SDLC), Agile, Scrum et Kanban

1.4. Intégration continue (CI), livraison continue (CD) et déploiement continu

1.5. Métriques DORA et mesure de la performance logicielle

1.6. Différences et complémentarités entre Dev, SysAdmin, DevOps, SRE et Platform Engineer

1.7. Missions, responsabilités et écosystème technique d'un ingénieur DevOps

### Chapitre 2 : Fondamentaux des systèmes informatiques

2.1. Architecture d'un ordinateur : CPU, mémoire RAM, cache, bus et stockage

2.2. Fonctionnement d'un système d'exploitation : espace noyau (*kernel space*) et espace utilisateur (*user space*)

2.3. Processus, threads, ordonnancement, signaux et services

2.4. Stockage, blocs, inodes et systèmes de fichiers

2.5. Différences techniques entre Linux, macOS et Windows

2.6. Architecture client-serveur, sockets et flux réseau

2.7. Machines physiques, machines virtuelles et conteneurs : différences d'isolation

2.8. Introduction aux architectures distribuées et à leurs modes de défaillance

### Chapitre 3 : Environnement de travail et laboratoire DevOps local

3.1. Choix de l'environnement Linux local : VM (VirtualBox, UTM, Multipass, Lima), WSL2 et conteneurs

3.2. Installation et prise en main d'un serveur Linux (Ubuntu Server / Debian)

3.3. Terminaux, shells (Bash, Zsh), multiplexeurs (`tmux`) et productivité en ligne de commande

3.4. Configuration de SSH : clés asymétriques, `~/.ssh/config`, agent SSH et sécurité de base

3.5. Visual Studio Code et développement distant (Remote-SSH, Dev Containers)

3.6. Installation et configuration initiale de Git

3.7. Organisation d'un laboratoire DevOps local reproductible et gestion de la documentation

## PARTIE 2 — ADMINISTRATION SYSTÈME LINUX, RÉSEAUX ET SERVICES

### Chapitre 4 : Linux — Fondamentaux

4.1. Architecture de Linux : noyau, GNU/utilitaires, init et distributions (Debian/Ubuntu, RHEL/Rocky, Alpine)

4.2. Hiérarchie standard du système de fichiers Linux (FHS : `/etc`, `/var`, `/usr`, `/proc`, `/sys`, `/tmp`)

4.3. Navigation, gestion des fichiers, liens durs (*hard links*) et liens symboliques (*symlinks*)

4.4. Gestion des utilisateurs, groupes, `/etc/passwd`, `/etc/group` et élévation de privilèges (`sudo`)

4.5. Permissions Unix (`rwx`, `chmod`, `chown`, `umask`), bits spéciaux (SUID, SGID, Sticky Bit) et ACL

4.6. Gestion des paquets et dépôts avec `apt` (Debian/Ubuntu) et `dnf` (RHEL/Rocky)

4.7. Variables d'environnement, `PATH` et fichiers d'initialisation du shell

4.8. Entrées/sorties standard (`stdin`, `stdout`, `stderr`), redirections et pipes (`|`)

4.9. Commandes essentielles de recherche et d'inspection (`find`, `grep`, `less`, `head`, `tail`, `wc`, `sort`, `uniq`)

4.10. Édition de fichiers en terminal avec Vim et Nano

### Chapitre 5 : Linux — Administration avancée et diagnostic

5.1. Gestion des processus, hiérarchie, signaux (`SIGTERM`, `SIGKILL`, `SIGHUP`) et commandes (`ps`, `top`, `htop`, `kill`)

5.2. Gestion des services avec `systemd` : unités (`.service`, `.timer`, `.socket`), `systemctl` et écriture d'une unité

5.3. Séquence de démarrage Linux (UEFI/BIOS, GRUB, noyau, `initramfs`, `systemd`)

5.4. Gestion des disques, partitions, systèmes de fichiers (`ext4`, `xfs`), montage (`/etc/fstab`) et LVM

5.5. Surveillance des ressources CPU, mémoire, swap et I/O (`vmstat`, `iostat`, `free`, `df`, `du`, `lsof`)

5.6. Administration et durcissement d'OpenSSH (`sshd_config`, authentification par clé, port forwarding, bastion)

5.7. Planification de tâches avec `cron` et les timers `systemd`

5.8. Journaux système avec `journalctl`, `rsyslog` et rotation avec `logrotate`

5.9. Pare-feu Linux : fonctionnement de Netfilter, `ufw` et `nftables`

5.10. Stratégies de sauvegarde système (`rsync`, `tar`, `borg`/`restic`) et tests de restauration

5.11. Durcissement d'un serveur Linux (mises à jour automatiques, Fail2ban, moindre privilège, bases AppArmor/SELinux)

5.12. Méthodologie de diagnostic et dépannage sur un serveur Linux (méthode USE, analyse d'incidents)

### Chapitre 6 : Réseaux informatiques

6.1. Fondamentaux des réseaux : commutation, routage et encapsulation

6.2. Modèles OSI et TCP/IP : rôle concret de chaque couche

6.3. Adressage IPv4 et IPv6 (adresses publiques, privées RFC 1918, loopback, link-local)

6.4. Masques de sous-réseau, notation CIDR et calculs de subnetting

6.5. Couche liaison : Ethernet, adresses MAC, ARP et VLAN

6.6. Couche transport : TCP (handshake, contrôle de flux/congestion, états) vs UDP et ports réseau

6.7. Routage IP, tables de routage, passerelles et introduction à BGP

6.8. DNS en profondeur : résolution récursive, enregistrements (`A`, `AAAA`, `CNAME`, `MX`, `TXT`, `SRV`, `NS`), TTL et propagation

6.9. DHCP et attribution dynamique d'adresses

6.10. HTTP/1.1, HTTP/2, HTTP/3 (QUIC) : requêtes, réponses, en-têtes, codes de statut et méthodes

6.11. Cryptographie de transport : TLS, PKI, certificats X.509, autorités de certification et mTLS

6.12. NAT (SNAT/DNAT), pare-feu à états (*stateful*) et filtrage de paquets

6.13. VPN (WireGuard, IPsec), proxy direct et reverse proxy

6.14. Load balancing L4 (TCP) et L7 (HTTP), algorithmes de répartition et health checks

6.15. Diagnostic réseau en pratique : `ip`, `ss`, `ping`, `traceroute`/`mtr`, `dig`, `curl`, `nc` et capture `tcpdump`

### Chapitre 7 : Serveurs Web et bases de données en exploitation

7.1. Fonctionnement interne d'un serveur Web (modèle événementiel vs multi-processus/threads)

7.2. Installation et configuration de Nginx : blocs `server`, `location`, fichiers statiques et compression

7.3. Nginx en reverse proxy, load balancer, gestion des timeouts et des en-têtes (`X-Forwarded-*`)

7.4. Automatisation HTTPS avec Let's Encrypt, protocole ACME (`certbot` / Caddy) et renouvellement

7.5. Bases des API REST et manipulation des formats d'échange (JSON, YAML, TOML)

7.6. Exploitation d'une base relationnelle : architecture de PostgreSQL, utilisateurs, rôles et connexions

7.7. Sauvegarde et restauration PostgreSQL : sauvegardes logiques (`pg_dump`), physiques et PITR (WAL)

7.8. Bases clé-valeur et cache en exploitation : Redis (persistance RDB/AOF, éviction, sécurité)

7.9. Connexions applicatives aux bases de données : pooling de connexions, TLS, variables d'environnement et diagnostic de lenteurs

## PARTIE 3 — SCRIPTING, AUTOMATISATION ET VERSIONING

### Chapitre 8 : Bash et Shell Scripting

8.1. Fonctionnement du shell, shebang (`#!/usr/bin/env bash`), permissions d'exécution et sous-shells

8.2. Variables, guillemets simples vs doubles, expansion de paramètres et substitution de commandes

8.3. Structures conditionnelles (`if`, `[[ ... ]]`, `case`) et codes de retour (`$?`)

8.4. Boucles (`for`, `while`, `until`) et lecture fiable de fichiers ligne par ligne (`IFS= read -r`)

8.5. Fonctions, variables locales (`local`), arguments positionnels (`$1`, `$@`) et parsing d'options (`getopts`)

8.6. Expressions régulières (BRE/ERE) appliquées aux logs et configurations

8.7. Traitement de texte et de données en ligne de commande : `grep`, `sed`, `awk`, `cut`, `xargs` et `jq`

8.8. Scripting défensif : `set -euo pipefail`, gestion de signaux avec `trap` et nettoyage de fichiers temporaires

8.9. Qualité et test des scripts : analyse statique avec `shellcheck`, formatage avec `shfmt` et tests avec `bats`

8.10. Écriture de scripts opérationnels : sauvegardes automatisées, vérifications de santé et audit système

### Chapitre 9 : Python (et notions de Go) pour l'automatisation DevOps

9.1. Quand choisir Bash, Python ou Go pour l'automatisation et l'outillage DevOps

9.2. Rappels essentiels Python orientés Ops : structures de données, fonctions, exceptions et environnements virtuels (`venv` / `uv`)

9.3. Manipulation de fichiers, chemins (`pathlib`) et exécution sécurisée de commandes système (`subprocess`)

9.4. Lecture, validation et génération de fichiers JSON, YAML et TOML en Python

9.5. Interaction avec des API REST et webhooks (`requests` / `httpx`, retries, timeouts, authentification)

9.6. Automatisation Cloud via SDK (ex. `boto3` pour AWS ou SDK GCP/Azure)

9.7. Création d'outils CLI propres (`argparse` / `typer` / `click`), logging structuré et codes de sortie

9.8. Tester ses scripts d'automatisation avec `pytest` et mocks

9.9. Aperçu de Go dans l'écosystème DevOps (pourquoi Docker, Kubernetes, Terraform et Prometheus sont écrits en Go)

### Chapitre 10 : Git et gestion du code source

10.1. Modèle interne de Git : blobs, trees, commits, références (`HEAD`, branches, tags) et les trois zones

10.2. Initialisation, configuration, `.gitignore` et commandes quotidiennes (`status`, `add`, `commit`, `diff`, `log`)

10.3. Branches, fusions (`merge` fast-forward vs 3-way) et résolution méthodique de conflits

10.4. Réécriture et navigation d'historique : `rebase`, `rebase -i`, `cherry-pick`, `stash`, `reset`, `revert` et `bisect`

10.5. Collaboration sur GitHub et GitLab : remotes, Pull Requests / Merge Requests, revues de code et protections de branches

10.6. Stratégies de branches : Trunk-Based Development vs GitFlow vs GitHub Flow (compromis pour le CI/CD)

10.7. Tags, versionnement sémantique (SemVer), Conventional Commits et génération de changelogs

10.8. Hooks Git et `pre-commit` (linting, formatage, détection de secrets avant commit)

10.9. Sécurisation des dépôts : signature de commits (SSH/GPG), scan de secrets, CODEOWNERS et gestion d'accès

## PARTIE 4 — INTÉGRATION ET LIVRAISON CONTINUES (CI/CD)

### Chapitre 11 : Fondamentaux du cycle logiciel, tests et CI/CD

11.1. Architecture d'une application moderne : frontend, backend, API, workers, cache et base de données

11.2. Gestion des dépendances, lockfiles, reproductibilité des builds et gestion des artefacts

11.3. Pyramide des tests en CI/CD : tests unitaires, d'intégration, de contrat, E2E et de performance

11.4. Anatomie d'un pipeline CI/CD : déclencheurs, étapes (*stages*), jobs, parallélisme et agents (*runners*)

11.5. Gestion des environnements (Dev, Test, Staging, Production) et parité entre environnements

11.6. Quality Gates : linting, analyse statique, couverture de code et contrôles de sécurité bloquants

11.7. Gestion des variables, des secrets et des identités fédérées (OIDC) dans les pipelines

11.8. Promotion d'artefacts immuables (« build once, deploy anywhere ») et rollbacks rapides

11.9. Bonnes pratiques de conception et d'optimisation d'un pipeline (vitesse, déterminisme, feedback rapide)

### Chapitre 12 : Pipelines en pratique — GitHub Actions et GitLab CI/CD

12.1. Architecture de GitHub Actions : workflows, events, jobs, steps, actions et runners (hébergés vs self-hosted)

12.2. Syntaxe YAML avancée : matrices de build, conditions, expressions, `needs`, artefacts et caching

12.3. Workflows CI complets : linting, tests automatisés, build et vérification de dépendances

12.4. Construction et publication d'images Docker dans un registre (GHCR / Docker Hub) depuis CI

12.5. Déploiement continu avec environnements, approbations manuelles et authentification OIDC vers le Cloud

12.6. Réutilisation de pipelines : Composite Actions et Reusable Workflows

12.7. GitLab CI/CD : `.gitlab-ci.yml`, stages, runners, DAG (`needs`), environnements et Review Apps

12.8. Aperçu de Jenkins : architecture contrôleur/agents, `Jenkinsfile` déclaratif et cas d'usage en entreprise

12.9. Sécurisation des pipelines CI/CD : pinning par SHA, moindre privilège (`permissions`), protection contre l'injection de scripts

## PARTIE 5 — VIRTUALISATION ET CONTENEURISATION

### Chapitre 13 : Virtualisation et fondamentaux des conteneurs

13.1. Virtualisation matérielle et hyperviseurs Type 1 (KVM, ESXi) vs Type 2

13.2. Sous le capot des conteneurs Linux : `namespaces` (PID, NET, MNT, UTS, IPC, USER)

13.3. Isolation et limitation de ressources : `cgroups` v2 (CPU, mémoire, PIDs, I/O)

13.4. Systèmes de fichiers en couches : UnionFS et OverlayFS

13.5. Standards OCI (Open Container Initiative) et runtimes (`containerd`, `runc`, Podman)

13.6. Conteneurs vs machines virtuelles : sécurité, performances, portabilité et cas d'usage

### Chapitre 14 : Docker en pratique et en production

14.1. Architecture de Docker : client CLI, daemon `dockerd`, `containerd`, images, conteneurs et registres

14.2. Cycle de vie des conteneurs et commandes Docker CLI essentielles

14.3. Écriture de `Dockerfile` propres : instructions, cache de couches et `.dockerignore`

14.4. *Multi-stage builds* : réduire drastiquement la taille et la surface d'attaque des images

14.5. Persistance des données : volumes nommés, *bind mounts* et `tmpfs`

14.6. Réseaux Docker : `bridge`, `host`, `none`, DNS interne et isolation inter-conteneurs

14.7. Configuration à l'exécution : variables d'environnement, fichiers de config et gestion des signaux (PID 1, arrêt gracieux)

14.8. Docker Compose : orchestration locale multi-services, dépendances, `healthcheck`, profils et overrides

14.9. Registres d'images (Docker Hub, GHCR, registres privés), tagging immuable et digests SHA256

14.10. Sécurité et optimisation des images : images minimales (Alpine, Distroless, Scratch), utilisateur non-root, système de fichiers en lecture seule et `hadolint`

14.11. Diagnostic et dépannage des conteneurs (`docker logs`, `inspect`, `exec`, `stats`, OOMKilled, problèmes réseau)

## PARTIE 6 — CLOUD COMPUTING ET INFRASTRUCTURE AS CODE

### Chapitre 15 : Fondamentaux du Cloud Computing

15.1. Définition du Cloud Computing, caractéristiques essentielles et passage du CapEx à l'OpEx

15.2. Modèles de service : IaaS, PaaS, CaaS, FaaS (Serverless) et SaaS

15.3. Modèles de déploiement : Cloud public, privé, hybride et multi-cloud (compromis)

15.4. Infrastructure globale : régions, zones de disponibilité (AZ) et points de présence (Edge/CDN)

15.5. Haute disponibilité, tolérance aux pannes, élasticité et scalabilité (verticale vs horizontale)

15.6. Briques fondamentales Cloud : calcul (VM, conteneurs, serverless), stockage (objet, bloc, fichiers) et réseau (VPC)

15.7. Gestion des identités et des accès (IAM) : utilisateurs, rôles, politiques et fédération

15.8. Modèle de responsabilité partagée en sécurité et conformité

15.9. Panorama comparatif des grands fournisseurs : AWS, Google Cloud (GCP) et Microsoft Azure

15.10. Modèles de tarification Cloud et principes de maîtrise des coûts dès la conception

### Chapitre 16 : Maîtrise d'un fournisseur Cloud en pratique (AWS / GCP / Azure)

16.1. Création et sécurisation initiale d'un compte Cloud (compte racine, MFA, organisations/projets, alertes budgétaires)

16.2. IAM en pratique : principes de moindre privilège, rôles temporaires, comptes de service et CLI Cloud

16.3. Réseau Cloud : VPC/VNet, sous-réseaux publics et privés, tables de routage, Internet Gateway et NAT Gateway

16.4. Sécurité périmétrique Cloud : Security Groups, NACL, pare-feu managés et accès privé (bastion / SSM / IAP)

16.5. Calcul : machines virtuelles Cloud, images (AMI), `cloud-init` / user-data et groupes d'autoscaling

16.6. Stockage objet (S3 / GCS / Blob) : chiffrement, versioning, politiques de cycle de vie et accès privé

16.7. Stockage bloc et systèmes de fichiers réseau managés (EBS, EFS / Persistent Disk, Filestore)

16.8. DNS managé, certificats TLS managés, CDN et Load Balancers Cloud

16.9. Bases de données managées (RDS / Cloud SQL) : multi-AZ, réplicas de lecture, sauvegardes et fenêtres de maintenance

16.10. Services de conteneurs managés et Serverless (ECS/Cloud Run, Lambda/Cloud Functions)

16.11. Monitoring, logs d'audit (CloudTrail / Cloud Audit Logs) et alertes natifs du fournisseur Cloud

16.12. Déploiement, vérification et nettoyage complet d'une architecture Cloud de bout en bout

### Chapitre 17 : Infrastructure as Code avec Terraform et OpenTofu

17.1. Principes de l'Infrastructure as Code : reproductibilité, revue de code et approche déclarative vs impérative

17.2. Terraform et OpenTofu : architecture, écosystème et licences

17.3. Syntaxe HCL : providers, resources, data sources, variables, locals et outputs

17.4. Cycle de vie et graphe de dépendances : `init`, `fmt`, `validate`, `plan`, `apply` et `destroy`

17.5. Méta-arguments essentiels : `count`, `for_each`, `depends_on`, `lifecycle` et blocs `dynamic`

17.6. Gestion du State : rôle du fichier `tfstate`, données sensibles et risques d'un state local

17.7. Remote State et verrouillage (*state locking*) dans le stockage Cloud

17.8. Conception et versionnement de modules réutilisables et composables

17.9. Structuration multi-environnements (répertoires par environnement vs workspaces, aperçu Terragrunt)

17.10. Gestion du *drift* (dérive d'infrastructure), `import`, `moved` et refactorisation sans destruction

17.11. Validation, sécurité et tests IaC : `tflint`, `checkov`/`trivy config`, `terraform test` et pipelines CI/CD IaC

17.12. Bonnes pratiques et pièges classiques de l'IaC en équipe

### Chapitre 18 : Gestion de configuration avec Ansible et images immutables

18.1. Provisionnement d'infrastructure vs gestion de configuration vs infrastructure immutable

18.2. Architecture d'Ansible : fonctionnement sans agent via SSH, idempotence et *facts*

18.3. Inventaires statiques et dynamiques, groupes et variables d'hôtes/groupes

18.4. Commandes ad-hoc et modules essentiels (`apt`/`dnf`, `copy`, `template`, `service`, `user`, `lineinfile`)

18.5. Playbooks YAML : tâches, handlers, conditions (`when`), boucles (`loop`) et tags

18.6. Templates Jinja2 pour générer des fichiers de configuration dynamiques

18.7. Organisation modulaire avec Roles et Collections (Ansible Galaxy)

18.8. Chiffrement des secrets avec Ansible Vault

18.9. Couplage Terraform/OpenTofu + Ansible dans un workflow complet

18.10. Validation et tests Ansible : `ansible-lint`, mode `--check`/`--diff` et Molecule

18.11. Introduction à Packer et à l'infrastructure immutable (*golden images*)

## PARTIE 7 — ORCHESTRATION AVEC KUBERNETES ET GITOPS

### Chapitre 19 : Kubernetes — Fondamentaux

19.1. Pourquoi orchestrer des conteneurs : limites de Docker seul et principes de réconciliation déclarative

19.2. Architecture Kubernetes : Control Plane (`kube-apiserver`, `etcd`, `kube-scheduler`, `kube-controller-manager`) et Worker Nodes (`kubelet`, `kube-proxy`, runtime CRI)

19.3. Déploiement d'un cluster Kubernetes local reproductible (`kind`, `k3d` ou `minikube`) et gestion de `kubeconfig`

19.4. Maîtrise de `kubectl` : approche impérative vs déclarative, sélecteurs, `explain`, `describe` et `logs`

19.5. Pods : anatomie, partage réseau/stockage, init containers et sidecars

19.6. ReplicaSets et Deployments : mise à l'échelle, *Rolling Updates* et *Rollbacks*

19.7. Labels, Annotations et Selectors : organiser et relier les objets Kubernetes

19.8. Namespaces et isolation logique des ressources

19.9. Services Kubernetes (`ClusterIP`, `NodePort`, `LoadBalancer`, `ExternalName`) et DNS interne (CoreDNS)

19.10. Gestion de la configuration et des secrets : `ConfigMaps` et `Secrets` (limites de base)

19.11. Stockage dans Kubernetes : Volumes, `PersistentVolumes` (PV) et `PersistentVolumeClaims` (PVC)

19.12. Diagnostic et dépannage Kubernetes : `Pending`, `ImagePullBackOff`, `CrashLoopBackOff`, `OOMKilled` et événements

### Chapitre 20 : Kubernetes — Exploitation avancée et production

20.1. Workloads spécialisés : `StatefulSets` (applications à état), `DaemonSets`, `Jobs` et `CronJobs`

20.2. Exposition HTTP/HTTPS : `Ingress`, Ingress Controllers (NGINX, Traefik) et **Gateway API**

20.3. Réseau Kubernetes en profondeur : modèle réseau, plugins CNI (Calico, Cilium) et `NetworkPolicies`

20.4. Gestion des ressources : `requests`, `limits`, classes QoS (`Guaranteed`, `Burstable`, `BestEffort`), `LimitRange` et `ResourceQuota`

20.5. Fiabilité des Pods : sondes `startupProbe`, `readinessProbe`, `livenessProbe`, arrêt gracieux (`preStop`) et `PodDisruptionBudget`

20.6. Autoscaling : Horizontal Pod Autoscaler (HPA), Vertical Pod Autoscaler (VPA), KEDA et Cluster Autoscaler / Karpenter

20.7. Stockage avancé : `StorageClasses`, provisionnement dynamique et interface CSI

20.8. Placement avancé (*Scheduling*) : `nodeSelector`, `affinity`/`anti-affinity`, `taints`/`tolerations` et `topologySpreadConstraints`

20.9. Contrôle d'accès et sécurité : `ServiceAccounts`, RBAC (`Role`, `ClusterRole`, `RoleBinding`) et *Pod Security Standards*

20.10. Sauvegarde, restauration (`etcd` snapshot, Velero) et stratégie de mise à jour d'un cluster

20.11. Kubernetes managé en production : EKS (AWS), GKE (GCP) et AKS (Azure)

### Chapitre 21 : Packaging applicatif (Helm, Kustomize) et GitOps

21.1. Problème du déploiement multi-environnements sur Kubernetes : manifests bruts vs outils de packaging

21.2. Helm : architecture, Charts, `Chart.yaml`, `values.yaml`, templates Go et gestion des releases

21.3. Création, validation (`helm lint`, `helm template`) et publication de Charts personnalisés

21.4. Kustomize : bases, overlays, patches stratégiques/JSON et comparaison Helm vs Kustomize

21.5. Principes du GitOps (OpenGitOps) : déclaratif, versionné, tiré (*pull*) et réconcilié en continu

21.6. Argo CD : architecture, `Application`, `ApplicationSet`, détection de drift, sync waves et rollbacks

21.7. Aperçu de Flux CD et comparaison avec Argo CD

21.8. Gestion sécurisée des secrets avec GitOps : External Secrets Operator (ESO), SOPS et Sealed Secrets

21.9. Structuration des dépôts GitOps (séparation dépôt applicatif / dépôt d'infrastructure, promotion entre environnements)

## PARTIE 8 — OBSERVABILITÉ, SÉCURITÉ (DEVSECOPS) ET FIABILITÉ (SRE)

### Chapitre 22 : Monitoring et observabilité

22.1. Monitoring traditionnel vs observabilité : répondre aux questions imprévues en production

22.2. Les trois piliers (métriques, logs, traces) et les méthodes d'analyse (Golden Signals, RED, USE)

22.3. Prometheus : modèle de données séries temporelles, scraping *pull*, types de métriques (Counter, Gauge, Histogram, Summary) et exporters

22.4. PromQL en pratique : `rate`, `irate`, agrégations, `histogram_quantile`, règles d'enregistrement et détection de saturation

22.5. Grafana : sources de données, conception de dashboards lisibles, variables et provisioning as code

22.6. Alertmanager : règles d'alerte basées sur les symptômes, groupement, routage, inhibition et lutte contre l'alert fatigue

22.7. Centralisation et recherche de logs : logs structurés JSON, Loki (LogQL) et aperçu Elasticsearch / OpenSearch

22.8. OpenTelemetry : standards, SDK d'instrumentation, propagation de contexte et OpenTelemetry Collector

22.9. Tracing distribué avec Tempo ou Jaeger et corrélation métriques-logs-traces

22.10. Observabilité de Docker et Kubernetes (`kube-state-metrics`, cAdvisor, `kube-prometheus-stack`)

### Chapitre 23 : Sécurité et DevSecOps

23.1. Fondamentaux de la sécurité : triade CIA, défense en profondeur, modèle de menace et *shift-left security*

23.2. Gestion des identités, authentification forte, fédération (OIDC/SAML) et principe du moindre privilège

23.3. Gestion automatisée des certificats TLS sur serveur et Kubernetes (`cert-manager`)

23.4. Sécurité applicative côté DevOps : OWASP Top 10, en-têtes HTTP, WAF et protection contre les dénis de service

23.5. Sécurité dans le CI/CD : SAST, DAST, SCA et détection de secrets (`gitleaks`, `trufflehog`)

23.6. Scan de vulnérabilités d'images, de dépendances et d'IaC avec Trivy (gestion des CVE et faux positifs)

23.7. Sécurité des conteneurs et de Kubernetes : durcissement du `securityContext`, isolation réseau, audit logs et détection runtime (Falco)

23.8. Gestion centralisée des secrets : HashiCorp Vault (architecture, moteurs de secrets, secrets dynamiques) et KMS/Secret Managers Cloud

23.9. Supply Chain Security : génération de SBOM, signature et vérification d'artefacts (Sigstore / Cosign) et cadre SLSA

23.10. Policy as Code : contrôle d'admission et garde-fous automatiques avec OPA/Gatekeeper et Kyverno

23.11. Audit, conformité continue et réponse aux incidents de sécurité

### Chapitre 24 : Site Reliability Engineering (SRE) et continuité d'activité

24.1. Principes du SRE : traiter l'exploitation comme un problème d'ingénierie logicielle

24.2. Définir et mesurer la fiabilité : SLI, SLO et SLA

24.3. Error Budgets : arbitrer objectivement entre nouvelles fonctionnalités et fiabilité

24.4. Gestion des incidents : rôles (Incident Commander), communication, mitigation, astreintes et escalade

24.5. Runbooks opérationnels et automatisation des diagnostics récurrents

24.6. Postmortems sans recherche de culpabilité (*blameless postmortems*) et suivi des actions correctives

24.7. Gestion de la capacité (*capacity planning*) et tests de charge/performance avec `k6`

24.8. Chaos Engineering : formulation d'hypothèses et injection contrôlée de pannes

24.9. Sauvegardes, Disaster Recovery (DR), définition et test des objectifs RPO et RTO

24.10. Identification et réduction systématique du *toil* par l'automatisation

## PARTIE 9 — ARCHITECTURE CLOUD NATIVE, LIVRAISON AVANCÉE, PLATFORM ENGINEERING ET FINOPS

### Chapitre 25 : Architecture Cloud Native et systèmes distribués

25.1. Les principes *Twelve-Factor App* et la conception d'applications Cloud Native

25.2. Architectures monolithiques, monolithes modulaires et microservices : critères de choix et pièges

25.3. Services *stateless* vs *stateful* et gestion de l'état distribué

25.4. Communication synchrone (HTTP/REST, gRPC) vs asynchrone (files de messages et événements)

25.5. Message Brokers et streaming : architecture et exploitation de RabbitMQ, Kafka et NATS

25.6. API Gateway, Service Discovery et gestion du trafic entrant

25.7. Service Mesh (Istio, Linkerd, Cilium Service Mesh) : mTLS automatique, routage fin, observabilité et coût de complexité

25.8. Patterns de résilience en production : timeouts, retries avec backoff/jitter, circuit breakers, bulkheads et rate limiting

25.9. Stratégies de mise en cache distribué et optimisation de latence

25.10. Conception d'architectures hautement disponibles (multi-AZ, actif-passif, actif-actif multi-région)

### Chapitre 26 : Stratégies de déploiement avancées et migrations sans coupure

26.1. Rolling Deployment : fonctionnement, réglages (`maxSurge`, `maxUnavailable`) et limites

26.2. Blue-Green Deployment : bascule instantanée, coût et gestion de l'état

26.3. Canary Deployment et Progressive Delivery (Argo Rollouts, analyse métrique automatisée)

26.4. Feature Flags : découpler le déploiement technique de l'activation fonctionnelle

26.5. Déploiements *Zero-Downtime* : arrêt gracieux, drainage de connexions et compatibilité ascendante

26.6. Migrations de schémas de bases de données sans coupure (pattern *Expand and Contract*)

26.7. Tests automatisés post-déploiement (smoke tests, monitoring synthétique) et rollbacks automatiques

### Chapitre 27 : Platform Engineering, FinOps et évolutions du DevOps

27.1. Platform Engineering : problème résolu, différences avec DevOps/SRE et approche « plateforme en tant que produit »

27.2. Internal Developer Platforms (IDP), Developer Experience (DevEx) et infrastructure en libre-service (*Self-Service*)

27.3. Golden Paths, templates d'applications et portails développeurs (Backstage)

27.4. Extension de Kubernetes : Custom Resource Definitions (CRD), Operators et Crossplane

27.5. FinOps : compréhension de la facturation Cloud, tagging, allocation des coûts (*showback*/*chargeback*)

27.6. Optimisation concrète des coûts : rightsizing, instances Spot/Preemptible, Savings Plans, stockage et egress réseau

27.7. Optimisation des coûts Kubernetes (requests vs usage réel, autoscaling, bin-packing) et bases du GreenOps

27.8. Ouverture : MLOps et LLMOps (particularités des workloads GPU, données et modèles en production)

## PARTIE 10 — PROJETS PRATIQUES ET PORTFOLIO

### Chapitre 28 : Projets Linux, réseaux et automatisation

28.1. Provisionnement et durcissement complet d'un serveur Linux (utilisateurs, SSH, pare-feu, `systemd`, `journalctl`)

28.2. Déploiement d'un reverse proxy Nginx multi-services avec DNS local/public et HTTPS automatisé

28.3. Suite de scripts Bash et Python de sauvegarde chiffrée, vérification d'intégrité et surveillance avec alertes

### Chapitre 29 : Projets Conteneurisation et CI/CD

29.1. Conteneurisation multi-stage durcie d'une application Web + base de données + cache avec Docker Compose

29.2. Pipeline CI/CD complet GitHub Actions (linting, tests, scan Trivy, build/push GHCR, déploiement automatisé)

29.3. Mise en place d'un pipeline avec environnements Staging/Production, approbations et rollback

### Chapitre 30 : Projets Cloud, IaC et gestion de configuration

30.1. Infrastructure Cloud complète en Terraform/OpenTofu (VPC, sous-réseaux publics/privés, load balancer, compute, DB managée) avec Remote State et modules

30.2. Configuration automatisée et idempotente de serveurs avec Ansible (rôles, templates Jinja2, Vault)

30.3. Séparation propre d'environnements Dev et Production avec détection de drift et contrôles CI IaC

### Chapitre 31 : Projets Kubernetes, GitOps, Observabilité et SRE

31.1. Déploiement d'une application multi-services sur Kubernetes avec Helm/Kustomize, probes, HPA et NetworkPolicies

31.2. Mise en place d'une chaîne GitOps complète avec Argo CD et gestion sécurisée des secrets

31.3. Déploiement d'une stack d'observabilité (Prometheus, Grafana, Alertmanager, Loki, OpenTelemetry) et création de dashboards SLO

31.4. Exercice SRE complet : simulation de panne en production, diagnostic via runbook, restauration de sauvegarde et rédaction d'un postmortem

### Chapitre 32 : Projet final — Plateforme DevOps de bout en bout

32.1. Définition du besoin, des SLO/SLA, du budget et des contraintes de sécurité

32.2. Conception de l'architecture technique et rédaction des ADR initiaux

32.3. Application Web multi-services conteneurisée (Docker multi-stage durci)

32.4. Provisionnement de l'infrastructure Cloud modulaire avec Terraform/OpenTofu et remote state

32.5. Déploiement d'un cluster Kubernetes sécurisé (RBAC, NetworkPolicies, TLS automatisé, secrets gérés)

32.6. Packaging Helm/Kustomize et chaîne CI/CD + GitOps complète (GitHub Actions + Argo CD + scans Trivy/SBOM)

32.7. Observabilité complète (métriques Prometheus, dashboards Grafana, alertes, logs Loki, traces OpenTelemetry)

32.8. Validation de résilience : tests de charge `k6`, déploiement Canary/Rolling zero-downtime, test de rollback et test de restauration

32.9. Analyse FinOps, durcissement sécurité final et nettoyage maîtrisé des ressources

32.10. Documentation d'exploitation complète (architecture, README, runbooks) et soutenance technique

## PARTIE 11 — PROFESSIONNALISATION, CERTIFICATIONS ET CARRIÈRE DEVOPS

### Chapitre 33 : Méthodes de travail professionnelles en équipe

33.1. Collaboration Dev-Ops, gestion du travail (tickets, priorisation) et gestion des changements en production

33.2. Revue de code d'infrastructure (Terraform, Kubernetes, Dockerfiles, pipelines CI/CD)

33.3. Documentation technique d'ingénieur : README, schémas d'architecture, Architecture Decision Records (ADR) et runbooks

33.4. Communication technique claire en situation d'incident et avec des interlocuteurs non techniques

33.5. Anglais technique et veille technologique raisonnée en DevOps / Cloud Native

### Chapitre 34 : Certifications, portfolio et préparation aux entretiens

34.1. Choisir ses certifications selon son objectif : Linux (LFCS), Cloud (AWS/GCP/Azure), IaC (Terraform Associate) et Kubernetes (KCNA, CKA, CKAD, CKS)

34.2. Construire un portfolio GitHub DevOps crédible, reproductible et bien documenté

34.3. CV, profil LinkedIn et valorisation de projets techniques et contributions Open Source

34.4. Entretiens techniques : dépannage Linux et réseau en direct (*live troubleshooting*)

34.5. Entretiens techniques : scénarios Docker, CI/CD, Terraform et Kubernetes

34.6. Entretiens de conception d'architecture (*Infrastructure System Design*) et défense des compromis

34.7. Trajectoires d'évolution : DevOps Junior → Confirmé → Senior, SRE, Cloud Architect ou Platform Engineer
