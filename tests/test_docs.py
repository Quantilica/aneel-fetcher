"""Documentação dos dados conforme a norma (normas/documentacao-dados no site)."""

from __future__ import annotations

from pathlib import Path

import pytest

pytest.importorskip("polars")
pytest.importorskip("quantilica.analytics.lake")
pytest.importorskip("yaml")

from quantilica.core import docs  # noqa: E402

from aneel_fetcher.lake import contrato, converter  # noqa: E402

DOCS = Path(__file__).parents[1] / "docs"
FIXTURE_OF = {
    "continuidade": "continuidade.csv",
    "continuidade-limite": "continuidade-limite.csv",
    "continuidade-atributos": "continuidade-atributos.csv",
    "componentes-tarifarias": "componentes-tarifarias.csv",
    "bandeiras-acionamento": "bandeiras-acionamento.csv",
    "bandeiras-adicional": "bandeiras-adicional.csv",
    "bandeiras-conta-bandeira": "bandeiras-conta-bandeira.csv",
    "siga-empreendimentos": "siga-empreendimentos.csv",
    "tarifas-distribuidoras": "tarifas-distribuidoras.csv",
    "interrupcoes-v1": "interrupcoes-v1-2025.csv",
    "interrupcoes-v2": "interrupcoes-v2-2026.csv",
}


def test_documentacao_dos_dados() -> None:
    docs.assert_fetcher_docs(DOCS, converter.datasets(), converter.source_id)


@pytest.mark.parametrize("dataset", sorted(FIXTURE_OF))
def test_dicionario_cobre_exatamente_as_colunas_do_contrato(dataset: str) -> None:
    """Todas as colunas do contrato estão no dicionário, e só elas."""
    page = (DOCS / "datasets" / f"{dataset}.md").read_text(encoding="utf-8")
    documented = docs.parse_variables_table(page)
    assert documented is not None
    assert list(documented) == [f.name for f in contrato(dataset).fields]


def test_todo_dataset_do_conversor_tem_fixture() -> None:
    assert set(FIXTURE_OF) == set(converter.datasets())
