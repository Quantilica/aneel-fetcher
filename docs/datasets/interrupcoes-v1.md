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
  lake: {estado: so-bruto, particoes: [ano], chave: [], colunas: 18}
  dados_pessoais: nenhum
  eras:
    - {desde: "2017", mudanca: "esquema de 18 colunas, com `numordeminterrupcao` como chave (até 2025)"}
    - {desde: "2026", mudanca: "esquema de 26 colunas e chave `codinterrupcao`; vira o dataset `interrupcoes-v2`"}
  revisado_em: 2026-12-09
  versao_fetcher: 0.1.0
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
| Estado no lake | so-bruto |
| Partições | `ano` |
| Chave | — |
| Colunas | 18 |
| Unidades de medida | — |
| Dados pessoais | nenhum |
| Eras | 2017: esquema de 18 colunas, com `numordeminterrupcao` como chave (até 2025); 2026: esquema de 26 colunas e chave `codinterrupcao`; vira o dataset `interrupcoes-v2` |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Conjunto `interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao` do CKAN, um ZIP por ano (2017 em diante). A fonte publica também um Parquet por ano; o fetcher baixa o ZIP (CSV dentro), que preserva o texto original.
- Fora do `sync` padrão: as interrupções (ordem de 1 a 3 GB por ano em CSV) só são baixadas sob pedido, com `quantilica aneel sync interrupcoes`.
- No bruto: `interrupcoes-v1/interrupcoes-v1_AAAA@AAAAMMDD.zip`; anos até 2025.

## Conteúdo

- Esquema idêntico de 2017 a 2025 (conferido nos cabeçalhos de 2017 e 2025, 18 colunas). O ZIP de 2017, convertido por inteiro em 9/12/2026 (fetcher 0.1.0), tem 3.474.016 linhas, com início de interrupção em todo o ano de 2017, programadas e não programadas. Cada ZIP tem de 78 MB (2017) a 411 MB (2025) compactados; os demais anos não foram convertidos nesta revisão.
- A partir de 2026 o esquema muda; ver `interrupcoes-v2`.

## Variáveis

O conversor normaliza os nomes de coluna (minúsculas, sem acento e sem separadores soltos); a coluna "Na fonte" mostra o nome do CSV da ANEEL. Todas as colunas são gravadas como texto, como a fonte as publica. As descrições seguem o nome da coluna e os valores observados nas amostras de 9/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `datgeracaoconjuntodados` | `DatGeracaoConjuntoDados` | texto | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | todo |
| `ideconjuntounidadeconsumidora` | `IdeConjuntoUnidadeConsumidora` | texto | Identificador do conjunto de unidades consumidoras. | — | todo |
| `dscconjuntounidadeconsumidora` | `DscConjuntoUnidadeConsumidora` | texto | Nome do conjunto de unidades consumidoras. | — | todo |
| `dscalimentadorsubestacao` | `DscAlimentadorSubestacao` | texto | Alimentador da subestação. | — | todo |
| `dscsubestacaodistribuicao` | `DscSubestacaoDistribuicao` | texto | Subestação de distribuição. | — | todo |
| `numordeminterrupcao` | `NumOrdemInterrupcao` | texto | Número de ordem da interrupção (por exemplo, `2025-1`; o formato varia entre anos). | — | todo |
| `dsctipointerrupcao` | `DscTipoInterrupcao` | texto | Tipo da interrupção: Programada ou Não Programada. | — | todo |
| `idemotivointerrupcao` | `IdeMotivoInterrupcao` | texto | Código do motivo da interrupção. | — | todo |
| `datiniciointerrupcao` | `DatInicioInterrupcao` | texto | Início da interrupção (AAAA-MM-DD HH:MM:SS). | — | todo |
| `datfiminterrupcao` | `DatFimInterrupcao` | texto | Fim da interrupção (AAAA-MM-DD HH:MM:SS). | — | todo |
| `dscfatogeradorinterrupcao` | `DscFatoGeradorInterrupcao` | texto | Fato gerador da interrupção, em texto livre (origem, tipo e causa). | — | todo |
| `numniveltensao` | `NumNivelTensao` | texto | Nível de tensão (em volts; na amostra de 2025 aparece `9999`, que parece indicar nível não informado). | — | todo |
| `numunidadeconsumidora` | `NumUnidadeConsumidora` | texto | Número de unidades consumidoras afetadas na linha. | — | todo |
| `numconsumidorconjunto` | `NumConsumidorConjunto` | texto | Número de consumidores do conjunto. | — | todo |
| `numano` | `NumAno` | texto | Ano da interrupção. | — | todo |
| `nomagenteregulado` | `NomAgenteRegulado` | texto | Nome (razão social) da distribuidora. | — | todo |
| `sigagente` | `SigAgente` | texto | Sigla da distribuidora, preenchida com espaços à direita. | — | todo |
| `numcpfcnpj` | `NumCPFCNPJ` | texto | CNPJ da distribuidora (14 dígitos, com zero à esquerda). | — | todo |

## No lake

- Dataset `aneel/interrupcoes-v1`, partição `ano=` (do nome do arquivo).
- Um arquivo de 2026 na pasta `interrupcoes-v1` falha na conversão (a coluna `numordeminterrupcao` não existe nele) em vez de gerar um Parquet com colunas faltando.
- Estado: ainda não há carga completa deste dataset no lake; a página foi conferida contra o cabeçalho e linhas reais da fonte (9/12/2026). O esquema de referência (`<dataset>.schema.json`) e o estado `convertido` entram depois da primeira conversão completa.

## Cuidados de uso

- **Duas eras, dois datasets.** Para uma série de 2017 a hoje, una `interrupcoes-v1` e `interrupcoes-v2` por seleção explícita de colunas: os nomes e o número de colunas diferem.
- **`numniveltensao` igual a 9999** aparece na amostra de 2025 e parece indicar nível não informado; confira com o dicionário oficial.
- **Fato gerador em texto livre**, com variações de grafia entre anos (`INTERNO` e `INTERNA`).

## Exemplos

Interrupções por tipo em 2017.

```python
import duckdb

duckdb.sql("""
    SELECT dsctipointerrupcao AS tipo, count(*) AS linhas
    FROM read_parquet('lake/aneel/interrupcoes-v1/**/*.parquet', hive_partitioning = true)
    WHERE ano = 2017
    GROUP BY 1 ORDER BY 2 DESC
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao
- Dicionários de dados (PDF): um para os dados até dez/2025 e outro para os dados a partir de jan/2026.
