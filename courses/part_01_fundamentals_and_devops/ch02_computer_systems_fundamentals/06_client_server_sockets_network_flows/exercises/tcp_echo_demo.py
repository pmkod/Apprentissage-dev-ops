#!/usr/bin/env python3
"""Démonstration minimale client-serveur TCP sur l'interface de bouclage (127.0.0.1).

Lance un serveur TCP sur un port éphémère attribué par le noyau (port 0) dans un
thread dédié, établit une connexion depuis un client, affiche les tuples IP:port
et les octets échangés, puis ferme proprement les sockets.

Systèmes cibles : Linux et macOS (Python 3.9+).
"""

from __future__ import annotations

import socket
import threading


def run_server(server_sock: socket.socket, ready_event: threading.Event) -> None:
    """Accepte une connexion TCP, renvoie le message reçu en majuscules, puis ferme."""
    server_sock.listen(1)
    ready_event.set()

    conn, client_addr = server_sock.accept()
    with conn:
        server_local = conn.getsockname()
        print(
            f"[SERVEUR] Connexion acceptée : local={server_local[0]}:{server_local[1]} "
            f"<-> distant={client_addr[0]}:{client_addr[1]}"
        )
        data = conn.recv(1024)
        print(f"[SERVEUR] Reçu ({len(data)} octets) : {data!r}")

        response = b"ACK:" + data.upper()
        conn.sendall(response)
        print(f"[SERVEUR] Envoyé ({len(response)} octets) : {response!r}")


def main() -> None:
    ready_event = threading.Event()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
        server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        # Port 0 : le noyau choisit un port libre disponible sur 127.0.0.1
        server_sock.bind(("127.0.0.1", 0))
        server_ip, server_port = server_sock.getsockname()
        print(f"[SERVEUR] Socket en écoute sur {server_ip}:{server_port}")

        server_thread = threading.Thread(
            target=run_server, args=(server_sock, ready_event), daemon=True
        )
        server_thread.start()
        ready_event.wait()

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_sock:
            client_sock.settimeout(5.0)
            client_sock.connect((server_ip, server_port))
            client_local = client_sock.getsockname()
            client_remote = client_sock.getpeername()
            print(
                f"[CLIENT]  Connecté : local={client_local[0]}:{client_local[1]} "
                f"-> distant={client_remote[0]}:{client_remote[1]}"
            )

            payload = b"ping healthcheck"
            client_sock.sendall(payload)
            print(f"[CLIENT]  Envoyé ({len(payload)} octets) : {payload!r}")

            reply = client_sock.recv(1024)
            print(f"[CLIENT]  Reçu ({len(reply)} octets) : {reply!r}")

        server_thread.join(timeout=5.0)
        print("[SYSTÈME] Sockets client et serveur fermés proprement.")


if __name__ == "__main__":
    main()
