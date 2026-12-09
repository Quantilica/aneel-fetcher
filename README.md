# aneel-fetcher

[![CI](https://github.com/Quantilica/aneel-fetcher/actions/workflows/test.yml/badge.svg)](https://github.com/Quantilica/aneel-fetcher/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

Coletor e conversor Lake Hive para dados abertos de **Agência Nacional de Energia Elétrica (ANEEL)** (`aneel`), parte do ecossistema [Quantilica](https://quantilica.com).

## Instalação

### Via CLI Quantilica (recomendado)

```bash
quantilica install aneel
```

Para instalar com suporte à conversão Parquet Lake:

```bash
quantilica install aneel --extra analysis
```

### Como biblioteca Python

```bash
uv add aneel-fetcher --index https://index.quantilica.com/simple/
```

Com o extra de análise analítica:

```bash
uv add 'aneel-fetcher[analysis]' --index https://index.quantilica.com/simple/
```

### Verificar a procedência

Os wheels e sdists das releases têm atestação de build (SLSA, assinada pelo workflow de release deste repositório). Para conferir um arquivo baixado:

```bash
gh attestation verify <arquivo>.whl --repo Quantilica/aneel-fetcher
```

## Uso via CLI

```bash
# Listar conjuntos disponíveis
quantilica aneel list

# Verificar novos arquivos e frescor
quantilica aneel check

# Sincronizar arquivos para o diretório local bruto
quantilica aneel sync -o /data/aneel

# Converter acervo bruto para o Universal Hive Parquet Lake
quantilica aneel convert /data/aneel /data/lake
```

## Licença

Distribuído sob licença MIT. Consulte [LICENSE](LICENSE) para mais detalhes.
