---
dataset:
  id: interrupcoes-v1
  fonte: aneel
  titulo: "Interrupções de energia nas redes de distribuição (2017 a 2025)"
  resumo: "Interrupções de fornecimento nas redes das distribuidoras de 2017 a 2025, uma linha por interrupção e conjunto de unidades consumidoras (esquema de 18 colunas)."
  orgao: Agência Nacional de Energia Elétrica (ANEEL)
  pagina_oficial: https://dadosabertos.aneel.gov.br/dataset/interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao
  licenca: "Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br"
  periodicidade: "diária (arquivos regerados em lote)"
  cobertura: {inicio: "2017", fim: "2025"}
  unidade: "uma interrupção do fornecimento em um conjunto de unidades consumidoras"
  granularidade: {espacial: "conjunto de unidades consumidoras e subestação", temporal: "instante de início e fim da interrupção"}
  formato_bruto: "um ZIP por ano com um CSV; separador ';', UTF-8, texto entre aspas, fim de linha CRLF"
  lake: {estado: convertido, particoes: [ano], chave: [], colunas: 17}
  unidades_de_medida:
    nivel_tensao: "V"
    quantidade_unidades_consumidoras: "unidades consumidoras"
    quantidade_consumidores_conjunto: "consumidores"
  dados_pessoais: nenhum
  eras:
    - {desde: "2017", mudanca: "esquema de 18 colunas, com `NumOrdemInterrupcao` como chave (até 2025)"}
    - {desde: "2026", mudanca: "esquema de 26 colunas e chave `CodInterrupcao`; vira o dataset `interrupcoes-v2`"}
  revisado_em: 2026-12-26
  versao_fetcher: 0.2.0
---

# Interrupções de energia nas redes de distribuição (2017 a 2025)

## Resumo

Interrupções de fornecimento nas redes das distribuidoras de 2017 a 2025, uma linha por interrupção e conjunto de unidades consumidoras (esquema de 18 colunas).

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `aneel/interrupcoes-v1` |
| Órgão | Agência Nacional de Energia Elétrica (ANEEL) |
| Página oficial | https://dadosabertos.aneel.gov.br/dataset/interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao |
| Licença | Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br |
| Periodicidade | diária (arquivos regerados em lote) |
| Cobertura | 2017 a 2025 |
| Unidade (uma linha) | uma interrupção do fornecimento em um conjunto de unidades consumidoras |
| Granularidade | espacial: conjunto de unidades consumidoras e subestação; temporal: instante de início e fim da interrupção |
| Formato bruto | um ZIP por ano com um CSV; separador ';', UTF-8, texto entre aspas, fim de linha CRLF |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | — |
| Colunas | 17 |
| Unidades de medida | `nivel_tensao`: V; `quantidade_unidades_consumidoras`: unidades consumidoras; `quantidade_consumidores_conjunto`: consumidores |
| Dados pessoais | nenhum |
| Eras | 2017: esquema de 18 colunas, com `NumOrdemInterrupcao` como chave (até 2025); 2026: esquema de 26 colunas e chave `CodInterrupcao`; vira o dataset `interrupcoes-v2` |
| Revisado em | 2026-12-26 |
| Versão do fetcher | 0.2.0 |

## Origem e coleta

- Conjunto `interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao` do CKAN, um ZIP por ano (2017 em diante). A fonte publica também um Parquet por ano; o fetcher baixa o ZIP (CSV dentro), que preserva o texto original.
- Fora do `sync` padrão: as interrupções (ordem de 1 a 3 GB por ano em CSV) só são baixadas sob pedido, com `quantilica aneel sync interrupcoes`.
- No bruto: `interrupcoes-v1/interrupcoes-v1_AAAA@AAAAMMDD.zip`; anos até 2025.

## Conteúdo

- Esquema idêntico de 2017 a 2025 (conferido nos cabeçalhos de 2017 e 2025, 18 colunas). O ZIP de 2017, convertido por inteiro em 9/12/2026 (fetcher 0.1.0), tem 3.474.016 linhas, com início de interrupção em todo o ano de 2017, programadas e não programadas. Cada ZIP tem de 78 MB (2017) a 411 MB (2025) compactados; os demais anos não foram convertidos nesta revisão.
- A partir de 2026 o esquema muda; ver `interrupcoes-v2`.

## Variáveis

Tabela derivada do contrato de colunas do fetcher: "Coluna no lake" é o nome gravado no Parquet e "Na fonte" o nome no CSV da ANEEL. As descrições seguem o nome da coluna e os valores observados nas amostras de 17/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao_arquivo` | `DatGeracaoConjuntoDados` | data | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | — |
| `codigo_conjunto` | `IdeConjuntoUnidadeConsumidora` | texto | Identificador do conjunto de unidades consumidoras. | — | — |
| `nome_conjunto` | `DscConjuntoUnidadeConsumidora` | texto | Nome do conjunto de unidades consumidoras. | — | — |
| `descricao_alimentador` | `DscAlimentadorSubestacao` | texto | Alimentador da subestação, texto livre que mistura números e códigos (1, 01C4, TQ302). | — | — |
| `descricao_subestacao` | `DscSubestacaoDistribuicao` | texto | Subestação de distribuição, texto livre que mistura siglas e nomes (AAL, CGU, 72850-Realeza(OES)). | — | — |
| `codigo_interrupcao` | `NumOrdemInterrupcao` | texto | Número de ordem da interrupção; o formato varia entre anos (2025-1, 2017-296124, números simples) e aparece NAO INFORMADO em algumas linhas. | — | — |
| `descricao_tipo_interrupcao` | `DscTipoInterrupcao` | texto | Tipo da interrupção: Programada ou Não Programada. | — | — |
| `codigo_motivo_interrupcao` | `IdeMotivoInterrupcao` | texto | Código do motivo da interrupção (de 0 a 6). | — | — |
| `data_hora_inicio_interrupcao` | `DatInicioInterrupcao` | data e hora | Data e hora de início da interrupção, sem fuso, no horário local da distribuidora. | — | — |
| `data_hora_fim_interrupcao` | `DatFimInterrupcao` | data e hora | Data e hora de fim da interrupção, sem fuso, no horário local da distribuidora. | — | — |
| `descricao_fato_gerador` | `DscFatoGeradorInterrupcao` | texto | Fato gerador da interrupção, em texto livre (origem, tipo, causa e detalhe, com variações de grafia entre anos, como INTERNO e INTERNA). | — | — |
| `nivel_tensao` | `NumNivelTensao` | inteiro | Nível de tensão da rede, em volts; 9999 aparece em algumas linhas e parece indicar nível não informado. | V | — |
| `quantidade_unidades_consumidoras` | `NumUnidadeConsumidora` | inteiro | Quantidade de unidades consumidoras afetadas na linha. | unidades consumidoras | — |
| `quantidade_consumidores_conjunto` | `NumConsumidorConjunto` | inteiro | Quantidade de consumidores do conjunto. | consumidores | — |
| `ano` | `NumAno` | inteiro | Ano da interrupção; é o mesmo valor da partição ano (o arquivo é por ano), por isso não é gravado dentro do Parquet. | ano | — |
| `nome_agente` | `NomAgenteRegulado` | texto | Nome (razão social) da distribuidora. | — | — |
| `sigla_agente` | `SigAgente` | texto | Sigla da distribuidora, como a fonte publica (em vários arquivos preenchida com espaços à direita até 20 caracteres; o lake não os apara). | — | — |
| `cnpj` | `NumCPFCNPJ` | texto | CNPJ da distribuidora, 14 dígitos com zero à esquerda, sem máscara. O nome da coluna na fonte admite CPF, mas os valores observados são CNPJ. | — | — |

## No lake

- Dataset `aneel/interrupcoes-v1`, partição `ano=` (do nome do arquivo). `NumAno`, que repete o ano, é a própria partição e não é gravado no Parquet (conferido: igual ao ano do arquivo em todas as linhas).
- Um arquivo de 2026 (26 colunas) na pasta `interrupcoes-v1` falha na conversão (o contrato não declara as colunas dele) em vez de gerar um Parquet com colunas faltando.
- Estado: `convertido` na ficha desde a primeira conversão real, em 2026-12-26 (amostra: o ZIP de 2017, o menor da fonte): 3.474.016 linhas no bruto e 3.474.016 linhas no Parquet, tipos iguais aos do contrato de colunas e o mesmo número de valores não vazios em cada coluna. As colunas e os tipos do Parquet são iguais aos do esquema de referência (`interrupcoes-v1.schema.json`). O lake publicado ainda não inclui este dataset.

## Cuidados de uso

- **Duas eras, dois datasets.** Para uma série de 2017 a hoje, una `interrupcoes-v1` e `interrupcoes-v2` por seleção explícita de colunas: os nomes e o número de colunas diferem.
- **`nivel_tensao` igual a 9999** aparece na amostra de 2025 e parece indicar nível não informado; confira com o dicionário oficial.
- **Fato gerador em texto livre**, com variações de grafia entre anos (`INTERNO` e `INTERNA`).
- **Tipos e falhas.** O Parquet é tipado (veja a tabela Variáveis). Um valor fora do formato do contrato derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- Conversão tipada conferida em 2026-12-17 contra os arquivos reais da fonte (os ZIPs de 2017 (3.474.016 linhas) e de 2025 (19.424.656 linhas) por inteiro): nenhum valor falhou no cast.
- **Linhas repetidas na fonte.** No ZIP de 2017 (conversão de 26/12/2026), 333.652 das 3.474.016 linhas são repetições exatas (descontada a data de geração), cerca de 10%; deduplique antes de contar interrupções. Não se mediu nos demais anos.

## Exemplos

Interrupções por tipo em 2017.

```python
import duckdb

duckdb.sql("""
    SELECT descricao_tipo_interrupcao AS tipo, count(*) AS linhas
    FROM read_parquet('lake/aneel/interrupcoes-v1/**/*.parquet', hive_partitioning = true)
    WHERE ano = 2017
    GROUP BY 1 ORDER BY 2 DESC
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao
- Dicionários de dados (PDF): um para os dados até dez/2025 e outro para os dados a partir de jan/2026.
