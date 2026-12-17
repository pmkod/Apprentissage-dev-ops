#!/usr/bin/env python3
"""Simulation d'un appel réseau instable avec timeout, retries bornés,
backoff exponentiel, jitter et clé d'idempotence.

Systèmes cibles : Linux et macOS (Python 3.9+).
"""

from __future__ import annotations

import random
import time
import uuid


class TransientNetworkError(Exception):
    """Erreur réseau transitoire (timeout ou 503 Service Unavailable)."""


class UnstableRemoteService:
    """Simule un service distant qui échoue transitoirement et déduplique par clé d'idempotence."""

    def __init__(self, fail_first_n: int = 2) -> None:
        self.fail_first_n = fail_first_n
        self.attempts = 0
        self.processed_keys: dict[str, str] = {}

    def call(self, idempotency_key: str, timeout_s: float) -> str:
        self.attempts += 1

        # Scénario 1 : le premier appel dépasse le timeout configuré côté client
        if self.attempts == 1 and self.fail_first_n >= 1:
            simulated_latency = timeout_s + 0.05
            time.sleep(timeout_s)
            raise TimeoutError(
                f"Délai expiré après {timeout_s:.2f}s (latence distante estimée > {simulated_latency:.2f}s)"
            )

        # Scénario 2 : erreurs 503 transitoires sur les tentatives suivantes
        if self.attempts <= self.fail_first_n:
            time.sleep(0.03)
            raise TransientNetworkError("HTTP 503 Service Unavailable (surcharge temporaire)")

        # Scénario 3 : succès avec vérification d'idempotence côté serveur
        if idempotency_key in self.processed_keys:
            return f"REPLAY_CACHE:{self.processed_keys[idempotency_key]}"

        result = f"ORDER_CREATED(key={idempotency_key[:8]})"
        self.processed_keys[idempotency_key] = result
        return result


def call_with_retry(
    service: UnstableRemoteService,
    idempotency_key: str,
    *,
    max_attempts: int = 5,
    timeout_s: float = 0.15,
    base_delay_s: float = 0.10,
    max_delay_s: float = 1.0,
) -> str:
    """Exécute un appel réseau avec timeout, retries bornés et full jitter backoff."""
    rng = random.Random(42)  # Graine fixe pour une exécution reproductible en laboratoire

    for attempt in range(1, max_attempts + 1):
        try:
            print(
                f"[Tentative {attempt}/{max_attempts}] Appel avec "
                f"timeout={timeout_s:.2f}s, idempotency_key={idempotency_key[:8]}..."
            )
            response = service.call(idempotency_key=idempotency_key, timeout_s=timeout_s)
            print(f"  -> Succès : {response}")
            return response
        except (TimeoutError, TransientNetworkError) as exc:
            print(f"  -> Échec transitoire : {exc}")
            if attempt == max_attempts:
                raise RuntimeError(
                    f"Échec définitif après {max_attempts} tentatives."
                ) from exc

            # Full Jitter : délai aléatoire uniforme dans [0, min(max_delay, base * 2^(attempt-1))]
            cap = min(max_delay_s, base_delay_s * (2 ** (attempt - 1)))
            sleep_s = rng.uniform(0.0, cap)
            print(
                f"  -> Backoff exponentiel + full jitter : plafond={cap:.3f}s, "
                f"attente réelle={sleep_s:.3f}s"
            )
            time.sleep(sleep_s)

    raise AssertionError("Inatteignable")


def main() -> None:
    service = UnstableRemoteService(fail_first_n=2)
    idem_key = str(uuid.uuid4())

    print("=== 1. Appel initial avec défaillances transitoires ===")
    first_result = call_with_retry(service, idempotency_key=idem_key)

    print("\n=== 2. Démonstration d'idempotence (réémission avec la même clé) ===")
    replay_result = service.call(idempotency_key=idem_key, timeout_s=0.15)
    print(f"Résultat initial  : {first_result}")
    print(f"Résultat réémis   : {replay_result}")
    print(
        "Conclusion : même si une réponse se perd sur le réseau et que le client "
        "réessaie, la clé d'idempotence empêche une double création."
    )


if __name__ == "__main__":
    main()
