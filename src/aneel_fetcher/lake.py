"""Universal Hive Parquet Lake converter for aneel-fetcher.

O Parquet é tipado (``quantilica.schema_version`` 2). Cada dataset tem um contrato
de colunas, empacotado como ``contratos/<dataset_id>.columns.toml`` e lido por
:func:`contrato`: ele dá o nome da coluna no lake, casa o nome com o cabeçalho do
CSV (``nome_na_fonte``) e diz como cada coluna é lida (datas ``AAAA-MM-DD``,
instantes ISO, números com vírgula decimal, ``Sim``/``Não``). O CSV é lido como
texto e o contrato converte; uma coluna do CSV que o contrato não declara é erro,
e o valor que não converte derruba o arquivo acima da tolerância do contrato.
Nada é descartado (a data de geração, ``DatGeracaoConjuntoDados``, fica). CNPJ e
códigos seguem como texto, com os zeros à esquerda e o preenchimento de
``SigAgente`` que a ANEEL publica.

Os números que a fonte publica sem parte inteira (``,00``) ou em notação
científica com vírgula (``2,5E-2``) ficam como texto: o conversor ainda não os lê.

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
from functools import cache, partial
from importlib import resources
from pathlib import Path

try:
    from quantilica.analytics.lake import (
        ConvertResult,
        DatasetSpec,
        SpecLakeConverter,
    )
    from quantilica.analytics.schema import DataContract
    from quantilica.core.lake import (
        SCHEMA_VERSION,
        DatasetDescriptor,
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

CONTRACTS_PACKAGE = "aneel_fetcher"
CONTRACTS_DIR = "contratos"
CONTRACT_SUFFIX = ".columns.toml"

_YEAR = re.compile(r"_(\d{4})$")
_SPAN = re.compile(r"_(\d{4})_(\d{4})$")
_RAW_SUFFIXES = frozenset({".csv", ".zip", ".parquet"})


@cache
def contrato(dataset_id: str) -> DataContract:
    """Contrato de colunas empacotado de ``dataset_id`` (em cache).

    O contrato é ``contratos/<dataset_id>.columns.toml`` dentro do pacote, lido por
    :mod:`importlib.resources` para funcionar também a partir de um wheel.

    Raises:
        FileNotFoundError: O dataset não tem contrato empacotado.
        ContratoInvalido: O contrato quebra as regras de um contrato tipado.
    """
    recurso = (
        resources.files(CONTRACTS_PACKAGE)
        / CONTRACTS_DIR
        / f"{dataset_id}{CONTRACT_SUFFIX}"
    )
    if not recurso.is_file():
        raise FileNotFoundError(
            f"sem contrato de colunas empacotado para {dataset_id!r}"
        )
    return DataContract.from_toml(recurso.read_text(encoding="utf-8"))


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


def _static(dataset_id: str) -> DatasetSpec:
    return DatasetSpec(
        dataset_id,
        (),
        _sem_particao,
        contract=partial(contrato, dataset_id),
    )


#: A coluna da data de geração (``DatGeracaoConjuntoDados``) existe em todas as
#: tabelas do padrão, e a era de cada dataset tem uma coluna-chave: as que o contrato
#: marca ``obrigatoria`` denunciam uma página de erro gravada como CSV ou um arquivo
#: na pasta da outra era.
SPECS: dict[str, DatasetSpec] = {
    "continuidade": DatasetSpec(
        "continuidade",
        ("decada",),
        _decada,
        members="*.csv",
        contract=partial(contrato, "continuidade"),
    ),
    "continuidade-limite": _static("continuidade-limite"),
    "continuidade-atributos": _static("continuidade-atributos"),
    "componentes-tarifarias": DatasetSpec(
        "componentes-tarifarias",
        ("ano",),
        _ano,
        contract=partial(contrato, "componentes-tarifarias"),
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
        contract=partial(contrato, "interrupcoes-v1"),
    ),
    "interrupcoes-v2": DatasetSpec(
        "interrupcoes-v2",
        ("ano",),
        _ano,
        members="*.csv",
        contract=partial(contrato, "interrupcoes-v2"),
    ),
}


#: Tipo declarado de cada chave de partição por dataset (``ano`` é inteiro; as
#: demais, como ``decada``, são ``varchar``), como o ``_dataset.json`` as grava.
PARTITION_TYPES: dict[str, dict[str, str]] = {
    dataset: partition_types_for(spec.partition_keys) for dataset, spec in SPECS.items()
}


class AneelLakeConverter(SpecLakeConverter):
    """Conversor por especificação, com o inventário do bruto."""

    def convert(
        self,
        input_dir: Path | str,
        lake_dir: Path | str,
        *,
        datasets: list[str] | None = None,
        force: bool = False,
        if_converter_older: bool | None = None,
    ) -> ConvertResult:
        """Converte e marca o descritor de cada dataset com o ``schema_version``.

        O conversor por especificação do ``quantilica-analytics`` grava o ``Parquet``
        tipado, mas ainda não preenche ``schema_version`` no ``_dataset.json``.
        PENDENTE (release): remover o carimbo quando o motor o preencher.
        """
        resultado = super().convert(
            input_dir,
            lake_dir,
            datasets=datasets,
            force=force,
            if_converter_older=if_converter_older,
        )
        for dataset_id in datasets or self.datasets():
            pasta = Path(lake_dir) / SOURCE_ID / dataset_id
            if not (pasta / "_dataset.json").is_file():
                continue
            descritor = DatasetDescriptor.load(pasta)
            if descritor.schema_version != SCHEMA_VERSION:
                descritor.schema_version = SCHEMA_VERSION
                descritor.save(pasta)
        return resultado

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
