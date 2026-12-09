"""Catálogo: todo recurso do CKAN aparece, com uma representação por conteúdo."""

from __future__ import annotations

from collections import Counter

import pytest
from conftest import load_packages

from aneel_fetcher import catalog as cat
from aneel_fetcher.catalog import (
    GROUP_ALIASES,
    GROUPS,
    PADRAO_DATASETS,
    build_catalog,
    choose_representations,
    list_datasets,
    use_catalog,
)


@pytest.fixture(scope="module")
def catalog() -> cat.Catalog:
    return build_catalog(load_packages())


@pytest.fixture
def live(catalog: cat.Catalog):
    """``list_datasets`` sobre o catálogo gravado, sem rede."""
    with use_catalog(catalog):
        yield catalog


def test_catalogo_cobre_todos_os_recursos_do_ckan(catalog: cat.Catalog) -> None:
    packages = load_packages()
    total = sum(len(p["resources"]) for p in packages)
    assert len(packages) == 72
    assert total == 634  # 633 na sondagem de 29/10, mais um recurso novo
    assert len(catalog.items) == total
    ids = [i.resource_id for i in catalog.items]
    assert len(set(ids)) == total  # cada recurso uma única vez


def test_so_formatos_com_texto_ou_parquet_sao_baixados(catalog: cat.Catalog) -> None:
    baixados = Counter(i.format for i in catalog.items if i.downloadable)
    assert set(baixados) <= {"ZIP", "CSV", "PARQUET"}
    nunca = {i.format for i in catalog.items if not i.downloadable}
    assert {"PDF", "XML", "JSON"} <= nunca


def test_uma_representacao_por_conteudo(catalog: cat.Catalog) -> None:
    por_conteudo: Counter[tuple[str, str]] = Counter()
    for item in catalog.items:
        if item.downloadable:
            stem = item.url.rsplit("/", 1)[-1].rsplit(".", 1)[0].lower()
            por_conteudo[(item.package, stem)] += 1
    assert por_conteudo
    assert max(por_conteudo.values()) == 1


def test_parquet_so_quando_nao_ha_csv_nem_zip(catalog: cat.Catalog) -> None:
    for item in catalog.items:
        if item.downloadable and item.format == "PARQUET":
            irmaos = [
                o
                for o in catalog.items
                if o.package == item.package
                and o.url.rsplit("/", 1)[-1].rsplit(".", 1)[0]
                == item.url.rsplit("/", 1)[-1].rsplit(".", 1)[0]
                and o.format in {"CSV", "ZIP"}
            ]
            assert not irmaos, item.url


def test_zip_vence_csv_e_csv_vence_parquet() -> None:
    def res(fmt: str, size: int) -> dict:
        return {
            "id": fmt,
            "format": fmt,
            "url": f"https://x/dataset/p/resource/{fmt}/download/dado.{fmt.lower()}",
            "size": size,
        }

    out = choose_representations([res("PARQUET", 1), res("CSV", 9), res("ZIP", 5)])
    escolhido = [r["format"] for r, _, motivo in out if motivo == "escolhido"]
    assert escolhido == ["ZIP"]
    assert {motivo for _, _, motivo in out} == {"escolhido", "gemeo"}

    out = choose_representations([res("PARQUET", 1), res("CSV", 9)])
    assert [r["format"] for r, _, m in out if m == "escolhido"] == ["CSV"]


def test_componentes_tarifarias_um_csv_por_ano(live: cat.Catalog) -> None:
    entries = list_datasets("componentes-tarifarias")
    anos = sorted(e["year"] for e in entries)
    assert anos == list(range(2012, 2027))
    assert {e["ext"] for e in entries} == {"csv"}  # não o Parquet, que perde zeros
    assert all(e["group"] == "componentes-tarifarias" for e in entries)
    assert all(e["tier"] == "padrao" for e in entries)


def test_continuidade_vem_em_zip_por_decada(live: cat.Catalog) -> None:
    entries = list_datasets("continuidade")
    faixas = sorted((e["year"], e["slug"]) for e in entries)
    assert faixas == [(2000, "2009"), (2010, "2019"), (2020, "2029")]
    assert {e["ext"] for e in entries} == {"zip"}
    assert len(list_datasets("continuidade-limite")) == 1
    assert len(list_datasets("continuidade-atributos")) == 1


def test_bandeiras_siga_e_tarifas(live: cat.Catalog) -> None:
    for dataset in (
        "bandeiras-acionamento",
        "bandeiras-adicional",
        "bandeiras-conta-bandeira",
        "siga-empreendimentos",
        "tarifas-distribuidoras",
    ):
        (entry,) = list_datasets(dataset)
        assert entry["ext"] == "csv"
        assert entry["group"] == dataset
    siga = list_datasets("siga-empreendimentos")[0]
    assert siga["url"].endswith("siga-empreendimentos-geracao-diario.csv")


def test_siga_semanal_fica_como_gemeo(catalog: cat.Catalog) -> None:
    gemeo = [
        i for i in catalog.items if i.url.endswith("/siga-empreendimentos-geracao.csv")
    ]
    assert len(gemeo) == 1
    assert not gemeo[0].downloadable
    assert gemeo[0].reason == "gemeo"


def test_interrupcoes_trocam_de_dataset_na_quebra_de_esquema(
    live: cat.Catalog,
) -> None:
    v1 = list_datasets("interrupcoes-v1")
    v2 = list_datasets("interrupcoes-v2")
    assert sorted(e["year"] for e in v1) == list(range(2017, 2026))
    assert [e["year"] for e in v2] == [2026]
    assert {e["tier"] for e in v1 + v2} == {"pedido"}
    assert {e["ext"] for e in v1 + v2} == {"zip"}
    interrupcoes = [e["id"] for e in v1 + v2]
    assert len(set(interrupcoes)) == len(interrupcoes)


def test_sync_padrao_e_so_o_padrao(live: cat.Catalog) -> None:
    padrao = list_datasets()
    assert {e["tier"] for e in padrao} == {"padrao"}
    assert {e["group"] for e in padrao} == set(PADRAO_DATASETS)
    ids = [e["id"] for e in padrao]
    assert len(set(ids)) == len(ids)
    # Nada do que é sob pedido (33 GB da CDE, interrupções) entra no padrão.
    assert not any(e["group"].startswith("interrupcoes") for e in padrao)
    assert not any("cde" in e["id"] for e in padrao)


def test_grupos_e_apelidos_resolvem() -> None:
    from aneel_fetcher.plugin import resolve_groups

    assert resolve_groups(None) == list(GROUPS)
    assert resolve_groups(["padrao"]) == list(PADRAO_DATASETS)
    assert resolve_groups(["interrupcoes"]) == ["interrupcoes-v1", "interrupcoes-v2"]
    assert resolve_groups(["pedido"]) == ["pedido"]
    assert set(GROUP_ALIASES["padrao"]) == set(GROUPS)
    # Conjunto do CKAN fora do padrão vale como id de dataset (sem apelido fixo).
    assert resolve_groups(["beneficiarios-da-cde"]) == ["beneficiarios-da-cde"]
    assert resolve_groups(["padrao", "continuidade"]) == list(PADRAO_DATASETS)
    with pytest.raises(ValueError):
        resolve_groups(["Nome Inválido!"])


def test_pedido_e_tudo(live: cat.Catalog) -> None:
    pedido = list_datasets("pedido")
    assert pedido
    assert {e["tier"] for e in pedido} == {"pedido"}
    assert {e["id"] for e in list_datasets("tudo")} == {
        e["id"] for e in list_datasets()
    } | {e["id"] for e in pedido}
    # A CDE (33 GB declarados) é sob pedido, nunca do padrão.
    assert any(e["package"] == "beneficiarios-da-cde" for e in pedido)


def test_recursos_sem_formato_baixavel_ficam_catalogados(catalog: cat.Catalog) -> None:
    pdfs = [i for i in catalog.items if i.format == "PDF"]
    assert pdfs and all(not i.downloadable for i in pdfs)
    assert {i.reason for i in pdfs} == {"documentacao"}
    links = [i for i in catalog.items if i.format.upper() == "LINK"]
    assert links and {i.reason for i in links} == {"externo"}


def test_entradas_tem_o_que_o_plano_precisa(live: cat.Catalog) -> None:
    for entry in list_datasets("tudo"):
        for key in ("id", "base_id", "url", "ext", "group", "package", "resource_id"):
            assert entry[key], (key, entry["id"])
        assert entry["url"].startswith("https://dadosabertos.aneel.gov.br/")
    ids = [e["id"] for e in list_datasets("tudo")]
    assert len(set(ids)) == len(ids)


def test_linhas_do_list_filtram_por_grupo_e_camada(catalog: cat.Catalog) -> None:
    rows = catalog.rows("componentes-tarifarias")
    assert {r["package"] for r in rows} == {"componentes-tarifarias"}
    assert catalog.rows(tier="padrao")
    assert all(r["tier"] == "padrao" for r in catalog.rows(tier="padrao"))


def test_ckan_fora_do_ar_da_catalogo_vazio(monkeypatch: pytest.MonkeyPatch) -> None:
    from quantilica.core.exceptions import CkanError

    def falha(*args, **kwargs):
        raise CkanError("CKAN request failed for package_search")

    monkeypatch.setattr(cat, "current_catalog", falha)
    assert list_datasets("componentes-tarifarias") == []
    assert list_datasets() == []
