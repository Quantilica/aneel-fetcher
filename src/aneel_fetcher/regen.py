"""Arquivo regerado sem mudança de dado: compara o conteúdo, não o ``ETag``.

A ANEEL regrava vários CSVs todo dia. Toda tabela tem a coluna
``DatGeracaoConjuntoDados`` (a data da geração), então o ``ETag``, o
``Last-Modified`` e o hash do arquivo mudam sem que uma linha mude. Depois de cada
download este módulo usa o detector do core (:mod:`quantilica.core.regeneration`)
para comparar o hash **normalizado** (sem essa coluna, sem BOM, sem diferença de
fim de linha) com o da versão anterior do mesmo arquivo:

- ``skipped``: só o carimbo mudou. Os bytes novos são descartados, a versão antiga
  continua sendo a vigente e o ``convert`` do lake pula o arquivo (o hash do bruto
  não mudou). O sidecar novo fica, sem o arquivo, com o ``ETag`` da fonte: no dia
  seguinte o ``HEAD`` bate com ele e o arquivo nem é baixado de novo.
- ``changed`` e ``new``: o hash normalizado entra no sidecar (``content_sha256`` e
  ``normalizer``), para a próxima comparação.

Só CSV e ZIP com um único CSV têm normalizador. Parquet e os demais formatos
passam direto (sem comparação, nunca descartados): o Parquet seria lido por
Polars ou PyArrow, que ficam atrás do extra ``[analysis]``.
"""

from __future__ import annotations

import codecs
import contextlib
import dataclasses
import logging
import zipfile
from collections.abc import Iterator
from pathlib import Path
from typing import BinaryIO

from quantilica.core.manifests import (
    DownloadManifest,
    read_manifest_sidecar,
    write_manifest_sidecar,
)
from quantilica.core.regeneration import (
    RegenerationResult,
    RegenerationRule,
    detect_regeneration,
)

from .constants import STAMP_COLUMN

__all__ = [
    "REGENERATION_KEY",
    "is_discarded_regeneration",
    "previous_version",
    "rule_for",
    "settle_download",
]

logger = logging.getLogger(__name__)

REGENERATION_KEY = "regeneration"
"""Chave de ``DownloadManifest.metadata`` que marca um arquivo regerado e descartado."""

_CHUNK = 1 << 20
_DELIMITERS = (";", ",", "\t")


def _csv_member(archive: zipfile.ZipFile) -> str | None:
    """O único membro CSV de um ZIP, ou ``None`` (zero ou vários)."""
    members = [
        i.filename
        for i in archive.infolist()
        if not i.is_dir() and i.filename.lower().endswith(".csv")
    ]
    return members[0] if len(members) == 1 else None


@contextlib.contextmanager
def _open_csv(path: Path) -> Iterator[BinaryIO | None]:
    """Fluxo binário do CSV de um ``.csv`` ou do único CSV de um ``.zip``."""
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with open(path, "rb") as fh:
            yield fh
    elif suffix == ".zip":
        try:
            archive = zipfile.ZipFile(path)
        except (OSError, zipfile.BadZipFile):
            yield None
            return
        with archive:
            member = _csv_member(archive)
            if member is None:
                yield None
                return
            with archive.open(member) as fh:
                yield fh  # type: ignore[misc]
    else:
        yield None


def _sniff_delimiter(stream: BinaryIO) -> str:
    """Separador da linha de cabeçalho (``;`` quando não há como saber)."""
    head = stream.read(8192)
    stream.seek(0)
    line = head.lstrip(codecs.BOM_UTF8).split(b"\n", 1)[0].decode("latin-1")
    counts = {d: line.count(d) for d in _DELIMITERS}
    best = max(counts, key=lambda d: counts[d])
    return best if counts[best] else ";"


def _sniff_encoding(stream: BinaryIO) -> str:
    """``utf-8`` se o fluxo inteiro decodifica como UTF-8, senão ``latin-1``.

    Decodifica em blocos (rápido, sem montar linhas). Cerca de 10 arquivos da
    ANEEL não são UTF-8 (sondagem de 29/10/2026).
    """
    decoder = codecs.getincrementaldecoder("utf-8")()
    try:
        while chunk := stream.read(_CHUNK):
            decoder.decode(chunk)
        decoder.decode(b"", final=True)
    except UnicodeDecodeError:
        return "latin-1"
    finally:
        stream.seek(0)
    return "utf-8"


def rule_for(path: Path) -> RegenerationRule | None:
    """Regra de normalização de um arquivo, ou ``None`` se não há normalizador.

    A coluna ignorada é a de data de geração; o separador e a codificação saem do
    próprio arquivo.
    """
    with _open_csv(path) as stream:
        if stream is None:
            return None
        return RegenerationRule(
            stamp_columns=(STAMP_COLUMN,),
            delimiter=_sniff_delimiter(stream),
            encoding=_sniff_encoding(stream),
        )


def _stamp_of(name: str) -> str:
    return name.split("@", 1)[1].split(".", 1)[0] if "@" in name else ""


def previous_version(path: Path) -> Path | None:
    """A versão anterior do mesmo arquivo lógico: mesma base e extensão, carimbo menor.

    Só conta arquivo que existe (um sidecar sozinho, de uma regeração já
    descartada, não é versão).
    """
    if "@" not in path.name:
        return None
    base = path.name.split("@", 1)[0]
    new_stamp = _stamp_of(path.name)
    best: tuple[str, Path] | None = None
    for other in path.parent.glob(f"{base}@*{path.suffix}"):
        if other == path or not other.is_file():
            continue
        stamp = _stamp_of(other.name)
        if stamp and stamp < new_stamp and (best is None or stamp > best[0]):
            best = (stamp, other)
    return best[1] if best else None


def is_discarded_regeneration(path: Path) -> bool:
    """O arquivo foi descartado numa regeração anterior (só o sidecar ficou)?"""
    if path.exists():
        return False
    manifest = read_manifest_sidecar(path)
    return bool(
        manifest is not None and manifest.metadata.get(REGENERATION_KEY) == "skipped"
    )


def _etag(manifest: DownloadManifest | None) -> str | None:
    if manifest is None or manifest.source_meta is None:
        return None
    return manifest.source_meta.etag


def settle_download(path: Path) -> RegenerationResult | None:
    """Fecha um download: compara com a versão anterior e grava o hash normalizado.

    Args:
        path: O arquivo recém-baixado (com o sidecar ao lado).

    Returns:
        RegenerationResult | None: ``None`` quando o arquivo não tem normalizador
        (Parquet, ZIP com vários CSVs, ilegível) ou não existe. Com ``skipped`` os
        bytes novos já foram removidos (o sidecar permanece).
    """
    if not path.is_file():
        return None
    rule = rule_for(path)
    if rule is None:
        return None
    manifest = read_manifest_sidecar(path)
    if manifest is not None and manifest.content_sha256 and manifest.normalizer:
        return None  # já fechado numa execução anterior (o arquivo estava em dia)
    previous = previous_version(path)
    previous_manifest = read_manifest_sidecar(previous) if previous else None

    try:
        with contextlib.ExitStack() as stack:
            new_stream = stack.enter_context(_open_csv(path))
            if new_stream is None:
                return None
            previous_stream = (
                stack.enter_context(_open_csv(previous)) if previous else None
            )
            result = detect_regeneration(
                new_stream,
                rule,
                previous_manifest=previous_manifest,
                previous_source=previous_stream,
                new_sha256=manifest.sha256 if manifest else None,
                new_etag=_etag(manifest),
            )
    except (UnicodeDecodeError, OSError, zipfile.BadZipFile) as exc:
        # Sem comparação confiável, o arquivo fica como veio (nunca se descarta
        # por palpite) e a próxima versão é comparada com ele.
        logger.warning(
            "[regeneracao] %s: comparação impossível (%s); arquivo mantido",
            path.name,
            exc,
        )
        return None

    if manifest is not None:
        metadata = dict(manifest.metadata)
        if result.skipped and previous is not None:
            metadata[REGENERATION_KEY] = "skipped"
            metadata["same_content_as"] = previous.name
        updated = dataclasses.replace(
            manifest,
            content_sha256=result.content_sha256,
            normalizer=result.normalizer,
            metadata=metadata,
        )
        write_manifest_sidecar(path, updated)
    if result.skipped:
        logger.info(
            "[regeneracao] %s regerado sem mudança de dado (%s); versão %s mantida",
            path.name,
            result.reason,
            previous.name if previous else "?",
        )
        path.unlink(missing_ok=True)
    return result
