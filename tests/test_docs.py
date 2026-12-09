"""Documentação dos dados conforme a norma (normas/documentacao-dados no site)."""

from __future__ import annotations

import csv
import io
import re
import unicodedata
from pathlib import Path

import pytest

pytest.importorskip("polars")
pytest.importorskip("quantilica.analytics.lake")
pytest.importorskip("yaml")

from quantilica.core import docs  # noqa: E402

from aneel_fetcher.lake import converter  # noqa: E402

DOCS = Path(__file__).parents[1] / "docs"
RAW = Path(__file__).parent / "fixtures" / "raw"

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


def _normalized(name: str) -> str:
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^0-9a-zA-Z]+", "_", text).strip("_").lower()


@pytest.mark.parametrize("dataset", sorted(FIXTURE_OF))
def test_dicionario_cobre_exatamente_as_colunas_da_fonte(dataset: str) -> None:
    """Todas as colunas do CSV da fonte estão no dicionário, e só elas."""
    text = (RAW / FIXTURE_OF[dataset]).read_bytes().decode("utf-8-sig")
    header = next(csv.reader(io.StringIO(text, newline=""), delimiter=";"))
    page = (DOCS / "datasets" / f"{dataset}.md").read_text(encoding="utf-8")
    documented = docs.parse_variables_table(page)
    assert documented is not None
    assert list(documented) == [_normalized(c) for c in header]


def test_todo_dataset_do_conversor_tem_fixture() -> None:
    assert set(FIXTURE_OF) == set(converter.datasets())


def test_paginas_publicas_sem_termos_internos() -> None:
    """Higiene pública: nada de infraestrutura nem de planejamento interno."""
    proibidos = re.compile(
        r"\b(fedora|vps|crontab|cloudflare|systemd|planning|knowledge)\b|\bR[12]\b",
        re.IGNORECASE,
    )
    for page in [DOCS / "README.md", *sorted((DOCS / "datasets").glob("*.md"))]:
        achados = proibidos.findall(page.read_text(encoding="utf-8"))
        assert not achados, (page.name, achados)
