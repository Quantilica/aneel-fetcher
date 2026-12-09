"""Tráfego com o portal: pacing, backoff de 429 em HTML e laço de redirecionamento."""

from __future__ import annotations

import pytest
from conftest import FakeAneel, Served, http_date, load_packages
from quantilica.core.exceptions import TooManyRedirects
from quantilica.core.http import HostPolicy, HttpClient

from aneel_fetcher.client import AneelClient, SelfRedirectGuard, build_client
from aneel_fetcher.constants import CKAN_HOST, HOST_POLICY

HOST = "127.0.0.1"


class Clock:
    """Relógio falso: ``sleep`` avança o tempo, sem esperar de verdade."""

    def __init__(self) -> None:
        self.now = 1000.0
        self.sleeps: list[float] = []

    def time(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


def make_client(policy: HostPolicy, clock: Clock) -> HttpClient:
    client = HttpClient(
        emulate_browser=True,
        attempts=4,
        retry_base_delay=1.0,
        jitter=0.0,
        transport=SelfRedirectGuard(),
    )
    client.host_policies[HOST] = policy
    client._sleep = clock.sleep
    client._clock = clock.time
    return client


def test_politica_da_aneel_tem_pacing_e_pausa_do_host_em_429() -> None:
    assert build_client().host_policies[CKAN_HOST] == HOST_POLICY
    assert HOST_POLICY.min_interval >= 1.0
    assert HOST_POLICY.backoff_base  # 429 pausa o host inteiro
    assert HOST_POLICY.max_concurrency <= 2


def test_429_em_html_pausa_e_depois_passa(fake_aneel: FakeAneel) -> None:
    """Dois 429 com corpo HTML (sem ``Retry-After``): backoff dobra e a lista vem."""
    fake_aneel.packages = load_packages()[:3]
    fake_aneel.rate_limited["/api/3/action/package_search"] = 2
    clock = Clock()
    client = make_client(
        HostPolicy(min_interval=0.5, backoff_base=30.0, backoff_max=600.0), clock
    )
    aneel = AneelClient(base_url=fake_aneel.base, client=client)

    packages = aneel.packages()

    assert len(packages) == 3
    assert fake_aneel.count("GET", "/api/3/action/package_search") == 3
    # O host inteiro pausou 30 s e depois 60 s; o tempo foi falso, o teste não esperou.
    assert max(clock.sleeps) >= 60.0
    assert sum(1 for s in clock.sleeps if s >= 30.0) >= 2


def test_429_persistente_acaba_em_erro_sem_martelar_o_host(
    fake_aneel: FakeAneel,
) -> None:
    from quantilica.core.exceptions import CkanError

    fake_aneel.packages = load_packages()[:1]
    fake_aneel.rate_limited["/api/3/action/package_search"] = 99
    clock = Clock()
    client = make_client(HostPolicy(min_interval=0.5, backoff_base=30.0), clock)
    aneel = AneelClient(base_url=fake_aneel.base, client=client)

    with pytest.raises(CkanError):
        aneel.packages()

    # Tentativas limitadas (4), cada uma depois de uma pausa: nada de laço rápido.
    assert fake_aneel.count("GET", "/api/3/action/package_search") == 4
    assert sum(clock.sleeps) >= 30.0 + 60.0 + 120.0


def test_pacing_entre_requisicoes_ao_mesmo_host(fake_aneel: FakeAneel) -> None:
    """Dez requisições seguidas respeitam ``min_interval`` (token bucket do core)."""
    fake_aneel.files["/dado.csv"] = Served(
        b"a;b\n1;2\n", '"e1"', http_date(2026, 12, 1)
    )
    clock = Clock()
    client = make_client(HostPolicy(min_interval=2.0, max_concurrency=2), clock)
    for _ in range(10):
        assert client.get(fake_aneel.base + "/dado.csv").status_code == 200
    # Nove intervalos de 2 s entre dez requisições (a primeira passa na hora).
    assert sum(clock.sleeps) >= 9 * 2.0 - 0.01
    assert fake_aneel.count("GET", "/dado.csv") == 10


def test_catalogo_consulta_o_ckan_uma_vez_por_processo(fake_aneel: FakeAneel) -> None:
    fake_aneel.packages = load_packages()[:5]
    clock = Clock()
    aneel = AneelClient(
        base_url=fake_aneel.base,
        client=make_client(HostPolicy(min_interval=0.0), clock),
    )
    for _ in range(4):
        assert len(aneel.packages()) == 5
    assert fake_aneel.count("GET", "/api/3/action/package_search") == 1
    aneel.packages(refresh=True)
    assert fake_aneel.count("GET", "/api/3/action/package_search") == 2


def test_redirecionamento_para_a_propria_url_e_cortado_na_primeira_volta(
    fake_aneel: FakeAneel,
) -> None:
    """``tarifasocial.csv`` redireciona para si mesmo: uma requisição, não vinte."""
    fake_aneel.loops.add("/tarifasocial.csv")
    clock = Clock()
    client = make_client(HostPolicy(min_interval=0.0), clock)

    with pytest.raises(TooManyRedirects):
        client.get(fake_aneel.base + "/tarifasocial.csv")

    assert fake_aneel.count("GET", "/tarifasocial.csv") == 1


def test_redirecionamento_legitimo_continua_funcionando(fake_aneel: FakeAneel) -> None:
    """Só o redirecionamento para a mesma URL é cortado."""
    fake_aneel.files["/destino.csv"] = Served(b"a\n1\n", '"e"', http_date(2026, 12, 1))
    fake_aneel.redirects["/origem.csv"] = "/destino.csv"
    client = make_client(HostPolicy(min_interval=0.0), Clock())
    response = client.get(fake_aneel.base + "/origem.csv")
    assert response.status_code == 200
    assert response.content == b"a\n1\n"
