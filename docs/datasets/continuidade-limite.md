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
  lake: {estado: convertido, particoes: [], chave: [], colunas: 8}
  unidades_de_medida:
    ano_limite_qualidade: "ano"
    valor_limite_indicador: "DEC em horas, FEC em número de interrupções (conforme sigla_indicador)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-26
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
| Estado no lake | convertido |
| Partições | — |
| Chave | — |
| Colunas | 8 |
| Unidades de medida | `ano_limite_qualidade`: ano; `valor_limite_indicador`: DEC em horas, FEC em número de interrupções (conforme sigla_indicador) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-26 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Recurso `indicadores-continuidade-coletivos-limite.csv` do conjunto `indicadores-coletivos-de-continuidade-dec-e-fec` (CSV; o recurso está no DataStore do CKAN, e o fetcher baixa o arquivo).
- No bruto: `continuidade-limite/continuidade-limite@AAAAMMDD.csv`.

## Conteúdo

- Uma tabela única e sem histórico próprio: a ANEEL a sobrescreve a cada geração. Convertida por inteiro em 9/12/2026 (fetcher 0.1.0): 428.210 linhas, `ano_limite_qualidade` de 1990 a 2032 (há limites de anos futuros), indicadores DEC e FEC.

## Variáveis

Tabela derivada do contrato de colunas do fetcher: "Coluna no lake" é o nome gravado no Parquet e "Na fonte" o nome no CSV da ANEEL. As descrições seguem o nome da coluna e os valores observados nas amostras de 17/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao_arquivo` | `DatGeracaoConjuntoDados` | data | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | — |
| `sigla_agente` | `SigAgente` | texto | Sigla da distribuidora, como a fonte publica (em vários arquivos preenchida com espaços à direita até 20 caracteres; o lake não os apara). | — | — |
| `cnpj` | `NumCNPJ` | texto | CNPJ da distribuidora, 14 dígitos com zero à esquerda, sem máscara. | — | — |
| `codigo_conjunto` | `IdeConjUndConsumidoras` | texto | Identificador do conjunto de unidades consumidoras. | — | — |
| `nome_conjunto` | `DscConjUndConsumidoras` | texto | Nome do conjunto de unidades consumidoras. | — | — |
| `sigla_indicador` | `SigIndicador` | texto | Sigla do indicador a que o limite se aplica: DEC ou FEC. | — | — |
| `ano_limite_qualidade` | `AnoLimiteQualidade` | inteiro | Ano a que o limite se aplica; vai até anos futuros (2032 na versão de 2026-12-05). | ano | — |
| `valor_limite_indicador` | `VlrLimite` | decimal | Valor do limite, com duas casas decimais (em geral inteiro com dois zeros, como 8,00; poucas linhas vêm na fonte sem a parte inteira). | DEC em horas, FEC em número de interrupções (conforme sigla_indicador) | — |

## No lake

- Dataset `aneel/continuidade-limite`, sem partição; o lake guarda a versão vigente do arquivo (as anteriores ficam no bruto).
- O Parquet é tipado pelo contrato de colunas do fetcher (`contratos/continuidade-limite.columns.toml`), com nomes descritivos em português.
- Colunas que não são texto: datas (`date`): `data_geracao_arquivo`; inteiros (`int32`): `ano_limite_qualidade`; valores (`decimal(18,2)`): `valor_limite_indicador`.
- As demais colunas (códigos, CNPJ, siglas e descrições) são `string`, com os zeros à esquerda e os espaços que a ANEEL publica; o campo vazio vira nulo. Uma coluna nova na fonte faz a conversão do arquivo falhar até entrar no contrato.
- Estado: `convertido` na ficha desde a primeira conversão real, em 2026-12-26 (amostra: o arquivo inteiro): 428.210 linhas no bruto e 428.210 linhas no Parquet, tipos iguais aos do contrato de colunas e o mesmo número de valores não vazios em cada coluna. As colunas e os tipos do Parquet são iguais aos do esquema de referência (`continuidade-limite.schema.json`). O lake publicado ainda não inclui este dataset.

## Cuidados de uso

- **Linhas repetidas na fonte**: 428.210 linhas se reduzem a 263.401 distintas (descontada a data de geração), cerca de 38% de repetições exatas (conversão de 9/12/2026). Deduplique antes de contar conjuntos.
- **Anos futuros**: `ano_limite_qualidade` vai até 2032; filtre pelo ano de interesse.
- **`sigla_agente` com espaços à direita**: use `trim`.
- **`valor_limite_indicador` é `decimal(18,2)`.** Poucas linhas (24 em 428.210) vêm sem a parte inteira (`,88`) e o conversor as lê como 0,88.
- **Tipos e falhas.** O Parquet é tipado (veja a tabela Variáveis). Um valor fora do formato do contrato derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- Conversão tipada conferida em 2026-12-17 contra os arquivos reais da fonte (o arquivo por inteiro (428.210 linhas)): nenhum valor falhou no cast.

## Exemplos

Limite de DEC dos conjuntos de uma distribuidora, no ano mais recente.

```python
import duckdb

duckdb.sql("""
    SELECT DISTINCT trim(sigla_agente) AS agente, nome_conjunto AS conjunto, ano_limite_qualidade AS ano, valor_limite_indicador
    FROM read_parquet('lake/aneel/continuidade-limite/*.parquet')
    WHERE sigla_indicador = 'DEC' AND ano_limite_qualidade = 2012
    ORDER BY 1, 2 LIMIT 10
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec
