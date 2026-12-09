"""Regeração diária sem mudança de dado: a segunda execução não rebaixa nem reconverte.

Fixture "mesmo dado, ETag novo": o servidor regrava o CSV todo dia (a coluna
``DatGeracaoConjuntoDados`` e o ``ETag`` mudam; as linhas não).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from conftest import FakeAneel, Served, http_date
from quantilica.core.http import HostPolicy, HttpClient
from quantilica.core.manifests import read_manifest_sidecar
from quantilica.core.regeneration import detect_regeneration

from aneel_fetcher.catalog import build_catalog, list_datasets, use_catalog
from aneel_fetcher.client import SelfRedirectGuard
from aneel_fetcher.constants import DEAD_IN_SOURCE_REASON, REGENERATED_REASON
from aneel_fetcher.plugin import fetcher
from aneel_fetcher.regen import (
    previous_version,
    rule_for,
    settle_download,
)

PATH = "/dataset/p1/resource/r1/download/componentes-tarifarias-2026.csv"
HEADER = (
    '"DatGeracaoConjuntoDados";"DscResolucaoHomologatoria";"SigNomeAgente";'
    '"NumCPFCNPJ";"DscComponenteTarifario";"VlrComponenteTarifario"\r\n'
)


def csv_body(stamp: str, valor: str = "26,66") -> bytes:
    rows = [
        f'"{stamp}";"REH 3.565";"Âmbar Roraima";"02341470000144";"TUSD";"0"',
        f'"{stamp}";"REH 3.565";"Âmbar Roraima";"02341470000144";"TE";"{valor}"',
    ]
    return (HEADER + "\r\n".join(rows) + "\r\n").encode("utf-8")


def serve(fake: FakeAneel, stamp: str, etag: str, day: int, valor: str = "26,66"):
    fake.files[PATH] = Served(csv_body(stamp, valor), etag, http_date(2026, 12, day))


@pytest.fixture
def app(fake_aneel: FakeAneel, monkeypatch: pytest.MonkeyPatch):
    """O ``fetcher`` do pacote apontado para o servidor falso, com 1 recurso."""
    package = {
        "id": "p1",
        "name": "componentes-tarifarias",
        "title": "Componentes Tarifárias",
        "resources": [
            {
                "id": "r1",
                "name": "componentes-tarifarias-2026.csv",
                "format": "CSV",
                "url": fake_aneel.base + PATH,
                "size": 100,
                "last_modified": "2026-12-01T10:00:00",
            }
        ],
    }
    client = HttpClient(
        emulate_browser=True,
        attempts=2,
        retry_base_delay=0.0,
        jitter=0.0,
        transport=SelfRedirectGuard(),
    )
    client.host_policies["127.0.0.1"] = HostPolicy(min_interval=0.0)
    monkeypatch.setattr(fetcher, "client", client)
    with use_catalog(build_catalog([package])):
        yield fetcher


def sync(app, out: Path):
    entries = list_datasets("componentes-tarifarias")
    assert len(entries) == 1
    result = app.download_datasets(entries, out, workers=1)
    return result, dict(app.last_download_stats.skipped_items)


def raw_files(out: Path) -> list[str]:
    return sorted(
        p.name for p in out.rglob("*") if p.is_file() and not p.name.endswith(".json")
    )


def test_regeracao_sem_mudanca_e_pulada_e_nao_cria_versao(
    app, fake_aneel: FakeAneel, tmp_path: Path
) -> None:
    out = tmp_path / "raw"

    serve(fake_aneel, "2026-12-01", '"a"', 1)
    (baixados, total, erros), pulados = sync(app, out)
    assert (baixados, total, erros) == (1, 1, [])
    assert pulados == {}
    primeiro = (
        out / "componentes-tarifarias" / "componentes-tarifarias_2026@20261201.csv"
    )
    assert primeiro.is_file()
    manifesto = read_manifest_sidecar(primeiro)
    assert manifesto is not None
    assert manifesto.content_sha256 and manifesto.normalizer  # hash normalizado gravado

    # Dia 2: mesmo dado, carimbo e ETag novos.
    serve(fake_aneel, "2026-12-02", '"b"', 2)
    (baixados, total, erros), pulados = sync(app, out)
    assert erros == []
    assert pulados == {"componentes-tarifarias_2026": REGENERATED_REASON}
    assert raw_files(out) == ["componentes-tarifarias_2026@20261201.csv"]
    # Só o sidecar do dia 2 fica, sem o arquivo, com o ETag novo e a marca.
    sidecar2 = Path(str(primeiro).replace("@20261201", "@20261202") + ".manifest.json")
    marca = json.loads(sidecar2.read_text())
    assert marca["metadata"]["regeneration"] == "skipped"
    assert marca["metadata"]["same_content_as"] == primeiro.name
    assert fake_aneel.count("GET", PATH) == 2

    # Dia 3: o servidor não mudou desde o dia 2. Nem baixa de novo.
    (baixados, total, erros), pulados = sync(app, out)
    assert erros == []
    assert pulados == {"componentes-tarifarias_2026": REGENERATED_REASON}
    assert fake_aneel.count("GET", PATH) == 2  # nenhum GET novo
    assert raw_files(out) == ["componentes-tarifarias_2026@20261201.csv"]


def test_mudanca_real_vira_versao_nova(
    app, fake_aneel: FakeAneel, tmp_path: Path
) -> None:
    out = tmp_path / "raw"
    serve(fake_aneel, "2026-12-01", '"a"', 1)
    sync(app, out)
    serve(fake_aneel, "2026-12-02", '"b"', 2, valor="27,00")  # um valor mudou
    (baixados, _, erros), pulados = sync(app, out)
    assert (baixados, erros, pulados) == (1, [], {})
    assert raw_files(out) == [
        "componentes-tarifarias_2026@20261201.csv",
        "componentes-tarifarias_2026@20261202.csv",
    ]


def test_detector_do_core_da_skipped_para_mesmo_dado_etag_novo() -> None:
    antigo = csv_body("2026-12-01")
    novo = csv_body("2026-12-02")
    assert antigo != novo
    rule = rule_for_bytes(antigo)
    # Sem versão anterior comparável o detector nunca "adivinha" skipped.
    assert detect_regeneration(novo, rule).status == "new"
    resultado = detect_regeneration(novo, rule, previous_source=antigo)
    assert resultado.status == "skipped"
    mudou = detect_regeneration(
        csv_body("2026-12-02", "9,99"), rule, previous_source=antigo
    )
    assert mudou.status == "changed"


def rule_for_bytes(body: bytes):
    from quantilica.core.regeneration import RegenerationRule

    from aneel_fetcher.constants import STAMP_COLUMN

    return RegenerationRule(stamp_columns=(STAMP_COLUMN,))


def test_normalizador_trata_zip_csv_latin1_e_virgula(tmp_path: Path) -> None:
    import zipfile

    # ZIP com um CSV: a regra sai do próprio arquivo.
    arquivo = tmp_path / "x@20261201.zip"
    with zipfile.ZipFile(arquivo, "w") as z:
        z.writestr("x.csv", csv_body("2026-12-01"))
    regra = rule_for(arquivo)
    assert regra is not None
    assert regra.delimiter == ";" and regra.encoding == "utf-8"

    # CSV em ISO-8859-1 (10 arquivos da ANEEL não são UTF-8) e com vírgula.
    latin = tmp_path / "y@20261201.csv"
    latin.write_bytes('a,b\n"ação",1\n'.encode("latin-1"))
    regra = rule_for(latin)
    assert regra is not None
    assert regra.delimiter == "," and regra.encoding == "latin-1"

    # Parquet e ZIP com vários CSVs não têm normalizador (ficam como vieram).
    (tmp_path / "z@20261201.parquet").write_bytes(b"PAR1....PAR1")
    assert rule_for(tmp_path / "z@20261201.parquet") is None
    multi = tmp_path / "m@20261201.zip"
    with zipfile.ZipFile(multi, "w") as z:
        z.writestr("a.csv", "a\n1\n")
        z.writestr("b.csv", "a\n2\n")
    assert rule_for(multi) is None
    assert settle_download(multi) is None  # sem sidecar, sem normalizador: nada a fazer


def test_versao_anterior_so_conta_arquivo_existente(tmp_path: Path) -> None:
    pasta = tmp_path / "d"
    pasta.mkdir()
    for stamp in ("20261201", "20261205"):
        (pasta / f"a_2026@{stamp}.csv").write_text("x\n")
    (pasta / "a_2026@20261207.csv.manifest.json").write_text("{}")  # só sidecar
    novo = pasta / "a_2026@20261210.csv"
    novo.write_text("x\n")
    assert previous_version(novo) == pasta / "a_2026@20261205.csv"
    assert previous_version(pasta / "a_2026@20261201.csv") is None


def test_recurso_em_laco_de_redirecionamento_e_pulado_como_morto(
    app, fake_aneel: FakeAneel, tmp_path: Path
) -> None:
    fake_aneel.loops.add(PATH)
    (baixados, total, erros), pulados = sync(app, tmp_path / "raw")
    assert erros == []  # recurso morto não é erro do arquivo
    assert pulados == {"componentes-tarifarias_2026": DEAD_IN_SOURCE_REASON}
    # Poucas requisições (HEADs e um GET), não as 20 voltas do redirecionamento.
    assert fake_aneel.count("GET", PATH) + fake_aneel.count("HEAD", PATH) <= 6


def test_check_marca_o_recurso_morto(
    app, fake_aneel: FakeAneel, tmp_path: Path
) -> None:
    fake_aneel.loops.add(PATH)
    (entry,) = list_datasets("componentes-tarifarias")
    item = app.check_entry(entry, tmp_path / "raw")
    assert item.action == "skip-unavailable"
    assert item.reason == DEAD_IN_SOURCE_REASON


def test_lake_nao_e_reconvertido_depois_de_regeracao(
    app, fake_aneel: FakeAneel, tmp_path: Path
) -> None:
    """Segunda execução sobre arquivo regerado igual: o ``convert`` dá ``skipped``."""
    pytest.importorskip("polars")
    pytest.importorskip("quantilica.analytics.lake")
    from aneel_fetcher.lake import converter

    out, lake = tmp_path / "raw", tmp_path / "lake"
    serve(fake_aneel, "2026-12-01", '"a"', 1)
    sync(app, out)
    primeira = converter.convert(out, lake)
    assert (primeira.converted, primeira.skipped, primeira.errors) == (1, 0, [])

    serve(fake_aneel, "2026-12-02", '"b"', 2)  # mesmo dado, carimbo e ETag novos
    _, pulados = sync(app, out)
    assert pulados == {"componentes-tarifarias_2026": REGENERATED_REASON}
    segunda = converter.convert(out, lake)
    assert (segunda.converted, segunda.skipped, segunda.errors) == (0, 1, [])

    # Mudança real de dado: aí sim reconverte.
    serve(fake_aneel, "2026-12-03", '"c"', 3, valor="27,00")
    sync(app, out)
    terceira = converter.convert(out, lake)
    assert (terceira.converted, terceira.skipped, terceira.errors) == (1, 0, [])


def test_pagina_de_bloqueio_com_200_nao_vira_arquivo(
    app, fake_aneel: FakeAneel, tmp_path: Path
) -> None:
    """Soft-200: HTML de "Request Rejected" no lugar do CSV não entra no acervo."""
    pagina = b"<html><head><title>Request Rejected</title></head><body>x</body></html>"
    fake_aneel.files[PATH] = Served(
        pagina, '"a"', http_date(2026, 12, 1), content_type="text/html"
    )
    out = tmp_path / "raw"
    (baixados, total, erros), pulados = sync(app, out)
    assert baixados == 0
    assert erros and erros[0][0] == "componentes-tarifarias_2026"
    assert not [p for p in out.rglob("*") if p.is_file()]
