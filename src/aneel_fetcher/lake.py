"""Universal Hive Parquet Lake converter for aneel-fetcher."""

from __future__ import annotations

try:
    from quantilica.analytics.lake import DatasetSpec, SpecLakeConverter
except ImportError as exc:
    raise ImportError(
        "aneel_fetcher.lake requer o extra 'analysis': "
        "uv add 'aneel-fetcher[analysis]' "
        "--index https://index.quantilica.com/simple/"
    ) from exc

from aneel_fetcher import __version__

SOURCE_ID = "aneel"

SPECS: dict[str, DatasetSpec] = {
    # Declarar especificações de conversão DatasetSpec por dataset_id
}

converter = SpecLakeConverter(SOURCE_ID, SPECS, version=__version__)
