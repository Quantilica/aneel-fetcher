"""Catálogo da ANEEL: os conjuntos do CKAN, a representação escolhida e o dataset.

A lista de arquivos vem do CKAN a cada execução (``package_search``, uma consulta
por processo): ano novo de ``componentes-tarifarias`` ou mês novo de beneficiários
da CDE aparecem sem mudar o código. O que é estático é a **regra**: qual recurso
alimenta qual dataset do lake, em que camada (``padrao``, ``pedido`` ou
``catalogo``) e como o período sai do nome do arquivo.

Camadas:

- ``padrao``: baixado pelo ``sync`` padrão e convertido para o lake.
- ``pedido``: baixável sob pedido (``sync interrupcoes``, ``sync pedido``,
  ``sync tudo``); não entra no ``sync`` padrão.
- ``catalogo``: aparece no ``list``, mas não é baixado (documentação em PDF, gêmeos em
  XML/JSON/outro formato, atalhos externos).

**Uma representação por conteúdo.** O mesmo dado costuma sair em CSV, ZIP e Parquet,
e em XML/JSON. O critério (:data:`~aneel_fetcher.constants.FORMAT_PREFERENCE`) é ZIP,
CSV, Parquet, nessa ordem: ZIP e CSV preservam o texto original; o Parquet da ANEEL
converte identificadores para inteiro e perde o zero à esquerda. XML, JSON e PDF
nunca são baixados.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any, Literal
from urllib.parse import unquote, urlsplit

from quantilica.core.exceptions import FetchError

from ._catalog_base import DatasetEntry, GroupInfo
from .client import AneelClient
from .constants import (
    FORMAT_EXT,
    FORMAT_PREFERENCE,
    INTERRUPCOES_V2_FROM,
    PACOTE_ABREVIADO,
    STOPWORDS,
)

__all__ = [
    "ALIAS_TUDO",
    "CATALOG_RULES",
    "DatasetEntry",
    "GROUPS",
    "GROUP_ALIASES",
    "GroupInfo",
    "Catalog",
    "CatalogItem",
    "Rule",
    "PADRAO_DATASETS",
    "build_catalog",
    "catalog_rows",
    "choose_representations",
    "current_catalog",
    "dataset_id_for_package",
    "list_datasets",
    "set_client",
    "use_catalog",
]

logger = logging.getLogger(__name__)

Tier = Literal["padrao", "pedido", "catalogo"]
Period = Literal["static", "year", "decade"]

PKG_CONTINUIDADE = "indicadores-coletivos-de-continuidade-dec-e-fec"
PKG_COMPONENTES = "componentes-tarifarias"
PKG_BANDEIRAS = "bandeiras-tarifarias"
PKG_SIGA = "siga-sistema-de-informacoes-de-geracao-da-aneel"
PKG_TARIFAS = "tarifas-distribuidoras-energia-eletrica"
PKG_INTERRUPCOES = "interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao"


@dataclass(frozen=True)
class Rule:
    """Liga os recursos de um conjunto do CKAN a um dataset do lake.

    Attributes:
        package: Nome do conjunto no CKAN.
        stem: Expressão que casa por inteiro com o nome do arquivo (sem extensão).
            Grupos nomeados: ``year`` (período anual) ou ``a`` e ``b`` (período
            em faixa, como ``2020-2029``).
        dataset: Id do dataset do lake (kebab-case) e pasta do bruto.
        tier: ``padrao``, ``pedido`` ou ``catalogo``.
        period: ``static`` (um arquivo, sobrescrito pela fonte), ``year`` (um
            arquivo por ano) ou ``decade`` (um arquivo por faixa de anos).
        eras: Pares ``(ano inicial, dataset)`` que trocam o dataset a partir de
            um ano, quando o esquema muda (interrupções).
        note: Observação mostrada no ``list``.
    """

    package: str
    stem: re.Pattern[str]
    dataset: str
    tier: Tier
    period: Period = "static"
    eras: tuple[tuple[int, str], ...] = ()
    note: str = ""

    def dataset_for(self, year: int | None) -> str:
        """Dataset do arquivo, descontadas as eras de esquema."""
        chosen = self.dataset
        if year is not None:
            for start, dataset in sorted(self.eras):
                if year >= start:
                    chosen = dataset
        return chosen


def _rx(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern)


_YEAR_TOKEN = re.compile(r"^(19|20)\d{2}$")


def dataset_id_for_package(package: str) -> str:
    """Id do dataset (e nome da pasta do bruto) de um conjunto do CKAN sem regra.

    O nome do conjunto perde artigos, preposições, o nome da fonte e os anos
    (``beneficiarios-da-cde`` vira ``beneficiarios-cde``). Os nomes que ainda
    passam de 40 caracteres têm abreviação explícita em
    :data:`~aneel_fetcher.constants.PACOTE_ABREVIADO`. O nome original do conjunto
    continua valendo na linha de comando (``sync beneficiarios-da-cde``).
    """
    if package in PACOTE_ABREVIADO:
        return PACOTE_ABREVIADO[package]
    tokens = [
        t
        for t in package.split("-")
        if t and t not in STOPWORDS and not _YEAR_TOKEN.match(t)
    ]
    return "-".join(tokens) or package


def resource_slug(stem: str) -> str:
    """Nome do arquivo remoto em kebab-case: distingue os arquivos de um conjunto."""
    return re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")


#: Regras na ordem em que são testadas (a primeira que casa vale).
CATALOG_RULES: tuple[Rule, ...] = (
    # Continuidade (DEC e FEC): um arquivo por década, em formato longo.
    Rule(
        PKG_CONTINUIDADE,
        _rx(r"indicadores-continuidade-coletivos-(?P<a>\d{4})-(?P<b>\d{4})"),
        "continuidade",
        "padrao",
        "decade",
    ),
    Rule(
        PKG_CONTINUIDADE,
        _rx(
            r"indicadores-continuidade-coletivos-compensacao-(?P<a>\d{4})-(?P<b>\d{4})"
        ),
        "continuidade-compensacao",
        "pedido",
        "decade",
    ),
    Rule(
        PKG_CONTINUIDADE,
        _rx(r"indicadores-continuidade-coletivos-limite"),
        "continuidade-limite",
        "padrao",
    ),
    Rule(
        PKG_CONTINUIDADE,
        _rx(r"indicadores-continuidade-coletivos-atributos"),
        "continuidade-atributos",
        "padrao",
    ),
    Rule(
        PKG_CONTINUIDADE,
        _rx(r"dominio-indicadores"),
        "continuidade-dominio",
        "pedido",
    ),
    # Componentes tarifárias: um arquivo por ano.
    Rule(
        PKG_COMPONENTES,
        _rx(r"componentes-tarifarias-(?P<year>\d{4})"),
        "componentes-tarifarias",
        "padrao",
        "year",
    ),
    # Bandeiras tarifárias: três tabelas pequenas, sobrescritas pela fonte.
    Rule(
        PKG_BANDEIRAS,
        _rx(r"bandeira-tarifaria-acionamento"),
        "bandeiras-acionamento",
        "padrao",
    ),
    Rule(
        PKG_BANDEIRAS,
        _rx(r"bandeira-tarifaria-adicional"),
        "bandeiras-adicional",
        "padrao",
    ),
    Rule(
        PKG_BANDEIRAS,
        _rx(r"bandeira-tarifaria-conta-bandeira"),
        "bandeiras-conta-bandeira",
        "padrao",
    ),
    # SIGA: dois CSVs de mesmo esquema (o "diario" é o gerado mais recentemente).
    Rule(
        PKG_SIGA,
        _rx(r"siga-empreendimentos-geracao-diario"),
        "siga-empreendimentos",
        "padrao",
    ),
    Rule(
        PKG_SIGA,
        _rx(r"siga-empreendimentos-geracao"),
        "siga-empreendimentos",
        "catalogo",
        note="mesmo esquema do arquivo 'diario'; a geração semanal fica de gêmeo",
    ),
    # Tarifas homologadas das distribuidoras.
    Rule(
        PKG_TARIFAS,
        _rx(r"tarifas-homologadas-distribuidoras-energia-eletrica"),
        "tarifas-distribuidoras",
        "padrao",
    ),
    # Interrupções: um ZIP por ano; o esquema muda em 2026 (18 para 26 colunas).
    Rule(
        PKG_INTERRUPCOES,
        _rx(r"interrupcoes-energia-eletrica-(?P<year>\d{4})"),
        "interrupcoes-v1",
        "pedido",
        "year",
        eras=((INTERRUPCOES_V2_FROM, "interrupcoes-v2"),),
    ),
)

#: Datasets do ``sync`` padrão, na ordem das regras.
PADRAO_DATASETS: tuple[str, ...] = tuple(
    dict.fromkeys(r.dataset for r in CATALOG_RULES if r.tier == "padrao")
)

_PEDIDO_NAMED: tuple[str, ...] = tuple(
    dict.fromkeys(
        dataset
        for r in CATALOG_RULES
        if r.tier == "pedido"
        for dataset in (r.dataset, *(d for _, d in r.eras))
    )
)

_GROUP_TITLES: dict[str, str] = {
    "continuidade": "Continuidade (DEC e FEC) por conjunto, década a década",
    "continuidade-limite": "Limites de DEC e FEC por conjunto",
    "continuidade-atributos": "Atributos dos conjuntos de unidades consumidoras",
    "componentes-tarifarias": "Componentes tarifárias, um arquivo por ano",
    "bandeiras-acionamento": "Bandeiras tarifárias acionadas por mês",
    "bandeiras-adicional": "Adicional das bandeiras tarifárias",
    "bandeiras-conta-bandeira": "Conta Bandeira por distribuidora e mês",
    "siga-empreendimentos": "SIGA: empreendimentos de geração (retrato diário)",
    "tarifas-distribuidoras": "Tarifas homologadas das distribuidoras",
}

GROUPS: dict[str, dict[str, Any]] = {
    dataset: {"name": _GROUP_TITLES.get(dataset, dataset), "entries": []}
    for dataset in PADRAO_DATASETS
}

ALIAS_TUDO = "tudo"

GROUP_ALIASES: dict[str, list[str]] = {
    "padrao": list(PADRAO_DATASETS),
    "interrupcoes": ["interrupcoes-v1", "interrupcoes-v2"],
    "pedido": ["pedido"],
    ALIAS_TUDO: [ALIAS_TUDO],
    **{dataset: [dataset] for dataset in _PEDIDO_NAMED},
}
"""Apelidos do ``sync``. ``padrao`` é o mesmo que ``sync`` sem argumentos;
``interrupcoes``, ``pedido`` e ``tudo`` (padrão mais pedido) só rodam quando pedidos,
porque o ``sync`` sem argumentos baixa apenas os grupos de :data:`GROUPS`."""


# --------------------------------------------------------------------------- #
# Recursos do CKAN: formato, nome do arquivo e escolha da representação
# --------------------------------------------------------------------------- #

_KNOWN_EXT = ("csv", "zip", "parquet", "xml", "json", "pdf", "xlsx", "xls", "txt")


def resource_filename(resource: dict[str, Any]) -> str:
    """Nome do arquivo na URL do recurso (decodificado)."""
    path = urlsplit(str(resource.get("url") or "")).path
    return unquote(path.rsplit("/", 1)[-1])


def resource_stem(resource: dict[str, Any]) -> str:
    """Nome do arquivo sem a extensão conhecida, em minúsculas."""
    name = resource_filename(resource).lower()
    base, dot, ext = name.rpartition(".")
    return base if dot and ext in _KNOWN_EXT else name


def resource_format(resource: dict[str, Any]) -> str:
    """Formato do recurso em maiúsculas (``CSV``, ``ZIP``, ``PARQUET``, ``PDF`` ...).

    Vale o campo ``format`` do CKAN; sem ele, a extensão do nome do arquivo.
    """
    fmt = str(resource.get("format") or "").strip().upper()
    if fmt:
        return fmt
    name = resource_filename(resource).lower()
    _, dot, ext = name.rpartition(".")
    return ext.upper() if dot else ""


def _size(resource: dict[str, Any]) -> int | None:
    try:
        value = int(resource.get("size") or 0)
    except (TypeError, ValueError):
        return None
    return value if value > 0 else None


def choose_representations(
    resources: Iterable[dict[str, Any]],
) -> list[tuple[dict[str, Any], str | None, str]]:
    """Escolhe uma representação por conteúdo dentro de um conjunto do CKAN.

    Recursos de mesmo nome de arquivo (sem extensão) são o mesmo conteúdo em
    formatos diferentes. Entre os baixáveis (ZIP, CSV, Parquet) vale o primeiro de
    :data:`~aneel_fetcher.constants.FORMAT_PREFERENCE`; empatando, o maior.

    Returns:
        list[tuple[dict, str | None, str]]: Para cada recurso, na ordem de entrada,
        ``(recurso, formato escolhido do conteúdo, motivo)``. O motivo é ``"escolhido"``
        para o recurso que será baixado; ``"gemeo"`` (outro formato do mesmo
        conteúdo foi escolhido), ``"documentacao"`` (PDF), ``"externo"`` (link) ou
        ``"nao-baixavel"`` explicam os demais.
    """
    items = list(resources)
    groups: dict[str, list[dict[str, Any]]] = {}
    for res in items:
        groups.setdefault(resource_stem(res), []).append(res)

    winners: dict[int, str] = {}  # id(resource) do escolhido -> formato
    for members in groups.values():
        candidates = [r for r in members if resource_format(r) in FORMAT_PREFERENCE]
        if not candidates:
            continue
        best = min(
            candidates,
            key=lambda r: (
                FORMAT_PREFERENCE.index(resource_format(r)),
                -(_size(r) or 0),
            ),
        )
        winners[id(best)] = resource_format(best)

    out: list[tuple[dict[str, Any], str | None, str]] = []
    for res in items:
        fmt = resource_format(res)
        members = groups[resource_stem(res)]
        chosen_fmt = next(
            (winners[id(m)] for m in members if id(m) in winners),
            None,
        )
        if id(res) in winners:
            out.append((res, chosen_fmt, "escolhido"))
        elif fmt in FORMAT_PREFERENCE or (chosen_fmt and fmt in {"XML", "JSON"}):
            out.append((res, chosen_fmt, "gemeo"))
        elif fmt == "PDF":
            out.append((res, chosen_fmt, "documentacao"))
        elif fmt in {"LINK", "HTML", "URL", ""} or resource_filename(res) == "explore":
            out.append((res, chosen_fmt, "externo"))
        else:
            out.append((res, chosen_fmt, "nao-baixavel"))
    return out


# --------------------------------------------------------------------------- #
# Itens do catálogo
# --------------------------------------------------------------------------- #


@dataclass(frozen=True)
class CatalogItem:
    """Um recurso do CKAN já classificado.

    ``entry`` só existe quando o recurso é baixável (``downloadable``); é o dict que
    o ``sync`` recebe. ``reason`` explica por que um item não é baixado.
    """

    package: str
    package_title: str
    resource_id: str
    resource_name: str
    format: str
    url: str
    size: int | None
    last_modified: str | None
    dataset: str | None
    tier: Tier
    downloadable: bool
    reason: str
    note: str = ""
    entry: dict[str, Any] | None = field(default=None, compare=False)

    def to_row(self) -> dict[str, Any]:
        """Linha do ``list`` (sem o dict de entrada)."""
        return {
            "package": self.package,
            "dataset": self.dataset,
            "tier": self.tier,
            "downloadable": self.downloadable,
            "format": self.format,
            "size": self.size,
            "name": self.resource_name,
            "url": self.url,
            "reason": self.reason,
            "note": self.note,
            "last_modified": self.last_modified,
        }


def _match_rule(package: str, stem: str) -> tuple[Rule, re.Match[str]] | None:
    for rule in CATALOG_RULES:
        if rule.package != package:
            continue
        found = rule.stem.fullmatch(stem)
        if found:
            return rule, found
    return None


def _entry_for(
    *,
    package: str,
    resource: dict[str, Any],
    fmt: str,
    stem: str,
    rule: Rule | None,
    match: re.Match[str] | None,
    tier: Tier,
) -> tuple[str, dict[str, Any]]:
    """Dataset e dict de entrada de um recurso baixável."""
    ext = FORMAT_EXT[fmt]
    year: int | None = None
    slug: str | None = None
    if rule is not None and match is not None:
        groups = match.groupdict()
        if rule.period == "year" and groups.get("year"):
            year = int(groups["year"])
        elif rule.period == "decade" and groups.get("a"):
            year, slug = int(groups["a"]), groups["b"]
        dataset = rule.dataset_for(year if rule.period == "year" else None)
        if year is None:
            base_id, entry_id = dataset, dataset
        else:
            base_id = dataset
            entry_id = f"{dataset}_{year}" + (f"_{slug}" if slug else "")
    else:
        dataset = dataset_id_for_package(package)
        base_id = dataset
        slug = resource_slug(stem) or None
        if slug == dataset:
            slug = None
        entry_id = "_".join(p for p in (dataset, slug) if p)
    entry = DatasetEntry(
        id=entry_id,
        base_id=base_id,
        name=str(resource.get("name") or stem),
        url=str(resource["url"]),
        ext=ext,
        group=dataset,
        year=year,
        slug=slug,
        package=package,
        resource_id=str(resource.get("id") or "") or None,
        remote_size=_size(resource),
        remote_modified=str(resource.get("last_modified") or "") or None,
        tier=tier,
    )
    return dataset, entry.to_dict()


def classify_package(package: dict[str, Any]) -> list[CatalogItem]:
    """Classifica todos os recursos de um conjunto do CKAN."""
    name = str(package.get("name") or "")
    title = str(package.get("title") or name)
    items: list[CatalogItem] = []
    for res, chosen_fmt, reason in choose_representations(
        package.get("resources") or []
    ):
        fmt = resource_format(res)
        stem = resource_stem(res)
        found = _match_rule(name, stem)
        rule, match = found if found else (None, None)
        common: dict[str, Any] = {
            "package": name,
            "package_title": title,
            "resource_id": str(res.get("id") or ""),
            "resource_name": str(res.get("name") or resource_filename(res)),
            "format": fmt,
            "url": str(res.get("url") or ""),
            "size": _size(res),
            "last_modified": str(res.get("last_modified") or "") or None,
        }
        if reason != "escolhido":
            note = (
                f"mesmo conteúdo em {chosen_fmt}"
                if reason == "gemeo" and chosen_fmt
                else ""
            )
            items.append(
                CatalogItem(
                    **common,
                    dataset=(
                        rule.dataset_for(None)
                        if rule
                        else (
                            dataset_id_for_package(name) if reason == "gemeo" else None
                        )
                    ),
                    tier="catalogo",
                    downloadable=False,
                    reason=reason,
                    note=note,
                )
            )
            continue
        if rule is not None and rule.tier == "catalogo":
            items.append(
                CatalogItem(
                    **common,
                    dataset=rule.dataset,
                    tier="catalogo",
                    downloadable=False,
                    reason="gemeo",
                    note=rule.note,
                )
            )
            continue
        tier: Tier = rule.tier if rule is not None else "pedido"
        dataset, entry = _entry_for(
            package=name,
            resource=res,
            fmt=fmt,
            stem=stem,
            rule=rule,
            match=match,
            tier=tier,
        )
        note = (
            rule.note if rule else "conjunto fora do sync padrão; baixável sob pedido"
        )
        if fmt == "PARQUET":
            note = (
                "só há Parquet deste conteúdo (identificadores podem ter perdido "
                "o zero à esquerda)"
            )
        items.append(
            CatalogItem(
                **common,
                dataset=dataset,
                tier=tier,
                downloadable=True,
                reason="escolhido",
                note=note,
                entry=entry,
            )
        )
    return items


@dataclass(frozen=True)
class Catalog:
    """Todos os recursos classificados, na ordem do CKAN."""

    items: tuple[CatalogItem, ...]

    def entries(self, group: str) -> list[dict[str, Any]]:
        """Entradas baixáveis de um grupo.

        ``group`` é um dataset (``componentes-tarifarias``), o nome de um conjunto do
        CKAN (``beneficiarios-da-cde``), ``pedido`` (tudo o que é baixável sob
        pedido) ou ``tudo`` (padrão mais pedido). Grupo sem arquivo devolve lista
        vazia.
        """
        out: list[dict[str, Any]] = []
        for item in self.items:
            if not item.downloadable or item.entry is None:
                continue
            if group == ALIAS_TUDO or (group == "pedido" and item.tier == "pedido"):
                out.append(dict(item.entry))
            elif item.dataset == group or item.package == group:
                out.append(dict(item.entry))
        return out

    def rows(
        self, group: str | None = None, tier: str | None = None
    ) -> list[dict[str, Any]]:
        """Linhas do ``list``: todo recurso do CKAN, com o baixável marcado."""
        rows = [i.to_row() for i in self.items]
        if group:
            rows = [r for r in rows if r["dataset"] == group or r["package"] == group]
        if tier:
            rows = [r for r in rows if r["tier"] == tier]
        return rows


def build_catalog(packages: Iterable[dict[str, Any]]) -> Catalog:
    """Monta o catálogo a partir dos conjuntos do ``package_search``."""
    items: list[CatalogItem] = []
    for package in packages:
        items.extend(classify_package(package))
    return Catalog(tuple(items))


# --------------------------------------------------------------------------- #
# Catálogo vivo (uma consulta ao CKAN por processo)
# --------------------------------------------------------------------------- #

_client: AneelClient | None = None
_catalog: Catalog | None = None


def current_catalog(*, refresh: bool = False) -> Catalog:
    """Catálogo atual, consultando o CKAN na primeira chamada do processo.

    Raises:
        quantilica.core.exceptions.FetchError: Se o CKAN não responder.
    """
    global _client, _catalog
    if _catalog is None or refresh:
        if _client is None:
            _client = AneelClient()
        _catalog = build_catalog(_client.packages(refresh=refresh))
    return _catalog


def set_client(client: AneelClient) -> None:
    """Define o cliente que consulta o CKAN e zera o catálogo em cache."""
    global _client, _catalog
    _client, _catalog = client, None


@contextmanager
def use_catalog(
    catalog: Catalog | None = None, *, client: AneelClient | None = None
) -> Iterator[None]:
    """Troca o catálogo (ou o cliente) do processo, e restaura ao sair (testes)."""
    global _client, _catalog
    saved = (_client, _catalog)
    _client, _catalog = client, catalog
    try:
        yield
    finally:
        _client, _catalog = saved


def list_datasets(group: str | None = None) -> list[dict[str, Any]]:
    """Entradas baixáveis de um grupo, ou o ``sync`` padrão inteiro sem argumento.

    Falha do CKAN vira lista vazia e uma linha de erro no log: o ``sync`` e o
    ``check`` tratam catálogo vazio como erro (saída 1), sem traceback.
    """
    try:
        catalog = current_catalog()
    except FetchError as exc:
        logger.error("[catalogo] CKAN da ANEEL indisponível: %s", exc)
        return []
    if group is None:
        entries: list[dict[str, Any]] = []
        for dataset in PADRAO_DATASETS:
            entries.extend(catalog.entries(dataset))
        return entries
    return catalog.entries(group)


def catalog_rows(
    group: str | None = None, tier: str | None = None
) -> list[dict[str, Any]]:
    """Linhas do catálogo completo (consulta o CKAN)."""
    return current_catalog().rows(group, tier)
