#!/usr/bin/env python3
"""Démonstration de gestion de processus et d'arrêt gracieux (graceful shutdown).

Affiche le PID, le PPID, installe des gestionnaires pour SIGTERM et SIGINT,
simule un traitement en cours, puis termine proprement les opérations en attente
avant de libérer les ressources et de retourner le code de sortie 0.

Systèmes cibles : Linux et macOS (POSIX).
"""

from __future__ import annotations

import os
import signal
import sys
import time
from types import FrameType

shutdown_requested = False
received_signal_name: str | None = None


def handle_shutdown_signal(signum: int, _frame: FrameType | None) -> None:
    """Enregistre la demande d'arrêt sans interrompre brutalement le travail en cours."""
    global shutdown_requested, received_signal_name
    received_signal_name = signal.Signals(signum).name
    shutdown_requested = True
    print(
        f"[PID={os.getpid()}] Signal {received_signal_name} ({signum}) intercepté : "
        "passage en mode arrêt gracieux (plus aucune nouvelle tâche acceptée).",
        flush=True,
    )


def main() -> int:
    signal.signal(signal.SIGTERM, handle_shutdown_signal)
    signal.signal(signal.SIGINT, handle_shutdown_signal)

    pid = os.getpid()
    ppid = os.getppid()
    max_ticks = int(os.environ.get("MAX_TICKS", "60"))

    print(f"[PID={pid} | PPID={ppid}] Service démarré.", flush=True)
    print(
        f"[PID={pid}] Envoyer `kill -TERM {pid}` ou Ctrl+C (SIGINT) pour déclencher "
        "un arrêt gracieux.",
        flush=True,
    )

    job_id = 0
    while not shutdown_requested and job_id < max_ticks:
        job_id += 1
        print(
            f"[PID={pid}] Traitement de la requête #{job_id} en cours...",
            flush=True,
        )
        # Découpage en petits intervalles pour observer rapidement le drapeau d'arrêt
        # tout en terminant la requête courante avant de sortir.
        time.sleep(0.5)
        print(f"[PID={pid}] Requête #{job_id} terminée et validée.", flush=True)

    if shutdown_requested:
        print(
            f"[PID={pid}] Finalisation après {received_signal_name} : "
            "vidage des tampons et fermeture des connexions...",
            flush=True,
        )
        time.sleep(0.2)
        print(
            f"[PID={pid}] Arrêt gracieux terminé proprement (code de sortie 0).",
            flush=True,
        )
    else:
        print(
            f"[PID={pid}] Fin normale après {job_id} itérations (MAX_TICKS={max_ticks}).",
            flush=True,
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
