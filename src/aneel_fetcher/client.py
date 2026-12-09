"""Cliente do CKAN da ANEEL: tráfego com cortesia e listagem de conjuntos em cache."""

from __future__ import annotations

import logging
import threading
from typing import Any

import httpx2
from quantilica.core.ckan import CkanClient
from quantilica.core.http import HttpClient, resolve_verify_from_env
from quantilica.core.logging import get_logger

from .constants import CKAN_BASE_URL, CKAN_HOST, CKAN_PAGE_ROWS, HOST_POLICY


class SelfRedirectGuard(httpx2.HTTPTransport):
    """Transporte que corta, na primeira volta, um redirecionamento para a própria URL.

    Cerca de uma dúzia de recursos pequenos do portal (por exemplo
    ``tarifasocial.csv``) respondem ``302`` com ``Location`` igual à URL pedida. O
    core entrega o limite padrão do httpx (20 voltas) a quem não tem como mudá-lo
    por host, e 20 requisições seguidas ao portal é o que o faz recusar TLS. Aqui a
    primeira resposta que aponta para si mesma levanta ``httpx2.TooManyRedirects``
    (o core a converte em ``quantilica.core.exceptions.TooManyRedirects`` nas
    requisições comuns e a deixa passar nos downloads em fluxo).
    """

    def handle_request(self, request: httpx2.Request) -> httpx2.Response:
        """Envia a requisição e recusa o redirecionamento que volta ao mesmo lugar."""
        response = super().handle_request(request)
        if response.is_redirect:
            location = response.headers.get("location")
            if location and request.url.join(location) == request.url:
                response.close()
                raise httpx2.TooManyRedirects(
                    f"Too many redirects: {request.url} redireciona para si mesma",
                    request=request,
                )
        return response


def build_client() -> HttpClient:
    """Cliente HTTP da fonte: o padrão do host (``QUANTILICA_HTTP_*``, TLS, CA) com a
    política de tráfego do portal da ANEEL.

    Sem o ``quantilica-cli`` instalado (uso como biblioteca), cai para um
    ``HttpClient`` com os mesmos cabeçalhos de navegador.
    """
    try:
        from quantilica.cli.sdk import default_client
    except ImportError:
        client = HttpClient(verify=resolve_verify_from_env(), emulate_browser=True)
    else:
        client = default_client()
    client.host_policies[CKAN_HOST] = HOST_POLICY
    # O transporte próprio não herda o proxy do ambiente que o httpx lê sozinho;
    # TLS (``QUANTILICA_CA_BUNDLE``, ``QUANTILICA_SSL_VERIFY``) e limites seguem
    # o cliente.
    client.transport = SelfRedirectGuard(
        verify=client.verify, limits=client.limits, http2=client.http2
    )
    return client


class AneelClient:
    """Lista os conjuntos do CKAN da ANEEL, com uma única consulta por processo.

    O ``package_search`` devolve os 72 conjuntos e os recursos de cada um numa
    resposta de ~1 MB. O portal recusa TLS depois de ~140 requisições seguidas,
    então o catálogo é pedido uma vez e reaproveitado por ``list``, ``check`` e
    ``sync`` do mesmo processo.
    """

    def __init__(
        self,
        *,
        base_url: str = CKAN_BASE_URL,
        client: HttpClient | None = None,
        logger: logging.Logger | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.client = client or build_client()
        self.logger = logger or get_logger(__name__)
        self.ckan = CkanClient(self.base_url, client=self.client, logger=self.logger)
        self._packages: list[dict[str, Any]] | None = None
        self._lock = threading.Lock()

    def packages(self, *, refresh: bool = False) -> list[dict[str, Any]]:
        """Todos os conjuntos publicados, com os recursos (em cache).

        Args:
            refresh: Refaz a consulta mesmo havendo cache.

        Returns:
            list[dict[str, Any]]: Os conjuntos, como o CKAN os devolve.

        Raises:
            quantilica.core.exceptions.CkanError: Se o portal não responder.
        """
        with self._lock:
            if self._packages is None or refresh:
                self._packages = list(self.ckan.iter_packages(rows=CKAN_PAGE_ROWS))
            return list(self._packages)

    def package_show(self, package_id: str) -> dict[str, Any]:
        """Um conjunto pelo nome ou id."""
        return self.ckan.package_show(package_id)
