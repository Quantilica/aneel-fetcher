"""Pytest configuration and fixtures for aneel-fetcher.

``FakeAneel`` é um servidor HTTP local que imita o portal: a API do CKAN, arquivos
com ``ETag``/``Last-Modified``, um ``429`` em HTML e um recurso que redireciona para
a própria URL. Os testes não usam a rede.
"""

from __future__ import annotations

import email.utils
import json
import threading
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


def load_packages() -> list[dict]:
    """Os 72 conjuntos gravados do ``package_search`` real (9/12/2026)."""
    doc = json.loads((FIXTURES / "package_search.json").read_text(encoding="utf-8"))
    return doc["result"]["results"]


@dataclass
class Served:
    """Um arquivo servido: corpo, ``ETag`` e ``Last-Modified``."""

    body: bytes
    etag: str
    last_modified: str
    content_type: str = "text/csv"


def http_date(year: int, month: int, day: int) -> str:
    """``Last-Modified`` de meia-noite UTC no formato HTTP."""
    import datetime as dt

    moment = dt.datetime(year, month, day, 12, 0, tzinfo=dt.UTC)
    return email.utils.format_datetime(moment, usegmt=True)


@dataclass
class FakeAneel:
    """Estado do servidor falso (mutável entre as chamadas do teste)."""

    files: dict[str, Served] = field(default_factory=dict)
    packages: list[dict] = field(default_factory=list)
    #: caminho -> quantas respostas ``429`` em HTML ainda serão dadas.
    rate_limited: dict[str, int] = field(default_factory=dict)
    #: caminhos que respondem ``302`` para a própria URL.
    loops: set[str] = field(default_factory=set)
    #: caminho -> caminho de destino de um ``302`` legítimo.
    redirects: dict[str, str] = field(default_factory=dict)
    requests: Counter[tuple[str, str]] = field(default_factory=Counter)
    base: str = ""

    def count(self, method: str, path: str) -> int:
        """Quantas requisições ``method`` chegaram a ``path``."""
        return self.requests[(method, path)]


def _make_handler(state: FakeAneel) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args: object) -> None:  # silencia o stderr
            return

        def _send(self, status: int, body: bytes, headers: dict[str, str]) -> None:
            self.send_response(status)
            for key, value in headers.items():
                self.send_header(key, value)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _serve(self) -> None:
            path = self.path.split("?", 1)[0]
            state.requests[(self.command, path)] += 1
            if state.rate_limited.get(path, 0) > 0:
                state.rate_limited[path] -= 1
                page = b"<html><body><h1>Too Many Requests</h1></body></html>"
                self._send(429, page, {"Content-Type": "text/html; charset=utf-8"})
                return
            if path in state.redirects:
                self.send_response(302)
                self.send_header("Location", state.base + state.redirects[path])
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if path in state.loops:
                self.send_response(302)
                self.send_header("Location", state.base + path)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if path == "/api/3/action/package_search":
                body = json.dumps(
                    {
                        "success": True,
                        "result": {
                            "count": len(state.packages),
                            "results": state.packages,
                        },
                    }
                ).encode()
                self._send(200, body, {"Content-Type": "application/json"})
                return
            served = state.files.get(path)
            if served is None:
                self._send(404, b"not found", {"Content-Type": "text/plain"})
                return
            self._send(
                200,
                served.body,
                {
                    "Content-Type": served.content_type,
                    "ETag": served.etag,
                    "Last-Modified": served.last_modified,
                    "Accept-Ranges": "none",
                },
            )

        def do_GET(self) -> None:  # noqa: N802
            self._serve()

        def do_HEAD(self) -> None:  # noqa: N802
            self._serve()

    return Handler


@pytest.fixture
def fake_aneel() -> Iterator[FakeAneel]:
    """Servidor falso do portal, em ``127.0.0.1`` numa porta livre."""
    state = FakeAneel()
    server = ThreadingHTTPServer(("127.0.0.1", 0), _make_handler(state))
    state.base = f"http://127.0.0.1:{server.server_address[1]}"
    thread = threading.Thread(
        target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True
    )
    thread.start()
    try:
        yield state
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)
