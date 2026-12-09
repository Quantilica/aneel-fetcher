---
dataset:
  id: continuidade-atributos
  fonte: aneel
  titulo: "Atributos dos conjuntos de unidades consumidoras"
  resumo: "Atributos anuais dos conjuntos de unidades consumidoras (por exemplo, área e extensão de rede), em formato longo."
  orgao: Agência Nacional de Energia Elétrica (ANEEL)
  pagina_oficial: https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec
  licenca: "Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br"
  periodicidade: "diária (arquivo regerado todo dia)"
  cobertura: {inicio: "2008", fim: "2014"}
  unidade: "o valor de um atributo de um conjunto, em um período"
  granularidade: {espacial: "conjunto de unidades consumidoras de uma distribuidora", temporal: "anual ou mensal (ano e período)"}
  formato_bruto: "um CSV único; separador ';', UTF-8, texto entre aspas, fim de linha CRLF, substituído a cada geração"
  lake: {estado: so-bruto, particoes: [], chave: [], colunas: 9}
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-09
  versao_fetcher: 0.1.0
---

# Atributos dos conjuntos de unidades consumidoras

## Resumo

Atributos anuais dos conjuntos de unidades consumidoras (por exemplo, área e extensão de rede), em formato longo.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `aneel/continuidade-atributos` |
| Órgão | Agência Nacional de Energia Elétrica (ANEEL) |
| Página oficial | https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec |
| Licença | Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br |
| Periodicidade | diária (arquivo regerado todo dia) |
| Cobertura | 2008 a 2014 |
| Unidade (uma linha) | o valor de um atributo de um conjunto, em um período |
| Granularidade | espacial: conjunto de unidades consumidoras de uma distribuidora; temporal: anual ou mensal (ano e período) |
| Formato bruto | um CSV único; separador ';', UTF-8, texto entre aspas, fim de linha CRLF, substituído a cada geração |
| Estado no lake | so-bruto |
| Partições | — |
| Chave | — |
| Colunas | 9 |
| Unidades de medida | — |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Recurso `indicadores-continuidade-coletivos-atributos.csv` do conjunto `indicadores-coletivos-de-continuidade-dec-e-fec`.
- No bruto: `continuidade-atributos/continuidade-atributos@AAAAMMDD.csv`.

## Conteúdo

- Mesmo esquema de 9 colunas dos indicadores de continuidade, com `sigindicador` de atributo. Convertida por inteiro em 9/12/2026 (fetcher 0.1.0): 788.456 linhas, `anoindice` de 2008 a 2014, 22 siglas de atributo, sem linhas repetidas.
- O significado de cada sigla está no dicionário oficial; o fetcher não o baixa.

## Variáveis

O conversor normaliza os nomes de coluna (minúsculas, sem acento e sem separadores soltos); a coluna "Na fonte" mostra o nome do CSV da ANEEL. Todas as colunas são gravadas como texto, como a fonte as publica. As descrições seguem o nome da coluna e os valores observados nas amostras de 9/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `datgeracaoconjuntodados` | `DatGeracaoConjuntoDados` | texto | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | todo |
| `sigagente` | `SigAgente` | texto | Sigla da distribuidora (vazia em algumas linhas; a amostra tem uma com CNPJ de filial). | — | todo |
| `numcnpj` | `NumCNPJ` | texto | CNPJ da distribuidora (14 dígitos, com zero à esquerda). | — | todo |
| `ideconjundconsumidoras` | `IdeConjUndConsumidoras` | texto | Identificador do conjunto de unidades consumidoras. | — | todo |
| `dscconjundconsumidoras` | `DscConjUndConsumidoras` | texto | Nome do conjunto de unidades consumidoras. | — | todo |
| `sigindicador` | `SigIndicador` | texto | Sigla do atributo. A carga traz 22 siglas (por exemplo, `ERP`, `AREA`, `CMM`, `NUCTRU`, `PNIT`, `TSC`); o significado está no dicionário oficial. | — | todo |
| `anoindice` | `AnoIndice` | texto | Ano de referência. | — | todo |
| `numperiodoindice` | `NumPeriodoIndice` | texto | Período dentro do ano. | — | todo |
| `vlrindiceenviado` | `VlrIndiceEnviado` | texto | Valor do atributo enviado pela distribuidora, com vírgula decimal. | — | todo |

## No lake

- Dataset `aneel/continuidade-atributos`, sem partição; guarda a versão vigente.
- Todas as colunas como texto, nomes normalizados.
- Estado: ainda não há carga completa deste dataset no lake; a página foi conferida contra o cabeçalho e linhas reais da fonte (9/12/2026). O esquema de referência (`<dataset>.schema.json`) e o estado `convertido` entram depois da primeira conversão completa.

## Cuidados de uso

- **`sigagente` pode vir vazio** em linhas cujo CNPJ é de outra unidade do mesmo grupo; junte por `numcnpj` com cuidado.
- **Vírgula decimal** em `vlrindiceenviado`.

## Exemplos

Quantos conjuntos têm cada sigla de atributo por ano.

```python
import duckdb

duckdb.sql("""
    SELECT sigindicador, anoindice, count(DISTINCT ideconjundconsumidoras) AS conjuntos
    FROM read_parquet('lake/aneel/continuidade-atributos/*.parquet')
    GROUP BY 1, 2 ORDER BY 2, 1
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec
