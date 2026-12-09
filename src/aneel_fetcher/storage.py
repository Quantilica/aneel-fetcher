"""Caminho local dos arquivos brutos do aneel-fetcher."""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

from quantilica.core.storage import BaseDataRepository, build_stamped_filename


class DataRepository(BaseDataRepository):
    """Guarda os brutos em ``<dataset>/<dataset>[_<período>][_<slug>]@AAAAMMDD.<ext>``.

    A pasta é o id do dataset (``entry["group"]``) e o arquivo começa por ela. O
    período vem de ``year``; ``slug`` distingue os arquivos de um mesmo dataset
    (na faixa de anos guarda o ano final; nos conjuntos sob pedido, o nome do
    arquivo remoto).
    """

    def __init__(self, root: Path | str) -> None:
        super().__init__(root)

    def path_for_entry(
        self,
        entry: dict[str, Any],
        *,
        last_modified: dt.date | None = None,
    ) -> Path:
        """Caminho local de uma entrada do catálogo."""
        group = entry.get("group", "default")
        ext = entry.get("ext", "csv")
        year = entry.get("year")
        slug = entry.get("slug")

        partition = f"{year}_{slug}" if year is not None and slug else year or slug
        filename = build_stamped_filename(
            group, partition, ext=ext, timestamp=last_modified
        )
        return self.storage.path_for(f"{group}/{filename}")
