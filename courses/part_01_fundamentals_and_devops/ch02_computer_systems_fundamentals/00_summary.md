# Synthèse — Chapitre 2 : Fondamentaux des systèmes informatiques

> **Rattachement au programme**
> - **Partie 1** : Fondamentaux de l'informatique et du DevOps
> - **Chapitre 2** : Fondamentaux des systèmes informatiques (points `2.1` à `2.8`)

---

## Vue d'ensemble du chapitre

Ce chapitre pose le socle matériel, système, stockage, réseau et distribué sur lequel reposent toute l'administration Linux, la conteneurisation, le Cloud et Kubernetes. Chaque panne de production — latence élevée, saturation disque, arrêt brutal d'un service, connexion refusée, évasion de conteneur ou tempête de retries — s'explique directement par l'un des mécanismes étudiés ici.

## Plan des fiches et laboratoires

| Point | Sujet | Fiche de cours | Exercice associé |
| :---: | :--- | :--- | :--- |
| `2.1` | Architecture d'un ordinateur : CPU, RAM, cache, bus et stockage | [course.md](./01_computer_architecture/course.md) | Commandes d'inspection matériel (`lscpu`/`free`/`lsblk` vs `sysctl`/`vm_stat`) |
| `2.2` | Fonctionnement d'un OS : *kernel space* et *user space* | [course.md](./02_operating_system_kernel_and_user_space/course.md) | Inspection syscalls et ratios `user`/`sys` (`strace`, `vmstat`, `/usr/bin/time`) |
| `2.3` | Processus, threads, ordonnancement, signaux et services | [course.md](./03_processes_threads_scheduling_signals/course.md) | [`graceful_shutdown.py`](./03_processes_threads_scheduling_signals/exercises/graceful_shutdown.py) (PID/PPID, `SIGTERM`/`SIGINT`) |
| `2.4` | Stockage, blocs, inodes et systèmes de fichiers | [course.md](./04_storage_blocks_inodes_filesystems/course.md) | [`inspect_inodes.sh`](./04_storage_blocks_inodes_filesystems/exercises/inspect_inodes.sh) (inodes, hard link vs symlink) |
| `2.5` | Différences techniques entre Linux, macOS et Windows | [course.md](./05_linux_macos_windows_differences/course.md) | Diagnostics multi-OS (GNU/BSD, casse FS, `CRLF`/`LF`, WSL2/VM) |
| `2.6` | Architecture client-serveur, sockets et flux réseau | [course.md](./06_client_server_sockets_network_flows/course.md) | [`tcp_echo_demo.py`](./06_client_server_sockets_network_flows/exercises/tcp_echo_demo.py) (serveur/client TCP loopback) |
| `2.7` | Machines physiques, machines virtuelles et conteneurs | [course.md](./07_bare_metal_vms_and_containers/course.md) | Inspection virtualisation, namespaces et cgroups (`/proc/$$/ns`, `unshare`) |
| `2.8` | Architectures distribuées et modes de défaillance | [course.md](./08_distributed_systems_and_failure_modes/course.md) | [`retry_backoff_demo.py`](./08_distributed_systems_and_failure_modes/exercises/retry_backoff_demo.py) (timeout, retries, full jitter, idempotence) |

---

## Repères transversaux à maîtriser

- **Hiérarchie de latence** : registres/caches (ns) ≪ RAM (~100 ns) ≪ SSD NVMe (µs) ≪ HDD / réseau LAN-WAN (ms).
- **Frontière matérielle OS** : le CPU isole le noyau (`Ring 0`/`EL1`) de l'espace utilisateur (`Ring 3`/`EL0`) ; la MMU isole les mémoires virtuelles ; tout accès aux ressources passe par les appels système (`syscalls`).
- **Cycle de vie des services** : privilégier `SIGTERM` (arrêt gracieux) sur `SIGKILL` ; surveiller les états `R`, `D` (E/S bloquées) et `Z` (zombies) ainsi que le rôle du PID 1.
- **Stockage POSIX** : distinguer blocs (`df -h`) et inodes (`df -i`) ; l'espace d'un fichier supprimé n'est libéré qu'une fois `link_count == 0` **et** `open_fds == 0`.
- **Portabilité poste → production** : anticiper les écarts entre macOS (XNU/BSD/APFS insensible à la casse), Windows (NT/NTFS/`CRLF`/WSL2) et Linux (ELF/GNU/`ext4`-`XFS` sensible à la casse/`LF`).
- **Réseau TCP** : identifier un flux par son quadruplet `(IP_src, port_src, IP_dst, port_dst)`, vérifier l'adresse de `bind()` (`127.0.0.1` vs `0.0.0.0`) et diagnostiquer `Connection refused` vs timeout vs `CLOSE_WAIT`.
- **Isolation** : VM = noyau invité dédié via hyperviseur matériel ; conteneur Linux = processus isolé sur noyau hôte partagé (`namespaces` + `cgroups` + `OverlayFS` + `seccomp`/capabilities).
- **Résilience distribuée** : un timeout est ambigu ; combiner timeouts explicites, retries bornés, backoff exponentiel + jitter, idempotence et quorums impairs (`3`, `5`).

---

## Checklist de validation avant le Chapitre 3

Avant de passer au **Chapitre 3 : Environnement de travail et laboratoire DevOps local**, vérifiez que vous êtes capable de :

- [ ] Expliquer la différence entre `MemFree` et `MemAvailable` sous Linux et relever CPU/RAM/stockage sur votre machine.
- [ ] Expliquer ce qu'est un appel système et pourquoi un `%sys` élevé oriente le diagnostic différemment d'un `%usr` élevé.
- [ ] Exécuter [`graceful_shutdown.py`](./03_processes_threads_scheduling_signals/exercises/graceful_shutdown.py), lui envoyer `SIGTERM` et expliquer la différence de comportement avec `SIGKILL`.
- [ ] Exécuter [`inspect_inodes.sh`](./04_storage_blocks_inodes_filesystems/exercises/inspect_inodes.sh) et expliquer pourquoi un lien dur survit à `rm` alors qu'un lien symbolique devient cassé.
- [ ] Citer au moins trois différences concrètes entre macOS/Windows et Linux pouvant casser un script ou un conteneur (GNU/BSD, fins de ligne, casse FS, noyau Linux pour conteneurs).
- [ ] Exécuter [`tcp_echo_demo.py`](./06_client_server_sockets_network_flows/exercises/tcp_echo_demo.py), lire le quadruplet TCP affiché et expliquer la différence entre `bind("127.0.0.1", ...)` et `bind("0.0.0.0", ...)`.
- [ ] Distinguer précisément l'isolation d'une VM (hyperviseur + noyau dédié) et celle d'un conteneur Linux (`namespaces` + `cgroups` sur noyau partagé).
- [ ] Exécuter [`retry_backoff_demo.py`](./08_distributed_systems_and_failure_modes/exercises/retry_backoff_demo.py) et justifier pourquoi backoff + jitter + clé d'idempotence sont requis ensemble.
