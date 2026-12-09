"""Um nome só: grupo, pasta do bruto, dataset do lake e prefixo do arquivo.

Percorre o catálogo gravado do CKAN (72 conjuntos, 634 recursos): todo recurso
baixável vai para a pasta do próprio dataset, com o arquivo começando pelo nome da
pasta, e todo id de dataset segue a gramática da norma de identificadores.
"""

from __future__ import annotations

import datetime as dt
from collections import defaultdict
from pathlib import Path

import pytest
from conftest import load_packages

identifiers = pytest.importorskip("quantilica.core.identifiers")

from quantilica.core.lake import file_key  # noqa: E402

from aneel_fetcher import catalog as cat  # noqa: E402
from aneel_fetcher.catalog import (  # noqa: E402
    CATALOG_RULES,
    GROUPS,
    build_catalog,
    dataset_id_for_package,
    use_catalog,
)
from aneel_fetcher.constants import PACOTE_ABREVIADO  # noqa: E402
from aneel_fetcher.lake import converter  # noqa: E402
from aneel_fetcher.storage import DataRepository  # noqa: E402

SOURCE_ID = "aneel"


@pytest.fixture(scope="module")
def catalogo() -> cat.Catalog:
    return build_catalog(load_packages())


def test_pasta_grupo_e_prefixo_do_arquivo(
    catalogo: cat.Catalog, tmp_path: Path
) -> None:
    repo = DataRepository(tmp_path)
    baixaveis = [i for i in catalogo.items if i.downloadable]
    assert len(baixaveis) > 300
    caminhos: set[Path] = set()
    for item in baixaveis:
        entry = item.entry
        assert entry is not None
        caminho = repo.path_for_entry(entry, last_modified=dt.date(2026, 12, 9))
        pasta = caminho.relative_to(tmp_path).parts[0]
        assert pasta == entry["group"] == entry["base_id"] == item.dataset
        assert caminho.name.startswith((f"{pasta}_", f"{pasta}@")), caminho.name
        assert file_key(caminho) == entry["id"], entry["id"]
        assert caminho not in caminhos, f"dois recursos no mesmo arquivo: {caminho}"
        caminhos.add(caminho)


def test_cada_dataset_vem_de_um_unico_conjunto_do_ckan(catalogo: cat.Catalog) -> None:
    conjuntos: dict[str, set[str]] = defaultdict(set)
    for item in catalogo.items:
        if item.downloadable and item.dataset:
            conjuntos[item.dataset].add(item.package)
    repetidos = {d: p for d, p in conjuntos.items() if len(p) > 1}
    assert repetidos == {}


def test_todo_id_de_dataset_segue_a_gramatica(catalogo: cat.Catalog) -> None:
    ids = {i.dataset for i in catalogo.items if i.dataset}
    ids |= {r.dataset for r in CATALOG_RULES}
    ids |= {d for r in CATALOG_RULES for _, d in r.eras}
    ids |= set(GROUPS) | set(converter.datasets())
    assert len(ids) > 70
    for dataset in sorted(ids):
        problemas = identifiers.check_dataset_id(
            dataset, source_id=SOURCE_ID, strict=True
        )
        assert problemas == [], dataset


def test_dataset_do_conversor_e_pasta_do_bruto_coincidem(
    catalogo: cat.Catalog,
) -> None:
    """Cada dataset do conversor tem entradas baixáveis na pasta de mesmo nome."""
    pastas = {i.dataset for i in catalogo.items if i.downloadable}
    assert set(converter.datasets()) <= pastas
    problemas = identifiers.check_lake_linkage(
        pastas & set(converter.datasets()), converter.datasets(), strict=True
    )
    assert problemas == []


def test_id_do_dataset_do_conjunto_sem_regra() -> None:
    assert dataset_id_for_package("beneficiarios-da-cde") == "beneficiarios-cde"
    assert dataset_id_for_package("samp") == "samp"
    assert dataset_id_for_package("projetos-res-n-316-2008-219-2006-e-anteriores") == (
        "projetos-res-n-316-219-anteriores"
    )
    assert (
        dataset_id_for_package("gcem-gestao-de-informacoes-de-campos-eletromagneticos")
        == "gcem"
    )
    assert all(len(v) <= 40 for v in PACOTE_ABREVIADO.values())


def test_nome_do_conjunto_do_ckan_continua_valendo_no_sync(
    catalogo: cat.Catalog,
) -> None:
    with use_catalog(catalogo):
        pelo_conjunto = cat.list_datasets("beneficiarios-da-cde")
        pelo_dataset = cat.list_datasets("beneficiarios-cde")
    assert pelo_conjunto and pelo_conjunto == pelo_dataset
    assert {e["group"] for e in pelo_conjunto} == {"beneficiarios-cde"}
