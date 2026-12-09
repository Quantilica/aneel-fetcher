"""Universal Hive Parquet Lake converter for aneel-fetcher.

Cada dataset lê o bruto como texto (``VARCHAR``) e grava **todas** as colunas da
fonte, sem tipar, sem renomear além da normalização de nomes do ``LakeWriter`` e
sem descartar nada (a data de geração, ``DatGeracaoConjuntoDados``, fica). Zeros à
esquerda de CNPJ, o preenchimento de ``SigAgente`` e a vírgula decimal chegam ao
lake como a ANEEL os publica.

Particionamento (norma do lake; as chaves finais são desta fonte):

- ``componentes-tarifarias`` e ``interrupcoes-*``: ``ano=``, do nome do arquivo.
- ``continuidade``: ``decada=`` (``2000``, ``2010``, ``2020``). A fonte publica um
  arquivo por década; dividir por ``AnoIndice`` pede um conversor próprio.
- demais datasets: sem partição. A fonte sobrescreve a tabela inteira a cada
  geração, e o lake guarda a versão vigente (as anteriores ficam no bruto).

Eras de esquema: as interrupções têm um esquema até 2025 (18 colunas, ``-v1``) e
outro a partir de 2026 (26 colunas, chave nova, ``-v2``). São dois datasets, e a
coluna que só existe numa era (``required``) faz um arquivo na pasta errada falhar
alto em vez de sumir com colunas.
"""

from __future__ import annotations

import re
from pathlib import Path

try:
    from quantilica.analytics.lake import DatasetSpec, SpecLakeConverter
    from quantilica.core.lake import (
        Planned,
        file_key,
        partition_types_for,
        select_current,
    )
except ImportError as exc:
    raise ImportError(
        "aneel_fetcher.lake requer o extra 'analysis': "
        "uv add 'aneel-fetcher[analysis]' "
        "--index https://index.quantilica.com/simple/"
    ) from exc

from aneel_fetcher import __version__

SOURCE_ID = "aneel"

_YEAR = re.compile(r"_(\d{4})$")
_SPAN = re.compile(r"_(\d{4})_(\d{4})$")
_RAW_SUFFIXES = frozenset({".csv", ".zip", ".parquet"})


def _ano(path: Path) -> dict[str, str | int | None]:
    found = _YEAR.search(file_key(path))
    if found is None:
        raise ValueError(f"ano ausente no nome do arquivo bruto: {path.name}")
    return {"ano": int(found.group(1))}


def _decada(path: Path) -> dict[str, str | int | None]:
    found = _SPAN.search(file_key(path))
    if found is None:
        raise ValueError(f"faixa de anos ausente no nome do bruto: {path.name}")
    return {"decada": found.group(1)}


def _sem_particao(path: Path) -> dict[str, str | int | None]:
    return {}


#: A coluna de data de geração existe em todas as tabelas do padrão; sua ausência
#: denuncia uma página de erro gravada como CSV.
_STAMP = "datgeracaoconjuntodados"


def _static(dataset_id: str) -> DatasetSpec:
    return DatasetSpec(
        dataset_id,
        (),
        _sem_particao,
        required=(_STAMP,),
    )


SPECS: dict[str, DatasetSpec] = {
    "continuidade": DatasetSpec(
        "continuidade",
        ("decada",),
        _decada,
        members="*.csv",
        required=(_STAMP, "anoindice"),
    ),
    "continuidade-limite": _static("continuidade-limite"),
    "continuidade-atributos": _static("continuidade-atributos"),
    "componentes-tarifarias": DatasetSpec(
        "componentes-tarifarias",
        ("ano",),
        _ano,
        required=(_STAMP, "dsccomponentetarifario"),
    ),
    "bandeiras-acionamento": _static("bandeiras-acionamento"),
    "bandeiras-adicional": _static("bandeiras-adicional"),
    "bandeiras-conta-bandeira": _static("bandeiras-conta-bandeira"),
    "siga-empreendimentos": _static("siga-empreendimentos"),
    "tarifas-distribuidoras": _static("tarifas-distribuidoras"),
    "interrupcoes-v1": DatasetSpec(
        "interrupcoes-v1",
        ("ano",),
        _ano,
        members="*.csv",
        required=(_STAMP, "numordeminterrupcao"),
    ),
    "interrupcoes-v2": DatasetSpec(
        "interrupcoes-v2",
        ("ano",),
        _ano,
        members="*.csv",
        required=(_STAMP, "codinterrupcao"),
    ),
}


#: Tipo declarado de cada chave de partição por dataset (``ano`` é inteiro; as
#: demais, como ``decada``, são ``varchar``), como o ``_dataset.json`` as grava.
PARTITION_TYPES: dict[str, dict[str, str]] = {
    dataset: partition_types_for(spec.partition_keys) for dataset, spec in SPECS.items()
}


class AneelLakeConverter(SpecLakeConverter):
    """Conversor por especificação, com o inventário do bruto."""

    def _raw_files(self, input_dir: Path, dataset_id: str) -> list[Path]:
        folder = input_dir / dataset_id
        if not folder.is_dir():
            return []
        return sorted(
            p
            for p in folder.rglob("*")
            if p.is_file()
            and p.suffix.lower() in _RAW_SUFFIXES
            and not p.name.endswith(".manifest.json")
            and not p.name.startswith(".")
        )

    def inventory(self, input_dir: Path) -> list[Planned]:
        """Um ``Planned`` por arquivo bruto dos datasets deste conversor.

        O arquivo vigente de cada ``file_key`` alimenta o dataset; as versões
        anteriores (``@AAAAMMDD`` menor) vêm como ``superado``. Pastas de datasets
        sob pedido, sem conversor, não entram: não há Parquet esperado delas.
        """
        input_dir = Path(input_dir)
        planned: list[Planned] = []
        for dataset_id in self.datasets():
            files = self._raw_files(input_dir, dataset_id)
            if not files:
                continue
            current = set(select_current(files))
            for path in files:
                if path in current:
                    planned.append(Planned(path, dataset=dataset_id))
                else:
                    planned.append(Planned(path, skip_reason="superado"))
        return planned


converter = AneelLakeConverter(SOURCE_ID, SPECS, version=__version__)
