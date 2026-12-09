"""Coletor e conversor Lake Hive de dados abertos da ANEEL."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("aneel-fetcher")
except PackageNotFoundError:
    __version__ = "0.0.0"

__all__ = ["__version__"]
