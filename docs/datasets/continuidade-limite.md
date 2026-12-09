---
dataset:
  id: continuidade-limite
  fonte: aneel
  titulo: "Limites de DEC e FEC por conjunto"
  resumo: "Limites regulatórios anuais de DEC e FEC de cada conjunto de unidades consumidoras."
  orgao: Agência Nacional de Energia Elétrica (ANEEL)
  pagina_oficial: https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec
  licenca: "Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br"
  periodicidade: "diária (arquivo regerado todo dia)"
  cobertura: {inicio: "1990", fim: em-curso}
  unidade: "o limite de um indicador, para um conjunto, em um ano"
  granularidade: {espacial: "conjunto de unidades consumidoras de uma distribuidora", temporal: "anual"}
  formato_bruto: "um CSV único; separador ';', UTF-8, texto entre aspas, fim de linha CRLF, substituído a cada geração"
  lake: {estado: so-bruto, particoes: [], chave: [], colunas: 8}
  unidades_de_medida:
    vlrlimite: "DEC em horas, FEC em número de interrupções (conforme sigindicador)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-09
  versao_fetcher: 0.1.0
---

# Limites de DEC e FEC por conjunto

## Resumo

Limites regulatórios anuais de DEC e FEC de cada conjunto de unidades consumidoras.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `aneel/continuidade-limite` |
| Órgão | Agência Nacional de Energia Elétrica (ANEEL) |
| Página oficial | https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec |
| Licença | Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br |
| Periodicidade | diária (arquivo regerado todo dia) |
| Cobertura | 1990 a em-curso |
| Unidade (uma linha) | o limite de um indicador, para um conjunto, em um ano |
| Granularidade | espacial: conjunto de unidades consumidoras de uma distribuidora; temporal: anual |
| Formato bruto | um CSV único; separador ';', UTF-8, texto entre aspas, fim de linha CRLF, substituído a cada geração |
| Estado no lake | so-bruto |
| Partições | — |
| Chave | — |
| Colunas | 8 |
| Unidades de medida | `vlrlimite`: DEC em horas, FEC em número de interrupções (conforme sigindicador) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Recurso `indicadores-continuidade-coletivos-limite.csv` do conjunto `indicadores-coletivos-de-continuidade-dec-e-fec` (CSV; o recurso está no DataStore do CKAN, e o fetcher baixa o arquivo).
- No bruto: `continuidade-limite/continuidade-limite@AAAAMMDD.csv`.

## Conteúdo

- Uma tabela única e sem histórico próprio: a ANEEL a sobrescreve a cada geração. Convertida por inteiro em 9/12/2026 (fetcher 0.1.0): 428.210 linhas, `anolimitequalidade` de 1990 a 2032 (há limites de anos futuros), indicadores DEC e FEC.

## Variáveis

O conversor normaliza os nomes de coluna (minúsculas, sem acento e sem separadores soltos); a coluna "Na fonte" mostra o nome do CSV da ANEEL. Todas as colunas são gravadas como texto, como a fonte as publica. As descrições seguem o nome da coluna e os valores observados nas amostras de 9/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `datgeracaoconjuntodados` | `DatGeracaoConjuntoDados` | texto | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | todo |
| `sigagente` | `SigAgente` | texto | Sigla da distribuidora, preenchida com espaços à direita. | — | todo |
| `numcnpj` | `NumCNPJ` | texto | CNPJ da distribuidora (14 dígitos, com zero à esquerda). | — | todo |
| `ideconjundconsumidoras` | `IdeConjUndConsumidoras` | texto | Identificador do conjunto de unidades consumidoras. | — | todo |
| `dscconjundconsumidoras` | `DscConjUndConsumidoras` | texto | Nome do conjunto de unidades consumidoras. | — | todo |
| `sigindicador` | `SigIndicador` | texto | Sigla do indicador (DEC ou FEC). | — | todo |
| `anolimitequalidade` | `AnoLimiteQualidade` | texto | Ano a que o limite se aplica. | — | todo |
| `vlrlimite` | `VlrLimite` | texto | Valor do limite, com vírgula decimal. | — | todo |

## No lake

- Dataset `aneel/continuidade-limite`, sem partição; o lake guarda a versão vigente do arquivo (as anteriores ficam no bruto).
- Todas as colunas como texto, nomes normalizados.
- Estado: ainda não há carga completa deste dataset no lake; a página foi conferida contra o cabeçalho e linhas reais da fonte (9/12/2026). O esquema de referência (`<dataset>.schema.json`) e o estado `convertido` entram depois da primeira conversão completa.

## Cuidados de uso

- **Linhas repetidas na fonte**: 428.210 linhas se reduzem a 263.401 distintas (descontada a data de geração), cerca de 38% de repetições exatas (conversão de 9/12/2026). Deduplique antes de contar conjuntos.
- **Anos futuros**: `anolimitequalidade` vai até 2032; filtre pelo ano de interesse.
- **`sigagente` com espaços à direita**: use `trim`.
- **Vírgula decimal** em `vlrlimite`.

## Exemplos

Limite de DEC dos conjuntos de uma distribuidora, no ano mais recente.

```python
import duckdb

duckdb.sql("""
    SELECT DISTINCT trim(sigagente) AS agente, dscconjundconsumidoras AS conjunto, anolimitequalidade AS ano, vlrlimite
    FROM read_parquet('lake/aneel/continuidade-limite/*.parquet')
    WHERE sigindicador = 'DEC' AND anolimitequalidade = '2024'
    ORDER BY 1, 2 LIMIT 10
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec
