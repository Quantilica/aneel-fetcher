"""Conversor do lake: fidelidade, eras de esquema, idempotência e inventário.

As fixtures em ``tests/fixtures/raw`` são as primeiras linhas de arquivos reais da
ANEEL (cabeçalho e valores originais, inclusive zeros à esquerda, ``SigAgente``
com espaços e vírgula decimal).
"""

from __future__ import annotations

import csv
import io
import zipfile
from pathlib import Path

import pytest

pl = pytest.importorskip("polars")
pytest.importorskip("quantilica.analytics.lake")

from quantilica.analytics.lake import check_dataset  # noqa: E402

from aneel_fetcher.lake import PARTITION_TYPES, SPECS, contrato, converter  # noqa: E402

RAW = Path(__file__).parent / "fixtures" / "raw"

#: dataset -> (fixture, nome do bruto, zipado?, partição esperada)
CASES: dict[str, tuple[str, str, bool, str]] = {
    "continuidade": (
        "continuidade.csv",
        "continuidade_2000_2009@20261205.zip",
        True,
        "decada=2000",
    ),
    "continuidade-limite": (
        "continuidade-limite.csv",
        "continuidade-limite@20261205.csv",
        False,
        "",
    ),
    "continuidade-atributos": (
        "continuidade-atributos.csv",
        "continuidade-atributos@20261205.csv",
        False,
        "",
    ),
    "componentes-tarifarias": (
        "componentes-tarifarias.csv",
        "componentes-tarifarias_2026@20261209.csv",
        False,
        "ano=2026",
    ),
    "bandeiras-acionamento": (
        "bandeiras-acionamento.csv",
        "bandeiras-acionamento@20261207.csv",
        False,
        "",
    ),
    "bandeiras-adicional": (
        "bandeiras-adicional.csv",
        "bandeiras-adicional@20260715.csv",
        False,
        "",
    ),
    "bandeiras-conta-bandeira": (
        "bandeiras-conta-bandeira.csv",
        "bandeiras-conta-bandeira@20261207.csv",
        False,
        "",
    ),
    "siga-empreendimentos": (
        "siga-empreendimentos.csv",
        "siga-empreendimentos@20261208.csv",
        False,
        "",
    ),
    "tarifas-distribuidoras": (
        "tarifas-distribuidoras.csv",
        "tarifas-distribuidoras@20261208.csv",
        False,
        "",
    ),
    "interrupcoes-v1": (
        "interrupcoes-v1-2025.csv",
        "interrupcoes-v1_2025@20261112.zip",
        True,
        "ano=2025",
    ),
    "interrupcoes-v2": (
        "interrupcoes-v2-2026.csv",
        "interrupcoes-v2_2026@20261112.zip",
        True,
        "ano=2026",
    ),
}


def stage(raw: Path, dataset: str, fixture: str, name: str, zipped: bool) -> Path:
    """Grava um bruto de fixture na pasta do dataset (zipado como a fonte entrega)."""
    folder = raw / dataset
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / name
    body = (RAW / fixture).read_bytes()
    if zipped:
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("dados.csv", body)
    else:
        target.write_bytes(body)
    return target


def source_rows(fixture: str) -> tuple[list[str], list[list[str]]]:
    text = (RAW / fixture).read_bytes().decode("utf-8-sig")
    rows = list(csv.reader(io.StringIO(text, newline=""), delimiter=";"))
    return rows[0], rows[1:]


def lake_frame(lake: Path, dataset: str) -> pl.DataFrame:
    files = sorted((lake / "aneel" / dataset).rglob("*.parquet"))
    assert files, dataset
    return pl.concat([pl.read_parquet(f) for f in files])


def test_conversor_declara_os_datasets_do_padrao_e_as_duas_eras() -> None:
    assert converter.source_id == "aneel"
    assert set(converter.datasets()) == set(SPECS) == set(CASES)
    assert {"interrupcoes-v1", "interrupcoes-v2"} <= set(converter.datasets())
    # Todo dataset do padrão tem conversor.
    from aneel_fetcher.catalog import PADRAO_DATASETS

    assert set(PADRAO_DATASETS) <= set(converter.datasets())


def test_conversor_sem_bruto_nao_faz_nada(tmp_path: Path) -> None:
    (tmp_path / "raw").mkdir()
    result = converter.convert(tmp_path / "raw", tmp_path / "lake")
    assert (result.converted, result.skipped, result.errors) == (0, 0, [])


@pytest.mark.parametrize("dataset", sorted(CASES))
def test_lake_espelha_o_bruto_sem_perder_coluna_nem_valor(
    dataset: str, tmp_path: Path
) -> None:
    """Fidelidade: cada coluna do bruto tem uma do contrato e nenhum valor se perde.

    As de texto saem iguais ao bruto (o campo vazio vira nulo), as tipadas têm nulo
    só onde o bruto é vazio. A coluna que é a própria partição (``ano``) não é
    gravada no Parquet.
    """
    fixture, name, zipped, particao = CASES[dataset]
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    stage(raw, dataset, fixture, name, zipped)

    result = converter.convert(raw, lake)

    assert result.errors == []
    assert (result.converted, result.skipped) == (1, 0)
    header, rows = source_rows(fixture)
    frame = lake_frame(lake, dataset)
    campos = contrato(dataset).fields
    assert len(campos) == len(header)  # um campo do contrato por coluna do bruto
    particoes = set(SPECS[dataset].partition_keys)
    assert frame.columns == [f.name for f in campos if f.name not in particoes]
    assert frame.height == len(rows)  # a contagem de linhas bate com o bruto
    for posicao, campo in enumerate(campos):
        if campo.name in particoes:
            continue
        origem = [linha[posicao] or None for linha in rows]
        if campo.tipo == "string":
            assert frame[campo.name].to_list() == origem, campo.name
        else:
            nulos = [valor is None for valor in origem]
            assert frame[campo.name].is_null().to_list() == nulos, campo.name
    if particao:
        assert (lake / "aneel" / dataset / particao).is_dir()
    assert check_dataset(lake / "aneel" / dataset) == []


def test_zeros_a_esquerda_e_espacos_chegam_intactos(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    stage(raw, "continuidade", *CASES["continuidade"][:3])
    converter.convert(raw, lake)
    frame = lake_frame(lake, "continuidade")
    assert frame["cnpj"][0] == "04355657000122"  # o Parquet da fonte perderia o 0
    assert frame["sigla_agente"][0] == "CEAM                "
    # O decimal sem parte inteira (,64 na fonte) é lido como 0,64.
    valores = [v for v in frame["valor_indice_enviado"].to_list() if v is not None]
    assert any(0 <= v < 1 for v in valores)


def test_eras_das_interrupcoes_sao_datasets_com_esquemas_diferentes(
    tmp_path: Path,
) -> None:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    stage(
        raw,
        "interrupcoes-v1",
        "interrupcoes-v1-2017.csv",
        "interrupcoes-v1_2017@20261112.zip",
        True,
    )
    stage(
        raw,
        "interrupcoes-v1",
        "interrupcoes-v1-2025.csv",
        "interrupcoes-v1_2025@20261112.zip",
        True,
    )
    stage(
        raw,
        "interrupcoes-v2",
        "interrupcoes-v2-2026.csv",
        "interrupcoes-v2_2026@20261112.zip",
        True,
    )

    result = converter.convert(raw, lake)

    assert result.errors == []
    assert result.converted == 3
    v1, v2 = lake_frame(lake, "interrupcoes-v1"), lake_frame(lake, "interrupcoes-v2")
    assert len(v1.columns) == 17  # 18 do bruto, menos o ano (a partição)
    assert len(v2.columns) == 25  # 26 do bruto, menos o ano (a partição)
    assert "codigo_interrupcao" in v1.columns and "codigo_interrupcao" in v2.columns
    assert "quantidade_consumidores_conjunto" in v1.columns
    assert "quantidade_consumidores_conjunto" not in v2.columns
    assert (
        "descricao_localizacao" in v2.columns
        and "descricao_localizacao" not in v1.columns
    )
    assert sorted(
        p.name for p in (lake / "aneel" / "interrupcoes-v1").glob("ano=*")
    ) == [
        "ano=2017",
        "ano=2025",
    ]
    for dataset in ("interrupcoes-v1", "interrupcoes-v2"):
        assert check_dataset(lake / "aneel" / dataset) == []


def test_arquivo_da_era_errada_falha_alto(tmp_path: Path) -> None:
    """Um 2026 (26 colunas) na pasta da v1 não vira Parquet com colunas faltando."""
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    stage(
        raw,
        "interrupcoes-v1",
        "interrupcoes-v2-2026.csv",
        "interrupcoes-v1_2026@20261112.zip",
        True,
    )
    result = converter.convert(raw, lake, datasets=["interrupcoes-v1"])
    assert result.converted == 0
    assert result.errors
    assert not list((lake / "aneel").rglob("*.parquet"))


def test_csv_em_latin1_preserva_os_acentos(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    folder = raw / "componentes-tarifarias"
    folder.mkdir(parents=True)
    texto = (RAW / "componentes-tarifarias.csv").read_bytes().decode("utf-8")
    (folder / "componentes-tarifarias_2026@20261209.csv").write_bytes(
        texto.encode("latin-1")
    )
    result = converter.convert(raw, lake)
    assert result.errors == []
    frame = lake_frame(lake, "componentes-tarifarias")
    assert frame["descricao_resolucao_homologatoria"][0].startswith(
        "RESOLUÇÃO HOMOLOGATÓRIA"
    )


def test_segunda_conversao_pula_o_que_nao_mudou(tmp_path: Path) -> None:
    """Mesmo bruto, segunda execução: ``skipped``, sem reescrever o lake."""
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    for dataset, (fixture, name, zipped, _) in CASES.items():
        stage(raw, dataset, fixture, name, zipped)
    first = converter.convert(raw, lake)
    second = converter.convert(raw, lake)
    assert (first.converted, first.skipped) == (len(CASES), 0)
    assert (second.converted, second.skipped) == (0, len(CASES))
    assert second.errors == []


def test_inventario_lista_o_vigente_e_marca_o_superado(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    antigo = stage(
        raw,
        "componentes-tarifarias",
        "componentes-tarifarias.csv",
        "componentes-tarifarias_2026@20261201.csv",
        False,
    )
    novo = stage(
        raw,
        "componentes-tarifarias",
        "componentes-tarifarias.csv",
        "componentes-tarifarias_2026@20261209.csv",
        False,
    )
    stage(
        raw,
        "interrupcoes-v1",
        "interrupcoes-v1-2025.csv",
        "interrupcoes-v1_2025@20261112.zip",
        True,
    )
    # Pasta sob pedido sem conversor: fora do inventário.
    (raw / "beneficiarios-cde").mkdir()
    (raw / "beneficiarios-cde" / "cde-01jan2026@20261101.zip").write_bytes(b"PK")
    # Sidecars e temporários nunca entram.
    Path(f"{novo}.manifest.json").write_text("{}")
    (raw / "componentes-tarifarias" / ".x.tmp").write_text("")

    plano = {p.path.name: p for p in converter.inventory(raw)}

    assert plano[novo.name].dataset == "componentes-tarifarias"
    assert plano[novo.name].skip_reason is None
    assert plano[antigo.name].skip_reason == "superado"
    assert plano["interrupcoes-v1_2025@20261112.zip"].dataset == "interrupcoes-v1"
    assert set(plano) == {
        antigo.name,
        novo.name,
        "interrupcoes-v1_2025@20261112.zip",
    }
    assert converter.inventory(tmp_path / "nao-existe") == []


def test_so_o_vigente_alimenta_o_lake(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    stage(
        raw,
        "componentes-tarifarias",
        "componentes-tarifarias.csv",
        "componentes-tarifarias_2026@20261201.csv",
        False,
    )
    stage(
        raw,
        "componentes-tarifarias",
        "componentes-tarifarias.csv",
        "componentes-tarifarias_2026@20261209.csv",
        False,
    )
    result = converter.convert(raw, lake)
    assert (result.converted, result.errors) == (1, [])
    files = list((lake / "aneel" / "componentes-tarifarias").rglob("*.parquet"))
    assert [f.name for f in files] == ["componentes-tarifarias_2026.parquet"]


def test_tipos_das_particoes_seguem_o_vocabulario_canonico() -> None:
    assert PARTITION_TYPES["componentes-tarifarias"] == {"ano": "int"}
    assert PARTITION_TYPES["interrupcoes-v2"] == {"ano": "int"}
    assert PARTITION_TYPES["continuidade"] == {"decada": "varchar"}
    assert PARTITION_TYPES["siga-empreendimentos"] == {}
