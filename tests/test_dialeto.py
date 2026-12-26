"""Dialeto de aspas dos CSV: declarado nos datasets, com o apóstrofo preservado."""

from __future__ import annotations

import dataclasses
from pathlib import Path

import pytest

pl = pytest.importorskip("polars")
pytest.importorskip("quantilica.analytics.lake")

from quantilica.analytics.lake import ConvertResult  # noqa: E402

from aneel_fetcher.lake import (  # noqa: E402
    ESCAPE,
    QUOTE,
    SOURCE_ID,
    SPECS,
    AneelLakeConverter,
)

DATASET = "continuidade-atributos"
CABECALHO = (
    "DatGeracaoConjuntoDados;SigAgente;NumCNPJ;IdeConjUndConsumidoras;"
    "DscConjUndConsumidoras;SigIndicador;AnoIndice;NumPeriodoIndice;VlrIndiceEnviado"
)
# Acima de um vetor do DuckDB (2.047 linhas): o detector de dialeto lê uma amostra do
# arquivo, e o defeito só aparece quando a amostra passa dessa fronteira.
LINHAS = 2600
NOME_COM_APOSTROFO = "SANTA BÁRBARA D'OESTE"


def _csv(linhas: int = LINHAS) -> str:
    """CSV sintético no formato da fonte (todo campo entre aspas duplas, CRLF)."""
    saida = [
        ";".join(f'"{c}"' for c in CABECALHO.split(";")),
    ]
    for i in range(linhas):
        nome = NOME_COM_APOSTROFO if i % 100 == 7 else f"CONJUNTO {i}"
        campos = ["2026-12-05", "DISTRIBUIDORA-X", "00000000000191", str(i), nome]
        campos += ["ERP", "2008", "1", "12,50"]
        saida.append(";".join(f'"{c}"' for c in campos))
    return "\r\n".join(saida) + "\r\n"


def _converte(tmp_path: Path, specs: dict) -> tuple[ConvertResult, Path]:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    (raw / DATASET).mkdir(parents=True)
    (raw / DATASET / f"{DATASET}@20261205.csv").write_text(
        _csv(), encoding="utf-8", newline=""
    )
    conversor = AneelLakeConverter(SOURCE_ID, specs, version="teste")
    return conversor.convert(raw, lake, datasets=[DATASET]), lake


def _textos(lake: Path) -> list[str]:
    arquivos = sorted((lake / SOURCE_ID / DATASET).rglob("*.parquet"))
    return pl.concat([pl.read_parquet(f) for f in arquivos])["nome_conjunto"].to_list()


@pytest.mark.parametrize("dataset", sorted(SPECS))
def test_todo_dataset_declara_o_dialeto_de_aspas(dataset: str) -> None:
    """Nenhum dataset depende de o detector do DuckDB adivinhar o dialeto."""
    assert SPECS[dataset].quote == QUOTE == '"'
    assert SPECS[dataset].escape == ESCAPE == '"'


def test_apostrofo_dentro_de_campo_com_aspas_sobrevive(tmp_path: Path) -> None:
    resultado, lake = _converte(tmp_path, SPECS)

    assert not resultado.errors
    nomes = _textos(lake)
    assert len(nomes) == LINHAS
    com_apostrofo = [n for n in nomes if "'" in n]
    assert com_apostrofo
    assert set(com_apostrofo) == {NOME_COM_APOSTROFO}


def test_sem_a_declaracao_a_conversao_recusa_o_arquivo(tmp_path: Path) -> None:
    """Prova que a fixture exercita o defeito que a declaração evita."""
    sem = {DATASET: dataclasses.replace(SPECS[DATASET], quote=None, escape=None)}

    resultado, lake = _converte(tmp_path, sem)

    assert len(resultado.errors) == 1
    assert "dialeto" in resultado.errors[0]
    assert not list((lake / SOURCE_ID / DATASET).rglob("*.parquet"))
