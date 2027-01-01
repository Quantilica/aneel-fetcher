"""Tipos compartilhados do catálogo do aneel-fetcher."""

from __future__ import annotations

from dataclasses import dataclass

from quantilica.core import catalog
from quantilica.core.catalog import GroupInfo as GroupInfo


@dataclass(frozen=True)
class DatasetEntry(catalog.DatasetEntry):
    """Um arquivo a baixar (uma linha do plano de ``sync``).

    ``group`` é o id do dataset do lake e também a pasta do bruto. ``package``,
    ``resource_id``, ``remote_size`` e ``remote_modified`` vêm do CKAN e viajam no
    plano JSON: o carimbo do arquivo usa ``remote_modified`` quando o HEAD falha.
    """

    source: str = "aneel"
    package: str | None = None
    resource_id: str | None = None
    remote_size: int | None = None
    remote_modified: str | None = None
    tier: str = "padrao"
