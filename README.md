# aneel-fetcher

[![CI](https://github.com/Quantilica/aneel-fetcher/actions/workflows/test.yml/badge.svg)](https://github.com/Quantilica/aneel-fetcher/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

Coletor e conversor Lake Hive para dados abertos da **Agência Nacional de Energia Elétrica (ANEEL)** (`aneel`), parte do ecossistema [Quantilica](https://quantilica.com).

O portal de dados abertos da ANEEL (CKAN) publica 72 conjuntos e 634 recursos sobre distribuição, tarifas e geração de energia elétrica. O fetcher lista todos, baixa **uma representação por conteúdo** e converte os conjuntos principais para o lake em Parquet, sem descartar nem alterar colunas.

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
# Catálogo completo do portal, com o que o fetcher baixa marcado
quantilica aneel list
quantilica aneel list --baixaveis --tier padrao
quantilica aneel list componentes-tarifarias

# Verificar o que mudou na fonte
quantilica aneel check

# Baixar o conjunto padrão (os 9 grupos abaixo)
quantilica aneel sync -o /data/aneel

# Baixar só um grupo, ou o que é sob pedido
quantilica aneel sync componentes-tarifarias -o /data/aneel
quantilica aneel sync interrupcoes -o /data/aneel
quantilica aneel sync beneficiarios-da-cde -o /data/aneel   # cerca de 33 GB (pasta beneficiarios-cde)

# Converter o acervo bruto para o Universal Hive Parquet Lake
quantilica aneel convert -i /data/aneel -o /data/lake
```

## O que é baixado

`sync` sem argumentos baixa o conjunto **padrão**. O que é **sob pedido** aparece no `list`, mas só é baixado quando pedido (`sync interrupcoes`, `sync pedido`, `sync tudo` ou o nome do conjunto no CKAN). O resto (PDF, XML, JSON, gêmeos em outro formato e atalhos externos) fica só catalogado.

| Dataset do lake | Origem no CKAN | Camada |
|---|---|---|
| `continuidade` | indicadores DEC e FEC, um ZIP por década | padrão |
| `continuidade-limite`, `continuidade-atributos` | limites e atributos dos conjuntos | padrão |
| `componentes-tarifarias` | um CSV por ano, de 2012 em diante | padrão |
| `tarifas-distribuidoras` | tarifas homologadas das distribuidoras | padrão |
| `bandeiras-acionamento`, `bandeiras-adicional`, `bandeiras-conta-bandeira` | bandeiras tarifárias | padrão |
| `siga-empreendimentos` | empreendimentos de geração (retrato diário) | padrão |
| `interrupcoes-v1`, `interrupcoes-v2` | interrupções, um ZIP por ano; o esquema muda em 2026 | sob pedido |
| os demais conjuntos | beneficiários da CDE, MMGD, SAMP, ocorrências emergenciais etc. | sob pedido (sem conversor) |

No bruto, cada dataset ocupa uma pasta de mesmo nome e o arquivo começa pelo nome da pasta (`componentes-tarifarias/componentes-tarifarias_2025@AAAAMMDD.zip`). Nos conjuntos sob pedido sem regra própria, o nome da pasta é o do conjunto no CKAN sem artigos, preposições, o nome da fonte e anos (`beneficiarios-da-cde` vira `beneficiarios-cde`), e o nome do arquivo remoto entra depois da pasta (`beneficiarios-cde_cde-beneficiarios-rede-basica-2017@AAAAMMDD.csv`). O nome original do conjunto continua valendo no `sync` e no `list`.

## Escolha do formato

O mesmo dado sai em CSV, ZIP e Parquet (e, às vezes, XML e JSON). O fetcher baixa um só, na ordem **ZIP, CSV, Parquet**. O Parquet da ANEEL converte identificadores para inteiro (`NumCPFCNPJ` e `NumCNPJDistribuidora` perdem o zero à esquerda) e converte datas, então o texto do CSV é o que o lake preserva. O custo é o tamanho: os CSV anuais de `componentes-tarifarias` somam 5,4 GB, contra cerca de 80 MB do Parquet.

## Cortesia com o portal

O portal recusa conexões TLS por alguns minutos depois de cerca de 140 requisições seguidas, e responde `429` com uma página HTML. O fetcher usa o cliente padrão do ecossistema com uma política por host: uma requisição a cada 2 s, no máximo 2 conexões simultâneas e pausa do host inteiro (com recuo exponencial) num `429`. Cerca de uma dúzia de recursos redirecionam para a própria URL (por exemplo `tarifasocial.csv`); o fetcher corta o laço na primeira volta e os trata como mortos na fonte.

## Arquivos regerados sem mudança

Vários CSV são regerados todo dia: a coluna `DatGeracaoConjuntoDados` e o `ETag` mudam, os dados não. Depois de cada download o fetcher compara o hash do conteúdo sem essa coluna com o da versão anterior; se só o carimbo mudou, descarta a versão nova (o bruto guarda só as versões com dado novo) e o `convert` pula o arquivo.

## Documentação dos dados

O que cada dataset contém, de onde vem, como chega ao lake e os cuidados de uso: [docs/README.md](docs/README.md).

## Desenvolvimento

```bash
git clone https://github.com/Quantilica/aneel-fetcher.git
cd aneel-fetcher
uv sync --extra analysis --group dev
uv run pytest
```

## Changelog

Veja [CHANGELOG.md](CHANGELOG.md).

## Licença

Distribuído sob licença MIT. Consulte [LICENSE](LICENSE) para mais detalhes.
