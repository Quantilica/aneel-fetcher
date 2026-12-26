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
  lake: {estado: convertido, particoes: [], chave: [], colunas: 9}
  unidades_de_medida:
    ano_indice: "ano"
    periodo_indice: "período"
    valor_indice_enviado: "conforme sigla_indicador"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-26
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
| Estado no lake | convertido |
| Partições | — |
| Chave | — |
| Colunas | 9 |
| Unidades de medida | `ano_indice`: ano; `periodo_indice`: período; `valor_indice_enviado`: conforme sigla_indicador |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-26 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Recurso `indicadores-continuidade-coletivos-atributos.csv` do conjunto `indicadores-coletivos-de-continuidade-dec-e-fec`.
- No bruto: `continuidade-atributos/continuidade-atributos@AAAAMMDD.csv`.

## Conteúdo

- Mesmo esquema de 9 colunas dos indicadores de continuidade, com `sigla_indicador` de atributo. Convertida por inteiro em 9/12/2026 (fetcher 0.1.0): 788.456 linhas, `ano_indice` de 2008 a 2014, 22 siglas de atributo, sem linhas repetidas.
- O significado de cada sigla está no dicionário oficial; o fetcher não o baixa.

## Variáveis

Tabela derivada do contrato de colunas do fetcher: "Coluna no lake" é o nome gravado no Parquet e "Na fonte" o nome no CSV da ANEEL. As descrições seguem o nome da coluna e os valores observados nas amostras de 17/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao_arquivo` | `DatGeracaoConjuntoDados` | data | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | — |
| `sigla_agente` | `SigAgente` | texto | Sigla da distribuidora, como a fonte publica (em vários arquivos preenchida com espaços à direita até 20 caracteres; o lake não os apara). Vazia em algumas linhas, cujo CNPJ é de outra unidade do mesmo grupo. | — | — |
| `cnpj` | `NumCNPJ` | texto | CNPJ da distribuidora, 14 dígitos com zero à esquerda, sem máscara. Vazio em poucas linhas. | — | — |
| `codigo_conjunto` | `IdeConjUndConsumidoras` | texto | Identificador do conjunto de unidades consumidoras. | — | — |
| `nome_conjunto` | `DscConjUndConsumidoras` | texto | Nome do conjunto de unidades consumidoras. | — | — |
| `sigla_indicador` | `SigIndicador` | texto | Sigla do atributo do conjunto (22 siglas, por exemplo ERP, AREA, CMM, NUCTRU, PNIT, TSC); o significado está no dicionário oficial da ANEEL. | — | — |
| `ano_indice` | `AnoIndice` | inteiro | Ano de referência do atributo. | ano | — |
| `periodo_indice` | `NumPeriodoIndice` | inteiro | Período dentro do ano (de 1 a 4 nesta tabela). | período | — |
| `valor_indice_enviado` | `VlrIndiceEnviado` | decimal | Valor do atributo enviado pela distribuidora, com duas casas decimais; parte dos valores vem na fonte sem a parte inteira (,00). | conforme sigla_indicador | — |

## No lake

- Dataset `aneel/continuidade-atributos`, sem partição; guarda a versão vigente.
- O Parquet é tipado pelo contrato de colunas do fetcher (`contratos/continuidade-atributos.columns.toml`), com nomes descritivos em português.
- Colunas que não são texto: datas (`date`): `data_geracao_arquivo`; inteiros (`int32`): `ano_indice`, `periodo_indice`; valores (`decimal(18,2)`): `valor_indice_enviado`.
- As demais colunas (códigos, CNPJ, siglas e descrições) são `string`, com os zeros à esquerda e os espaços que a ANEEL publica; o campo vazio vira nulo. Uma coluna nova na fonte faz a conversão do arquivo falhar até entrar no contrato.
- Estado: `convertido` na ficha desde a primeira conversão real, em 2026-12-26 (amostra: o arquivo inteiro): 788.456 linhas no bruto e 788.456 linhas no Parquet, tipos iguais aos do contrato de colunas, o mesmo número de valores não vazios e o mesmo comprimento total de texto em cada coluna, e os 929 apóstrofos do bruto preservados no Parquet. As colunas e os tipos do Parquet são iguais aos do esquema de referência (`continuidade-atributos.schema.json`). O conversor declara o dialeto de aspas do CSV (aspas duplas, aspa dobrada como escape), para o leitor não depender do detector de dialeto do DuckDB, que descartaria o apóstrofo do texto. O lake publicado ainda não inclui este dataset.

## Cuidados de uso

- **`sigla_agente` pode vir vazio** em linhas cujo CNPJ é de outra unidade do mesmo grupo; junte por `cnpj` com cuidado.
- **`valor_indice_enviado` é `decimal(18,2)`.** Parte dos valores vem sem a parte inteira (`,00`, que é 0) e o conversor os lê; as unidades diferem por `sigla_indicador`, então filtre o indicador antes de agregar.
- **Tipos e falhas.** O Parquet é tipado (veja a tabela Variáveis). Um valor fora do formato do contrato derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- Conversão tipada conferida em 2026-12-17 contra os arquivos reais da fonte (o arquivo por inteiro (788.456 linhas)): nenhum valor falhou no cast.

## Exemplos

Quantos conjuntos têm cada sigla de atributo por ano.

```python
import duckdb

duckdb.sql("""
    SELECT sigla_indicador, ano_indice, count(DISTINCT codigo_conjunto) AS conjuntos
    FROM read_parquet('lake/aneel/continuidade-atributos/*.parquet')
    GROUP BY 1, 2 ORDER BY 2, 1
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec
