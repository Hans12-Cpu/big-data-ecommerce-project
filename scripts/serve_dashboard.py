from __future__ import annotations

import http.server
import socket
import socketserver
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)


class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True


def find_port(start: int = 8000) -> int:
    for port in range(start, start + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            if sock.connect_ex(("127.0.0.1", port)) != 0:
                return port
    raise RuntimeError("No free local port found between 8000 and 8049.")


def main() -> None:
    port = find_port()
    url = f"http://127.0.0.1:{port}/dashboard.html"
    with ReusableTCPServer(("127.0.0.1", port), Handler) as server:
        print(f"Dashboard running at {url}", flush=True)
        print("Copy this URL into your browser if it does not open automatically.", flush=True)
        print("Press Ctrl+C to stop the server.", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
