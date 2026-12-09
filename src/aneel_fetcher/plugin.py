"""Typer plugin for quantilica-cli integration."""

from __future__ import annotations

import dataclasses
import datetime as dt
import json
import logging
import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import httpx2
import typer
from quantilica.cli.sdk import (
    CheckPlanItem,
    FetcherApp,
    make_resolve_groups,
)
from quantilica.cli.ui import get_console
from quantilica.core.exceptions import TooManyRedirects
from quantilica.core.registry import FetcherInfo
from quantilica.core.sync import FreshnessPolicy

from . import catalog as catalog_module
from .catalog import GROUP_ALIASES, GROUPS, catalog_rows, list_datasets
from .client import AneelClient, build_client
from .constants import DEAD_IN_SOURCE_REASON, REGENERATED_REASON
from .regen import is_discarded_regeneration, settle_download
from .storage import DataRepository

console = get_console()
logger = logging.getLogger(__name__)


def _out(text: str) -> None:
    """Imprime texto literal no console Rich compartilhado (sem markup/quebra)."""
    console.print(text, markup=False, highlight=False, emoji=False, soft_wrap=True)


_resolve_known = make_resolve_groups(GROUPS, GROUP_ALIASES)
_DATASET_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def resolve_groups(keys: Iterable[str] | None = None) -> list[str]:
    """Grupos do ``sync``/``check``: os conhecidos, os apelidos e qualquer dataset.

    Os conjuntos do CKAN fora do padrão (beneficiários da CDE, MMGD, SAMP...) não
    têm apelido fixo, porque a lista vem do portal a cada execução. Um nome em
    kebab-case que não é grupo nem apelido vale como id de dataset (o nome do
    conjunto no CKAN): sem arquivo baixável, o ``sync`` acusa catálogo vazio.
    """
    if keys is None:
        return _resolve_known(None)
    resolved: list[str] = []
    for key in keys:
        try:
            found = _resolve_known([key])
        except ValueError:
            if not _DATASET_ID.fullmatch(key):
                raise
            found = [key]
        resolved.extend(g for g in found if g not in resolved)
    return resolved


def ckan_modified(entry: dict[str, Any]) -> dt.datetime | None:
    """``last_modified`` do recurso no CKAN (``remote_modified``), em UTC.

    O CKAN publica ISO 8601 sem fuso (UTC). Valor ausente ou ilegível dá ``None``.
    """
    raw = entry.get("remote_modified")
    if not raw:
        return None
    try:
        value = dt.datetime.fromisoformat(str(raw))
    except ValueError:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=dt.UTC)
    return value.astimezone(dt.UTC)


def path_builder(
    output_dir: Path, entry: dict[str, Any], last_modified: dt.date | None
) -> Path:
    """Caminho local de uma entrada.

    O carimbo é a data real do arquivo (``Last-Modified`` do HEAD) quando existe;
    senão, a data do CKAN (``remote_modified``, que viaja na entrada e no plano
    JSON). Assim um HEAD que falha não gera um nome com a data de hoje.
    """
    stamp = last_modified
    if stamp is None:
        modified = ckan_modified(entry)
        stamp = modified.date() if modified is not None else None
    return DataRepository(output_dir).path_for_entry(entry, last_modified=stamp)


class AneelApp(FetcherApp):
    """``FetcherApp`` da ANEEL.

    Acrescenta ao fluxo padrão:

    - **regeração sem mudança** (``download_skip_reason``): depois de cada download,
      compara o hash normalizado do CSV com o da versão anterior (ver
      :mod:`aneel_fetcher.regen`); se só o carimbo mudou, a versão nova é descartada
      e a entrada conta como pulada, não como baixada;
    - **recurso morto na fonte**: o recurso que redireciona para a própria URL vira
      pulado com o motivo ``dead-in-source`` (aviso no log), não erro do arquivo.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._dead: dict[str, str] = {}
        self.resolve_groups = resolve_groups

    def download_datasets(
        self,
        entries: list[dict[str, Any]],
        output_dir: Path,
        workers: int = 4,
        *,
        force: bool = False,
    ) -> tuple[int, int, list[tuple[str, str]]]:
        """Baixa as entradas; a lista de recursos mortos vale só para esta rodada."""
        self._dead.clear()
        return super().download_datasets(entries, output_dir, workers, force=force)

    def download_entry(
        self,
        entry: dict[str, Any],
        output_dir: Path,
        *,
        dry_run: bool = False,
        progress: Any = None,
        force: bool = False,
    ) -> Path:
        """Baixa a entrada; o laço de redirecionamento marca o recurso como morto."""
        try:
            return super().download_entry(
                entry, output_dir, dry_run=dry_run, progress=progress, force=force
            )
        except (TooManyRedirects, httpx2.TooManyRedirects) as exc:
            eid = str(entry.get("id", "unknown"))
            self._dead[eid] = str(exc)
            logger.warning("[sync] %s: recurso morto na fonte (%s)", eid, exc)
            return self.path_builder(output_dir, entry, None)

    def download_skip_reason(self, entry: dict[str, Any], path: Path) -> str | None:
        """Motivo de a entrada não contar como baixada (regeração, recurso morto)."""
        eid = str(entry.get("id", "unknown"))
        if eid in self._dead:
            return DEAD_IN_SOURCE_REASON
        if is_discarded_regeneration(path):
            return REGENERATED_REASON
        result = settle_download(path)
        if result is not None and result.skipped:
            return REGENERATED_REASON
        return None

    def check_entry(self, entry: dict[str, Any], output_dir: Path) -> CheckPlanItem:
        """Veredito do host; o recurso em laço de redirecionamento sai como morto."""
        item = super().check_entry(entry, output_dir)
        if (
            item.action == "download"
            and item.reason.startswith("metadata-unavailable")
            and "redirect" in item.reason.lower()
        ):
            logger.warning(
                "[check] %s: recurso morto na fonte (%s)", item.id, item.reason
            )
            return dataclasses.replace(
                item, action="skip-unavailable", reason=DEAD_IN_SOURCE_REASON
            )
        return item


fetcher = AneelApp(
    name="aneel",
    help="Coletor e conversor Lake Hive de dados abertos da ANEEL",
    info=FetcherInfo(
        id="aneel",
        nome="Agência Nacional de Energia Elétrica (ANEEL)",
        orgao="Agência Nacional de Energia Elétrica (ANEEL)",
        licenca="Open Data Commons Open Database License (ODbL)",
        homepage="https://dadosabertos.aneel.gov.br",
        cadencia="daily",
        dominio="energia",
    ),
    groups_dict=GROUPS,
    aliases_dict=GROUP_ALIASES,
    list_datasets=list_datasets,
    path_builder=path_builder,
    default_output=Path("/data/aneel"),
    client=build_client(),
    freshness_policy=FreshnessPolicy.HEAD_OR_MANIFEST,
)

# O catálogo e os downloads usam o mesmo cliente, então o mesmo ritmo por host.
catalog_module.set_client(AneelClient(client=fetcher.client))  # type: ignore[arg-type]


def convert(
    input_dir: Path,
    lake_dir: Path,
    *,
    dataset: list[str] | None = None,
    force: bool = False,
) -> Any:
    """Converte arquivos brutos de aneel para o lake Hive (Parquet)."""
    try:
        from aneel_fetcher import lake
    except ImportError as exc:
        raise ImportError(
            "Conversão para o lake requer o extra 'analysis'. "
            "Instale com: quantilica install aneel --extra analysis"
        ) from exc
    return lake.converter.convert(input_dir, lake_dir, datasets=dataset, force=force)


def list_command(
    grupo: str | None = typer.Argument(
        None, help="Dataset ou conjunto do CKAN (padrão: todos)"
    ),
    tier: str | None = typer.Option(None, help="padrao, pedido ou catalogo"),
    baixaveis: bool = typer.Option(
        False, "--baixaveis", help="Só o que o fetcher baixa (padrao e pedido)"
    ),
    as_json: bool = typer.Option(False, "--json", help="Saída em JSON"),
) -> None:
    """Catálogo completo do CKAN da ANEEL, com o baixável marcado.

    Cada linha é um recurso do portal. ``padrao`` entra no ``sync`` padrão, ``pedido`` é
    baixável sob pedido (``sync interrupcoes``, ``sync pedido``, ``sync tudo``) e
    ``catalogo`` é só catálogo (documentação, gêmeos em outro formato, links).
    """
    rows = catalog_rows(grupo, tier)
    if baixaveis:
        rows = [r for r in rows if r["downloadable"]]
    if as_json:
        _out(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    for row in rows:
        size = f"{row['size'] / 1e6:9.1f}MB" if row["size"] else f"{'':>11}"
        mark = "baixa" if row["downloadable"] else row["reason"]
        _out(
            f"{row['tier']:<8} {mark:<12} {row['format']:<8} {size} "
            f"{(row['dataset'] or '-'):<48} {row['name']}"
        )
    packages = {r["package"] for r in rows}
    baixa = [r for r in rows if r["downloadable"]]
    by_tier = {t: sum(1 for r in baixa if r["tier"] == t) for t in ("padrao", "pedido")}
    _out(
        f"\n{len(packages)} conjunto(s), {len(rows)} recurso(s): "
        f"{len(baixa)} baixável(is) (padrão {by_tier['padrao']}, "
        f"sob pedido {by_tier['pedido']}), "
        f"{len(rows) - len(baixa)} só catalogado(s)."
    )


def _replace_list_command() -> None:
    """Troca o ``list`` do SDK (só os grupos do padrão) pelo catálogo completo."""
    for info in fetcher.app.registered_commands:
        if info.name == "list":
            info.callback = list_command
            return
    fetcher.attach_command(list_command, name="list")


_replace_list_command()
fetcher.command_convert(convert)
fetcher.command_pipeline(convert)


app = fetcher.app
