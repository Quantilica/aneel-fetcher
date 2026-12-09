"""Tipos compartilhados do catálogo do aneel-fetcher."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class DatasetEntry:
    """Um arquivo a baixar (uma linha do plano de ``sync``).

    ``group`` é o id do dataset do lake e também a pasta do bruto. ``package``,
    ``resource_id``, ``remote_size`` e ``remote_modified`` vêm do CKAN e viajam no
    plano JSON: o carimbo do arquivo usa ``remote_modified`` quando o HEAD falha.
    """

    id: str
    base_id: str
    name: str
    url: str
    ext: str
    group: str
    source: str = "aneel"
    year: int | None = None
    quarter: int | None = None
    month: int | None = None
    slug: str | None = None
    package: str | None = None
    resource_id: str | None = None
    remote_size: int | None = None
    remote_modified: str | None = None
    tier: str = "padrao"

    def to_dict(self) -> dict[str, Any]:
        """Converte a entrada em dict."""
        return asdict(self)


@dataclass(frozen=True)
class GroupInfo:
    """Um grupo lógico de entradas."""

    name: str
    entries: list[DatasetEntry]

    def to_dict(self) -> dict[str, Any]:
        """Converte o grupo em dict."""
        return {
            "name": self.name,
            "entries": [e.to_dict() for e in self.entries],
        }
