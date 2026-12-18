"""Client Python per il bridge Tcl di Capture (127.0.0.1:47800).

Uso da riga di comando:
    python _tools\\capture_client.py "expr 1+1"
    python _tools\\capture_client.py --file _tools\\tcl\\test.tcl

Da altro codice:
    from capture_client import run
    print(run("expr 1+1"))
"""
from __future__ import annotations

import socket
import sys
from pathlib import Path

HOST = "127.0.0.1"
PORT = 47800
TIMEOUT = 120.0


def run(script: str, timeout: float = TIMEOUT) -> str:
    """Invia uno script Tcl a Capture e restituisce la risposta (stringa)."""
    payload = script.encode("utf-8")
    chunks: list[bytes] = []
    with socket.create_connection((HOST, PORT), timeout=timeout) as sock:
        sock.settimeout(timeout)
        sock.sendall(f"{len(payload)}\n".encode() + payload)
        while True:
            try:
                data = sock.recv(65536)
            except socket.timeout:
                break
            if not data:
                break
            chunks.append(data)
    raw = b"".join(chunks)
    if not raw:
        return ""
    if b"\n" not in raw:
        return raw.decode("utf-8", "replace")
    head, rest = raw.split(b"\n", 1)
    try:
        n = int(head)
    except ValueError:
        return raw.decode("utf-8", "replace")
    return rest[:n].decode("utf-8", "replace")


def is_up() -> bool:
    try:
        return run("::fencebridge::status").startswith("OK:")
    except OSError:
        return False


def main() -> int:
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 1
    if args[0] == "--status":
        print(run("::fencebridge::status"))
        return 0
    if args[0] == "--file" and len(args) > 1:
        script = Path(args[1]).read_text(encoding="utf-8")
    else:
        script = " ".join(args)
    try:
        print(run(script))
    except OSError as exc:
        print(f"ERRORE di connessione: {exc}\n(Capture e' aperto? il bridge e' stato caricato?)")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
