"""Caminho local dos arquivos brutos do aneel-fetcher."""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

from quantilica.core.storage import (
    BaseDataRepository,
    build_stamped_filename,
    stamp_filename,
)


class DataRepository(BaseDataRepository):
    """Guarda os brutos em ``<dataset>/<base>[_<período>]@AAAAMMDD.<ext>``.

    A pasta é o id do dataset do lake (``entry["group"]``); o período vem de
    ``year`` (e de ``slug``, que na faixa de anos guarda o ano final).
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
        base_id = entry.get("base_id", entry.get("id", "dataset"))
        year = entry.get("year")
        slug = entry.get("slug")

        if year is None:
            filename = stamp_filename(base_id, ext, last_modified)
        else:
            partition = f"{year}_{slug}" if slug else str(year)
            filename = build_stamped_filename(
                base_id, partition, ext=ext, timestamp=last_modified
            )
        return self.storage.path_for(f"{group}/{filename}")
