# 3.7. Organisation d'un laboratoire DevOps local reproductible et gestion de la documentation

> **Rattachement :** Partie 1 — Fondamentaux de l'informatique et du DevOps · Chapitre 3 — Environnement de travail et laboratoire DevOps local · Point `3.7` (`sources/table_of_contents.md`)

---

## 1. Intuition

En début d'apprentissage DevOps, un laboratoire local dégénère rapidement en machine configurée manuellement et non reproductible (appelée *snowflake server* dans la littérature DevOps) : des paquets installés à la main sans trace, des fichiers éparpillés sur le bureau, des VM oubliées qui consomment 30 Go de disque et des manipulations réussies une fois mais impossibles à reproduire deux semaines plus tard.

En production, ce même comportement produit deux défaillances critiques :
1. **Impossibilité de reconstruire un environnement après incident** : si personne ne sait exactement quels paquets, versions et paramètres ont été appliqués, la reprise après sinistre devient lente et aléatoire.
2. **Perte de connaissance opérationnelle** : sans documentation technique structurée (procédures d'exécution, justification des choix d'architecture, analyse des pannes), chaque incident répète les mêmes heures de diagnostic.

Appliquer dès le laboratoire local les principes de **reproductibilité déclarative**, d'**idempotence**, de **nettoyage systématique** et de **documentation d'ingénierie** transforme votre environnement d'apprentissage en véritable entraînement aux standards de production.

---

## 2. Explication structurée

### 2.1. Principes d'un laboratoire local reproductible

Un laboratoire DevOps bien conçu respecte quatre propriétés mesurables :
1. **Déclaratif et versionné** : toute configuration (définition de VM Lima/cloud-init, `devcontainer.json`, `Dockerfile`, `compose.yaml`, scripts de bootstrap) est enregistrée en texte brut dans un dépôt Git, jamais conservée uniquement dans l'état interne d'une VM.
2. **Versions épinglées** : spécifier explicitement les versions d'images et d'outils (`ubuntu:24.04`, `debian:12`, `python 3.12`) au lieu de `:latest` afin que le laboratoire produise le même résultat aujourd'hui et dans six mois.
3. **Idempotent et destructible** : un script ou un provisionnement doit pouvoir être relancé plusieurs fois sans casser l'état existant, et une VM de test doit pouvoir être supprimée puis recréée proprement en quelques minutes.
4. **Nettoyage systématique (*teardown*)** : chaque exercice prévoit sa commande d'arrêt et de suppression des ressources locales (VM, conteneurs, volumes, réseaux) — discipline directement transposable aux ressources cloud facturées à l'heure.

### 2.2. Arborescence recommandée pour un espace de laboratoire

Séparer clairement le dépôt de formation/documentation des espaces d'expérimentation jetables :

```text
~/devops-lab/
├── README.md                 # Prérequis, commandes d'initialisation et de nettoyage
├── scripts/
│   └── check_devops_env.sh   # Script de diagnostic lecture seule de l'environnement hôte
├── vms/
│   └── ubuntu-base.yaml      # Définition déclarative de VM (ex. template Lima / cloud-init)
├── labs/
│   ├── 01-linux-systemd/     # 1 dossier autonome par expérimentation (README + configs)
│   └── 02-networking-dns/
└── docs/
    ├── adr/                  # Architecture Decision Records (choix techniques datés)
    ├── runbooks/             # Procédures opérationnelles de diagnostic et de reprise
    └── postmortems/          # Analyses d'incidents / pannes de labo sans blâme
```

### 2.3. Les quatre artefacts de documentation d'un ingénieur DevOps

Chaque document a un objectif précis, une audience et un format court :

| Document | Question à laquelle il répond | Contenu minimal attendu |
| :--- | :--- | :--- |
| **README exécutable** | *Comment démarrer, tester et nettoyer ce labo/projet ?* | Prérequis avec versions, commandes copier-collables vérifiées, variables requises, procédure de teardown |
| **Runbook** | *Comment diagnostiquer et résoudre une panne précise à 3h du matin ?* | Symptômes/alertes, commandes de vérification en lecture seule, actions correctives réversibles, critères de retour à la normale |
| **ADR** (*Architecture Decision Record*) | *Pourquoi a-t-on choisi la solution A plutôt que B à cette date ?* | Statut (`Proposé`/`Accepté`/`Remplacé`), Contexte, Décision, Alternatives écartées et Conséquences/Compromis |
| **Postmortem (sans blâme)** | *Pourquoi la défaillance s'est-elle produite et quel garde-fou système ajouter ?* | Chronologie factuelle, impact, causes racines techniques (processus/outillage, pas faute individuelle), actions correctives suivies |

### 2.4. Diagnostic automatisé de l'environnement hôte

Plutôt que de vérifier manuellement une dizaine d'outils sur chaque machine, un script de diagnostic en **lecture seule** (écrit en Bash strict `set -euo pipefail`) fournit un inventaire immédiat de l'OS, de l'architecture CPU, des ressources disponibles et des versions d'outils installés.

Le script [`exercises/check_devops_env.sh`](./exercises/check_devops_env.sh) implémente cette vérification de façon portable entre **macOS** et **Linux**, sans modifier aucun fichier ni état système.

---

## 3. Pratique / Laboratoire

> **Systèmes cibles :** macOS (Apple Silicon / Intel) ou Linux (Ubuntu/Debian/WSL2).
> **Sécurité :** le script `check_devops_env.sh` est strictement en **lecture seule** ; il n'installe aucun paquet, ne modifie aucun fichier et n'affiche aucun secret.

### 3.1. Exécuter le script de diagnostic d'environnement

```bash
# Depuis le répertoire ch03_devops_work_environment_and_lab/07_reproducible_local_lab_and_docs/
./exercises/check_devops_env.sh
```

Ce script inspecte successivement :
1. **Plateforme hôte** : OS (`Darwin`/`Linux`), architecture (`arm64`/`x86_64`), distribution Linux si applicable, nombre de cœurs CPU, RAM totale et espace disque libre sur `$HOME`.
2. **Outils de base (Partie 1–3)** : `git`, `ssh`, `curl`, `python3`, `tmux`, `jq`.
3. **Virtualisation et conteneurs** : `docker`, `podman`, `limactl`, `multipass`, `colima`, `orbctl`, `VBoxManage`.
4. **Édition et qualité de code** : `code` (VS Code CLI), `shellcheck`.
5. **Hygiène de configuration (sans exposer de secrets)** : présence de `user.name`/`user.email` dans Git et permissions octales de `~/.ssh` si le répertoire existe.

### 3.2. Modèle minimal d'ADR (Architecture Decision Record)

Exemple concret d'ADR à conserver dans `docs/adr/0001-local-linux-vm-runtime.md` :

```markdown
# ADR-0001 : Choix de l'hyperviseur local pour le laboratoire DevOps

- **Date :** 2026-01-15
- **Statut :** Accepté

## Contexte
Le poste de travail tourne sous macOS Apple Silicon (ARM64) avec 16 Go de RAM.
Les Parties 2 à 7 nécessitent des VM Linux avec `systemd` natif et une création reproductible.

## Décision
Utiliser Lima (`limactl`) avec le backend Apple `Virtualization.framework` et des images Ubuntu 24.04 LTS `arm64`.

## Alternatives évaluées
- VirtualBox : support ARM64 insuffisant sur Apple Silicon.
- Docker seul : ne fournit pas de `systemd` complet pour les exercices d'administration système.

## Conséquences
- Démarrage rapide (< 30 s) et configuration versionnable en YAML.
- Les images testées doivent être disponibles en architecture `arm64`.
```

---

## 4. Pièges courants, sécurité et compromis

1. **Documentation qui dérive du réel (*stale docs*)** : un README dont les commandes ne fonctionnent plus fait perdre plus de temps que l'absence de README. Solution : tester ses propres commandes de README dans un environnement vierge et supprimer les procédures obsolètes plutôt que de les empiler.
2. **Stocker des fichiers de labo non nettoyés qui saturent le disque** : les images VM (`.qcow2`, `.img`), les images Docker inutilisées et les caches consomment rapidement des dizaines de gigaoctets. Planifier un nettoyage périodique (`limactl list`, `multipass list`, `docker system df`) et supprimer toute VM terminée.
3. **Exposer des données sensibles dans sa documentation ou ses scripts de diagnostic** : ne jamais copier dans un README, un ADR ou un dépôt Git des adresses IP internes réelles d'entreprise, des noms de clients, des clés privées ou la sortie brute de `env` / `ssh -vvv` contenant des jetons. Utiliser les plages RFC 5737 (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`) et le domaine `example.com` (RFC 2606).
4. **Sur-documenter des détails volatils** : éviter de recopier manuellement des pages de manuel entières ou des informations déjà lisibles directement dans le code/YAML. La documentation doit expliquer **le pourquoi** (ADR), **comment opérer/dépanner** (README, runbook) et **ce qu'on a appris d'une panne** (postmortem).

---

## 5. Vérification

### Questions de compréhension

1. Quelle est la différence d'objectif entre un **runbook** et un **ADR** (*Architecture Decision Record*) ?
2. Pourquoi la propriété d'**idempotence** est-elle essentielle dans un script d'initialisation de laboratoire ou d'infrastructure ?
3. Pourquoi le script `check_devops_env.sh` commence-t-il par `set -euo pipefail` et pourquoi faut-il gérer explicitement les codes de retour des outils optionnels absents lorsque `set -e` est actif ?

### Mini-exercice pratique

1. Exécutez `./exercises/check_devops_env.sh` sur votre machine et analysez la sortie.
2. Identifiez les outils manquants dont vous aurez besoin pour la Partie 2 (au minimum : `git`, `ssh`, `curl`, `tmux`, `python3` et un outil de VM Linux).
3. Rédigez un court fichier `ADR-0001` (15–25 lignes) documentant le choix d'environnement Linux local retenu pour votre propre machine (OS hôte, RAM disponible, hyperviseur choisi, alternatives écartées et contraintes acceptées).

---

## 6. À retenir

- Un laboratoire DevOps local doit être **versionné, déclaratif, reproductible et nettoyable** — jamais une VM modifiée manuellement sans trace.
- Automatiser les vérifications de prérequis avec un script **en lecture seule** (`set -euo pipefail`) évite les diagnostics répétitifs et les oublis.
- Adopter dès le début les quatre formats de documentation DevOps : **README exécutable**, **Runbook**, **ADR** et **Postmortem sans blâme**.
- Ne jamais publier de secrets, d'IP internes réelles ou d'identifiants dans les scripts ou la documentation (utiliser RFC 5737 et `example.com`).

---

## Références

- Michael Nygard, *Documenting Architecture Decisions* (format ADR original) : https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions
- *Site Reliability Engineering* & *The Site Reliability Workbook* (Google, `sre.google`) — chapitres sur les postmortems sans blâme (*Blameless Postmortems*) et les playbooks/runbooks : https://sre.google/books/
- RFC 2606 (*Reserved Top Level DNS Names* : `example.com`, `.test`, `.invalid`) et RFC 5737 (*IPv4 Address Blocks Reserved for Documentation*)
- Manuel GNU Bash (`set -euo pipefail`) : https://www.gnu.org/software/bash/manual/html_node/The-Set-Builtin.html
