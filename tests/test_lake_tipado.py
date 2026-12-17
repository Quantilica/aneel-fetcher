"""Parquet tipado do lake da ANEEL: contratos de colunas, tipos e falhas de cast."""

from __future__ import annotations

import csv
import io
import json
import zipfile
from datetime import date, datetime
from decimal import Decimal
from importlib import resources
from pathlib import Path

import pytest

pl = pytest.importorskip("polars")
pytest.importorskip("quantilica.analytics.lake")

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
from quantilica.analytics.lake import check_dataset  # noqa: E402
from quantilica.analytics.lake_nomes import (  # noqa: E402
    nome_conforma,
    tipo_logico_de_arrow,
    tipos_logicos_esperados,
)
from quantilica.analytics.schema import DataContract  # noqa: E402
from test_lake import CASES, RAW, stage  # noqa: E402

from aneel_fetcher.lake import SOURCE_ID, SPECS, contrato, converter  # noqa: E402

DATASETS = list(SPECS)

ARROW = {
    "string": "string",
    "int32": "int32",
    "float64": "double",
    "date": "date32[day]",
    "timestamp": "timestamp[us]",
    "bool": "bool",
    "decimal(18,2)": "decimal128(18, 2)",
    "decimal(18,4)": "decimal128(18, 4)",
}


def _parquets(lake: Path, dataset_id: str) -> list[Path]:
    return sorted((lake / SOURCE_ID / dataset_id).rglob("*.parquet"))


def _converter(tmp_path: Path, dataset: str, *, csv_bytes: bytes | None = None):
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    fixture, name, zipped, _ = CASES[dataset]
    destino = stage(raw, dataset, fixture, name, zipped)
    if csv_bytes is not None:
        if zipped:
            with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("dados.csv", csv_bytes)
        else:
            destino.write_bytes(csv_bytes)
    resultado = converter.convert(raw, lake, datasets=[dataset])
    return resultado, lake


def _linhas(dataset: str, tmp_path: Path) -> list[dict[str, object]]:
    _, lake = _converter(tmp_path, dataset)
    [parquet] = _parquets(lake, dataset)
    return pq.read_table(parquet, partitioning=None).to_pylist()


def _csv_com_valor(dataset: str, coluna: str, linha: int, valor: str) -> bytes:
    """O fixture com o campo ``coluna`` (cabeçalho cru) da ``linha`` trocado."""
    texto = (RAW / CASES[dataset][0]).read_bytes().decode("utf-8-sig")
    leitor = csv.reader(io.StringIO(texto, newline=""), delimiter=";")
    cabecalho = next(leitor)
    linhas = list(leitor)
    linhas[linha][cabecalho.index(coluna)] = valor
    saida = io.StringIO(newline="")
    escritor = csv.writer(
        saida, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\r\n"
    )
    escritor.writerow(cabecalho)
    escritor.writerows(linhas)
    return saida.getvalue().encode("utf-8")


# --- contratos empacotados ------------------------------------------------------------


def test_um_contrato_por_dataset() -> None:
    assert len(DATASETS) == 11
    pasta = resources.files("aneel_fetcher") / "contratos"
    nomes = {
        item.name.removesuffix(".columns.toml")
        for item in pasta.iterdir()
        if item.name.endswith(".columns.toml")
    }
    assert nomes == set(DATASETS)  # sem contrato órfão nem dataset sem contrato


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_contrato_empacotado_e_achado_por_importlib_resources(dataset_id: str) -> None:
    recurso = (
        resources.files("aneel_fetcher") / "contratos" / f"{dataset_id}.columns.toml"
    )
    assert recurso.is_file()

    c = contrato(dataset_id)

    assert isinstance(c, DataContract)
    assert c.dataset_id == dataset_id
    assert c.version == 2
    assert c.conformado
    assert c.colunas_extras == "erro"
    assert contrato(dataset_id) is c  # em cache
    assert SPECS[dataset_id].resolved_contract() is c


def test_contrato_ausente_e_erro() -> None:
    with pytest.raises(FileNotFoundError, match="nao-existe"):
        contrato("nao-existe")


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_definicao_nomes_e_descricoes(dataset_id: str) -> None:
    c = contrato(dataset_id)

    c.check_definition()
    for f in c.fields:
        assert f.description, f"{dataset_id}.{f.name} sem descricao"
        assert f.description.rstrip().endswith("."), f"{dataset_id}.{f.name}"
        assert f.nome_na_fonte, f"{dataset_id}.{f.name} sem nome_na_fonte"
        assert nome_conforma(f.name), f"{dataset_id}.{f.name} fora do padrão"
        assert f.tipo in ARROW, f"{dataset_id}.{f.name}: {f.tipo}"
        if f.tipo.startswith(("decimal", "int", "float")):
            assert f.unidade, f"{dataset_id}.{f.name} sem unidade"
        if f.tipo.startswith(("decimal", "float")):
            assert f.separador_decimal == ",", f"{dataset_id}.{f.name}"
    obrigatorias = [f.name for f in c.fields if f.required]
    assert "data_geracao_arquivo" in obrigatorias  # denuncia página de erro como CSV


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_contrato_sobrevive_a_ida_e_volta_pelo_toml(dataset_id: str) -> None:
    c = contrato(dataset_id)

    de_novo = DataContract.from_toml(c.to_toml())

    assert de_novo.sha256() == c.sha256()
    assert [f.name for f in de_novo.fields] == [f.name for f in c.fields]


def test_eras_das_interrupcoes_tem_chaves_obrigatorias_proprias() -> None:
    for dataset_id in ("interrupcoes-v1", "interrupcoes-v2"):
        obrigatorias = {f.name for f in contrato(dataset_id).fields if f.required}
        assert "codigo_interrupcao" in obrigatorias


# --- uma conversão por dataset --------------------------------------------------------


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_dataset_sai_com_os_nomes_e_tipos_do_contrato(
    dataset_id: str, tmp_path: Path
) -> None:
    resultado, lake = _converter(tmp_path, dataset_id)

    assert (resultado.converted, resultado.skipped, resultado.errors) == (1, 0, [])
    [parquet] = _parquets(lake, dataset_id)
    schema = pq.read_schema(parquet)
    particoes = set(SPECS[dataset_id].partition_keys)
    campos = [f for f in contrato(dataset_id).fields if f.name not in particoes]
    assert schema.names == [f.name for f in campos]  # ordem do contrato
    for campo in campos:
        assert str(schema.field(campo.name).type) == ARROW[campo.tipo], campo.name
    for f in schema:
        assert not pa.types.is_large_string(f.type), f.name
        assert not pa.types.is_null(f.type), f.name
        assert not pa.types.is_dictionary(f.type), f.name
        esperado = tipos_logicos_esperados(f.name)
        if esperado is not None:
            assert tipo_logico_de_arrow(str(f.type)) in esperado, f.name
    assert check_dataset(lake / SOURCE_ID / dataset_id) == []


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_rodape_e_descritor_registram_esquema_contrato_e_conversor(
    dataset_id: str, tmp_path: Path
) -> None:
    _, lake = _converter(tmp_path, dataset_id)

    [parquet] = _parquets(lake, dataset_id)
    meta = {
        k.decode(): v.decode()
        for k, v in (pq.read_schema(parquet).metadata or {}).items()
    }
    assert meta["quantilica.schema_version"] == "2"
    assert meta["quantilica.contract.version"] == "2"
    assert meta["quantilica.contract.id"] == dataset_id
    assert meta["quantilica.contract.sha256"] == contrato(dataset_id).sha256()
    assert meta["quantilica.source_id"] == SOURCE_ID
    assert "aneel-fetcher" in meta["quantilica.converter"]
    assert not json.loads(meta.get("quantilica.cast_nulls", "{}"))
    arquivo_descritor = lake / SOURCE_ID / dataset_id / "_dataset.json"
    descritor = json.loads(arquivo_descritor.read_text())
    assert descritor["schema_version"] == 2
    assert descritor["contract_version"] == 2
    assert descritor["dataset_id"] == dataset_id


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_cabecalho_com_outra_caixa_ainda_casa(dataset_id: str, tmp_path: Path) -> None:
    texto = (RAW / CASES[dataset_id][0]).read_bytes().decode("utf-8")
    cabecalho, resto = texto.split("\n", 1)
    outro = (cabecalho.upper() + "\n" + resto).encode("utf-8")

    resultado, lake = _converter(tmp_path, dataset_id, csv_bytes=outro)

    assert resultado.errors == []
    [parquet] = _parquets(lake, dataset_id)
    particoes = set(SPECS[dataset_id].partition_keys)
    assert pq.read_schema(parquet).names == [
        f.name for f in contrato(dataset_id).fields if f.name not in particoes
    ]


# --- valores --------------------------------------------------------------------------


def test_bandeira_adicional_decimal_com_virgula(tmp_path: Path) -> None:
    primeira, segunda, *_ = _linhas("bandeiras-adicional", tmp_path)

    assert primeira["valor_adicional_bandeira"] == Decimal("25.00")
    assert segunda["valor_adicional_bandeira"] == Decimal("55.00")
    assert primeira["data_vigencia"] == date(2015, 3, 2)
    assert primeira["data_geracao_arquivo"] == date(2026, 7, 15)


def test_bandeira_acionamento_adicional_e_decimal(
    tmp_path: Path,
) -> None:
    linhas = _linhas("bandeiras-acionamento", tmp_path)

    assert linhas[0]["competencia"] == date(2015, 1, 1)
    assert linhas[0]["valor_adicional_bandeira"] == Decimal("30.00")
    valores = {linha["valor_adicional_bandeira"] for linha in linhas}
    assert all(isinstance(v, Decimal) for v in valores)


@pytest.mark.parametrize(
    ("dataset", "coluna", "cabecalho", "valor", "esperado"),
    [
        (
            "bandeiras-acionamento",
            "valor_adicional_bandeira",
            "VlrAdicionalBandeira",
            ",64",
            "0.64",
        ),
        ("continuidade", "valor_indice_enviado", "VlrIndiceEnviado", ",64", "0.64"),
        (
            "continuidade-atributos",
            "valor_indice_enviado",
            "VlrIndiceEnviado",
            ",00",
            "0.00",
        ),
        ("continuidade-limite", "valor_limite_indicador", "VlrLimite", ",88", "0.88"),
        ("tarifas-distribuidoras", "valor_tarifa_tusd", "VlrTUSD", "-,08", "-0.08"),
        ("tarifas-distribuidoras", "valor_tarifa_te", "VlrTE", ",97", "0.97"),
        (
            "siga-empreendimentos",
            "potencia_outorgada_kw",
            "MdaPotenciaOutorgadaKw",
            ",50",
            "0.50",
        ),
        (
            "siga-empreendimentos",
            "garantia_fisica_kw",
            "MdaGarantiaFisicaKw",
            "9980,00",
            "9980.00",
        ),
    ],
)
def test_decimal_da_fonte_com_e_sem_parte_inteira(
    tmp_path: Path, dataset: str, coluna: str, cabecalho: str, valor: str, esperado: str
) -> None:
    csv_bytes = _csv_com_valor(dataset, cabecalho, 0, valor)

    resultado, lake = _converter(tmp_path, dataset, csv_bytes=csv_bytes)

    assert resultado.errors == []
    [parquet] = _parquets(lake, dataset)
    tabela = pq.read_table(parquet, partitioning=None)
    assert str(tabela.schema.field(coluna).type) == "decimal128(18, 2)"
    assert tabela.to_pylist()[0][coluna] == Decimal(esperado)
    assert not json.loads(
        (tabela.schema.metadata or {}).get(b"quantilica.cast_nulls", b"{}")
    )


def test_decimal_com_mais_casas_que_o_contrato_derruba_o_arquivo(
    tmp_path: Path,
) -> None:
    csv_bytes = _csv_com_valor("tarifas-distribuidoras", "VlrTE", 0, "1,239")

    resultado, _ = _converter(tmp_path, "tarifas-distribuidoras", csv_bytes=csv_bytes)

    assert resultado.errors


def test_conta_bandeira_valores_com_quatro_casas_e_sigla_com_espacos(
    tmp_path: Path,
) -> None:
    [primeira, *_] = _linhas("bandeiras-conta-bandeira", tmp_path)

    assert primeira["sigla_agente"] == "EAC                 "  # sem aparar
    assert primeira["cnpj"] == "04065033000170"
    assert primeira["competencia"] == date(2024, 8, 1)
    assert primeira["valor_receita_faturada"] == Decimal("602845.9500")
    assert primeira["valor_repasse_conta_bandeira"] == Decimal("1023666.0508")
    assert primeira["valor_cceard"] == Decimal("-375368.5874")


def test_continuidade_tipos(tmp_path: Path) -> None:
    primeira, *_ = _linhas("continuidade", tmp_path)

    assert primeira["ano_indice"] == 2000
    assert primeira["periodo_indice"] == 3
    assert primeira["codigo_conjunto"] == "5992"
    assert primeira["cnpj"] == "04355657000122"


def test_siga_potencia_fiscalizada_flag_e_coordenadas(tmp_path: Path) -> None:
    primeira, *_ = _linhas("siga-empreendimentos", tmp_path)

    assert primeira["potencia_fiscalizada_kw"] == 1400.0
    assert primeira["data_entrada_operacao"] == date(1953, 11, 20)
    assert primeira["e_geracao_qualificada"] is False  # "Não"
    assert primeira["codigo_nucleo_ceg"] == "000008"  # zeros à esquerda
    assert primeira["potencia_outorgada_kw"] == Decimal("1400.00")
    assert primeira["garantia_fisica_kw"] == Decimal("0.00")  # ",00" na fonte
    assert primeira["latitude"] == -20.12479858
    assert primeira["longitude"] == -43.8702025


def test_siga_coordenada_sem_parte_inteira_e_float(tmp_path: Path) -> None:
    csv_bytes = _csv_com_valor(
        "siga-empreendimentos", "NumCoordNEmpreendimento", 0, ",93719500"
    )

    resultado, lake = _converter(tmp_path, "siga-empreendimentos", csv_bytes=csv_bytes)

    assert resultado.errors == []
    [parquet] = _parquets(lake, "siga-empreendimentos")
    assert (
        pq.read_table(parquet, partitioning=None).to_pylist()[0]["latitude"] == 0.937195
    )


def test_interrupcoes_instantes_inteiros_e_ano_da_particao(tmp_path: Path) -> None:
    primeira, *_ = _linhas("interrupcoes-v1", tmp_path)

    assert primeira["data_hora_inicio_interrupcao"] == datetime(2025, 1, 1, 0, 2, 32)
    assert primeira["data_hora_fim_interrupcao"] == datetime(2025, 1, 1, 0, 53, 59)
    assert primeira["nivel_tensao"] == 9999
    assert primeira["quantidade_consumidores_conjunto"] == 24837
    assert "ano" not in primeira  # NumAno é a partição, não vai para o Parquet
    [v2, *_] = _linhas("interrupcoes-v2", tmp_path / "v2")
    assert v2["mes"] == 1
    assert v2["codigo_municipio_ibge"] == "4301404"
    assert v2["quantidade_consumidores_afetados"] == 6
    assert v2["codigo_evento"] is None  # vazio na fonte


def test_tarifas_virgula_sem_parte_inteira_e_decimal(tmp_path: Path) -> None:
    primeira, *_ = _linhas("tarifas-distribuidoras", tmp_path)

    assert primeira["valor_tarifa_tusd"] == Decimal("1.85")
    assert primeira["valor_tarifa_te"] == Decimal("0.00")
    assert primeira["cnpj"] == "53859112000169"
    assert primeira["data_inicio_vigencia"] == date(2010, 2, 3)


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [
        ("2,9999999999999999E-2", 2.9999999999999999e-2),
        ("-9,9904977000000006E-2", -9.9904977000000006e-2),
        ("998,45000000000005", 998.45000000000005),
        ("0", 0.0),
        (",5", 0.5),
    ],
)
def test_componentes_valor_em_notacao_cientifica_e_float64(
    tmp_path: Path, texto: str, esperado: float
) -> None:
    csv_bytes = _csv_com_valor(
        "componentes-tarifarias", "VlrComponenteTarifario", 0, texto
    )

    resultado, lake = _converter(
        tmp_path, "componentes-tarifarias", csv_bytes=csv_bytes
    )

    assert resultado.errors == []
    [parquet] = _parquets(lake, "componentes-tarifarias")
    primeira = pq.read_table(parquet, partitioning=None).to_pylist()[0]
    assert primeira["valor_componente_tarifario"] == esperado


def test_csv_em_latin1_continua_tipado(tmp_path: Path) -> None:
    texto = (RAW / "bandeiras-adicional.csv").read_bytes().decode("utf-8")

    resultado, lake = _converter(
        tmp_path, "bandeiras-adicional", csv_bytes=texto.encode("latin-1")
    )

    assert resultado.errors == []
    [parquet] = _parquets(lake, "bandeiras-adicional")
    primeira = pq.read_table(parquet, partitioning=None).to_pylist()[0]
    assert primeira["descricao_resolucao"] == "REH nº 1.859/2015"
    assert primeira["valor_adicional_bandeira"] == Decimal("25.00")


# --- falhas ---------------------------------------------------------------------------


def test_coluna_extra_da_fonte_falha_com_o_nome(tmp_path: Path) -> None:
    texto = (RAW / "bandeiras-adicional.csv").read_bytes().decode("utf-8-sig")
    cabecalho, resto = texto.split("\r\n", 1)
    corpo = resto.replace("\r\n", ';"x"\r\n')
    extra = (cabecalho + ';"ColunaNova"\r\n' + corpo).encode("utf-8")

    resultado, lake = _converter(tmp_path, "bandeiras-adicional", csv_bytes=extra)

    assert resultado.converted == 0
    assert len(resultado.errors) == 1
    assert "ColunaNova" in resultado.errors[0]
    assert _parquets(lake, "bandeiras-adicional") == []


def test_data_invalida_derruba_o_arquivo(tmp_path: Path) -> None:
    ruim = _csv_com_valor("bandeiras-adicional", "DatVigencia", 0, "31/02/2015")
    # Uma só linha ruim em sete passa de 0,1%.
    resultado, lake = _converter(tmp_path, "bandeiras-adicional", csv_bytes=ruim)

    assert resultado.converted == 0
    [erro] = resultado.errors
    assert "bandeiras-adicional" in erro and "contrato" in erro
    assert _parquets(lake, "bandeiras-adicional") == []


def test_decimal_com_casas_a_mais_derruba_o_arquivo(tmp_path: Path) -> None:
    ruim = _csv_com_valor(
        "bandeiras-adicional", "VlrAdicionalBandeiraRSMWh", 0, "25,123"
    )

    resultado, _ = _converter(tmp_path, "bandeiras-adicional", csv_bytes=ruim)

    assert resultado.converted == 0
    assert resultado.errors


def test_flag_fora_do_dominio_derruba_o_arquivo(tmp_path: Path) -> None:
    ruim = _csv_com_valor("siga-empreendimentos", "IdcGeracaoQualificada", 0, "Talvez")

    resultado, _ = _converter(tmp_path, "siga-empreendimentos", csv_bytes=ruim)

    assert resultado.converted == 0
    assert resultado.errors


def _muitas_linhas(n: int, *, datas_ruins: int) -> bytes:
    texto = (RAW / "bandeiras-acionamento.csv").read_bytes().decode("utf-8-sig")
    leitor = csv.reader(io.StringIO(texto, newline=""), delimiter=";")
    cabecalho = next(leitor)
    modelo = next(leitor)
    saida = io.StringIO(newline="")
    escritor = csv.writer(
        saida, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\r\n"
    )
    escritor.writerow(cabecalho)
    for i in range(n):
        linha = list(modelo)
        if i < datas_ruins:
            linha[1] = "31/02/2015"
        escritor.writerow(linha)
    return saida.getvalue().encode("utf-8")


def test_poucas_falhas_viram_nulo_e_ficam_no_rodape(tmp_path: Path) -> None:
    csv_bytes = _muitas_linhas(3000, datas_ruins=1)

    resultado, lake = _converter(tmp_path, "bandeiras-acionamento", csv_bytes=csv_bytes)

    assert resultado.errors == []
    [parquet] = _parquets(lake, "bandeiras-acionamento")
    meta = {
        k.decode(): v.decode()
        for k, v in (pq.read_schema(parquet).metadata or {}).items()
    }
    assert json.loads(meta["quantilica.cast_nulls"]) == {"competencia": 1}
    assert (
        pq.read_table(parquet, partitioning=None).column("competencia").null_count == 1
    )


def test_falhas_acima_da_tolerancia_derrubam_o_arquivo(tmp_path: Path) -> None:
    csv_bytes = _muitas_linhas(3000, datas_ruins=10)

    resultado, lake = _converter(tmp_path, "bandeiras-acionamento", csv_bytes=csv_bytes)

    assert resultado.converted == 0
    assert resultado.errors
    assert _parquets(lake, "bandeiras-acionamento") == []


def test_conversor_nao_carimba_schema_version_por_conta_propria(
    tmp_path: Path,
) -> None:
    """O motor grava o ``schema_version``; o fetcher não sobrescreve ``convert``."""
    assert "convert" not in vars(type(converter))
    _, lake = _converter(tmp_path, "bandeiras-adicional")
    descritor = json.loads(
        (lake / SOURCE_ID / "bandeiras-adicional" / "_dataset.json").read_text()
    )
    assert descritor["schema_version"] == 2
