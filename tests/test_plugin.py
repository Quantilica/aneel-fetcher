"""Comandos do plugin: ``list`` completo, ``sync`` sem argumentos e ``check``."""

from __future__ import annotations

import json

import pytest
from conftest import load_packages
from typer.testing import CliRunner

from aneel_fetcher.catalog import PADRAO_DATASETS, build_catalog, use_catalog
from aneel_fetcher.plugin import app, fetcher

runner = CliRunner()


@pytest.fixture
def catalogo():
    with use_catalog(build_catalog(load_packages())):
        yield


def test_list_mostra_todos_os_recursos_com_o_baixavel_marcado(catalogo) -> None:
    result = runner.invoke(app, ["list"])
    assert result.exit_code == 0, result.output
    linhas = [ln for ln in result.output.splitlines() if "MB" in ln or ln[:8].strip()]
    assert "72 conjunto(s), 634 recurso(s)" in result.output
    assert "346 baixável(is) (padrão 25, sob pedido 321)" in result.output
    assert "288 só catalogado(s)" in result.output
    assert any("componentes-tarifarias-2026.csv" in ln for ln in linhas)
    assert any("documentacao" in ln for ln in linhas)


def test_list_json_e_filtros(catalogo) -> None:
    result = runner.invoke(app, ["list", "--json", "--baixaveis", "--tier", "padrao"])
    assert result.exit_code == 0, result.output
    rows = json.loads(result.output)
    assert len(rows) == 25
    assert {r["tier"] for r in rows} == {"padrao"}
    assert all(r["downloadable"] for r in rows)
    assert {r["dataset"] for r in rows} == set(PADRAO_DATASETS)


def test_list_de_um_conjunto_do_ckan(catalogo) -> None:
    result = runner.invoke(app, ["list", "bandeiras-tarifarias", "--json"])
    rows = json.loads(result.output)
    assert {r["package"] for r in rows} == {"bandeiras-tarifarias"}
    assert sum(r["downloadable"] for r in rows) == 3


def test_sync_dry_run_padrao_lista_so_o_padrao(catalogo, tmp_path) -> None:
    result = runner.invoke(app, ["sync", "--dry-run", "-o", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert "25 arquivo(s) listado(s)" in result.output
    assert "interrupcoes" not in result.output
    assert "cde-beneficiarios" not in result.output


def test_sync_dry_run_de_grupo_sob_pedido(catalogo, tmp_path) -> None:
    result = runner.invoke(
        app, ["sync", "interrupcoes", "--dry-run", "-o", str(tmp_path)]
    )
    assert result.exit_code == 0, result.output
    assert "10 arquivo(s) listado(s)" in result.output  # 9 em v1 e 1 em v2


def test_grupo_sem_arquivo_baixavel_e_erro_de_catalogo_vazio(
    catalogo, tmp_path
) -> None:
    result = runner.invoke(
        app, ["sync", "nao-existe", "--dry-run", "-o", str(tmp_path)]
    )
    assert result.exit_code == 1
    assert "catálogo vazio" in result.output


def test_fetcher_declara_a_politica_de_freshness() -> None:
    from quantilica.core.sync import FreshnessPolicy

    assert fetcher.freshness_policy == FreshnessPolicy.HEAD_OR_MANIFEST
