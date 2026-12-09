---
dataset:
  id: continuidade
  fonte: aneel
  titulo: "Indicadores coletivos de continuidade (DEC e FEC)"
  resumo: "Indicadores de continuidade do fornecimento (DEC, FEC e número de consumidores) por conjunto de unidades consumidoras e período, em formato longo, desde 2000."
  orgao: Agência Nacional de Energia Elétrica (ANEEL)
  pagina_oficial: https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec
  licenca: "Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br"
  periodicidade: "diária (o arquivo é regerado todo dia; os dados mudam por revisão e novos períodos)"
  cobertura: {inicio: "2000", fim: em-curso}
  unidade: "um valor de um indicador, para um conjunto de unidades consumidoras de uma distribuidora, em um período"
  granularidade: {espacial: "conjunto de unidades consumidoras de uma distribuidora", temporal: "mensal (ano e período do ano)"}
  formato_bruto: "um ZIP por década (2000-2009, 2010-2019, 2020-2029) com um CSV; separador ';', UTF-8, texto entre aspas, fim de linha CRLF"
  lake: {estado: so-bruto, particoes: [decada], chave: [], colunas: 9}
  unidades_de_medida:
    vlrindiceenviado: "DEC em horas, FEC em número de interrupções, NumCon em consumidores (conforme sigindicador)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-09
  versao_fetcher: 0.1.0
---

# Indicadores coletivos de continuidade (DEC e FEC)

## Resumo

Indicadores de continuidade do fornecimento (DEC, FEC e número de consumidores) por conjunto de unidades consumidoras e período, em formato longo, desde 2000.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `aneel/continuidade` |
| Órgão | Agência Nacional de Energia Elétrica (ANEEL) |
| Página oficial | https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec |
| Licença | Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br |
| Periodicidade | diária (o arquivo é regerado todo dia; os dados mudam por revisão e novos períodos) |
| Cobertura | 2000 a em-curso |
| Unidade (uma linha) | um valor de um indicador, para um conjunto de unidades consumidoras de uma distribuidora, em um período |
| Granularidade | espacial: conjunto de unidades consumidoras de uma distribuidora; temporal: mensal (ano e período do ano) |
| Formato bruto | um ZIP por década (2000-2009, 2010-2019, 2020-2029) com um CSV; separador ';', UTF-8, texto entre aspas, fim de linha CRLF |
| Estado no lake | so-bruto |
| Partições | `decada` |
| Chave | — |
| Colunas | 9 |
| Unidades de medida | `vlrindiceenviado`: DEC em horas, FEC em número de interrupções, NumCon em consumidores (conforme sigindicador) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Conjunto `indicadores-coletivos-de-continuidade-dec-e-fec` do CKAN da ANEEL. A fonte publica o mesmo dado em ZIP e em Parquet; o fetcher baixa o ZIP (o Parquet da ANEEL converte o CNPJ para inteiro e perde o zero à esquerda).
- No bruto, os ZIPs ficam em `continuidade/continuidade_AAAA_AAAA@AAAAMMDD.zip` (década inicial e final, carimbo da data do arquivo na fonte).
- O fetcher descarta a documentação em PDF e os arquivos de compensação, limites e atributos, que são outros datasets (`continuidade-compensacao`, `continuidade-limite`, `continuidade-atributos`).

## Conteúdo

- Formato longo: uma linha por indicador, conjunto e período, com o mesmo esquema de 9 colunas desde 2000.
- O ZIP de 2000-2009 tem 31.287 linhas de dados nas amostras gravadas em 9/12/2026 (arquivo inteiro não baixado nesta revisão); a cobertura anunciada vai de 2000 ao ano corrente.

## Variáveis

O conversor normaliza os nomes de coluna (minúsculas, sem acento e sem separadores soltos); a coluna "Na fonte" mostra o nome do CSV da ANEEL. Todas as colunas são gravadas como texto, como a fonte as publica. As descrições seguem o nome da coluna e os valores observados nas amostras de 9/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `datgeracaoconjuntodados` | `DatGeracaoConjuntoDados` | texto | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | todo |
| `ideconjundconsumidoras` | `IdeConjUndConsumidoras` | texto | Identificador do conjunto de unidades consumidoras. | — | todo |
| `dscconjundconsumidoras` | `DscConjUndConsumidoras` | texto | Nome do conjunto de unidades consumidoras. | — | todo |
| `sigagente` | `SigAgente` | texto | Sigla da distribuidora; preenchida com espaços à direita até 20 caracteres. | — | todo |
| `numcnpj` | `NumCNPJ` | texto | CNPJ da distribuidora (14 dígitos, com zero à esquerda). | — | todo |
| `sigindicador` | `SigIndicador` | texto | Sigla do indicador. Valores observados: DEC, FEC e NumCon. | — | todo |
| `anoindice` | `AnoIndice` | texto | Ano de apuração. | — | todo |
| `numperiodoindice` | `NumPeriodoIndice` | texto | Período de apuração dentro do ano (nas amostras, de 1 a 12). | — | todo |
| `vlrindiceenviado` | `VlrIndiceEnviado` | texto | Valor do indicador enviado pela distribuidora, com vírgula decimal; alguns valores vêm sem a parte inteira (`,64`). | — | todo |

## No lake

- Dataset `aneel/continuidade`, partição `decada=` (2000, 2010, 2020), do nome do arquivo. A fonte publica um arquivo por década; a divisão por `anoindice` não é feita no conversor (filtre pela coluna).
- Todas as colunas entram como texto, sem renomear além da normalização de nomes (minúsculas, sem acento); zeros à esquerda, espaços e vírgula decimal ficam como na fonte.
- Estado: ainda não há carga completa deste dataset no lake; a página foi conferida contra o cabeçalho e linhas reais da fonte (9/12/2026). O esquema de referência (`<dataset>.schema.json`) e o estado `convertido` entram depois da primeira conversão completa.

## Cuidados de uso

- **Números como texto com vírgula decimal.** Converta com `replace(',', '.')` antes de somar; valores como `,64` têm a parte inteira omitida (zero).
- **`sigagente` com espaços à direita.** Aplique `trim` antes de juntar com outras fontes.
- **Misturam-se indicadores de unidades diferentes na mesma coluna** (`vlrindiceenviado`): filtre por `sigindicador` antes de agregar.
- **`datgeracaoconjuntodados` muda todo dia** sem que o dado mude; não use como data do indicador.

## Exemplos

DEC médio anual por distribuidora em 2023 (valores com vírgula decimal).

```python
import duckdb

duckdb.sql("""
    SELECT trim(sigagente) AS agente, anoindice, round(sum(replace(vlrindiceenviado, ',', '.')::DOUBLE), 1) AS soma_dec
    FROM read_parquet('lake/aneel/continuidade/**/*.parquet', hive_partitioning = true)
    WHERE sigindicador = 'DEC' AND anoindice = '2023'
    GROUP BY 1, 2 ORDER BY 3 DESC LIMIT 10
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec
- Dicionário de dados (PDF) publicado com o conjunto.
