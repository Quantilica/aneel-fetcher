---
dataset:
  id: interrupcoes-v2
  fonte: aneel
  titulo: "Interrupções de energia nas redes de distribuição (2026 em diante)"
  resumo: "Interrupções de fornecimento nas redes das distribuidoras a partir de 2026, no esquema novo de 26 colunas."
  orgao: Agência Nacional de Energia Elétrica (ANEEL)
  pagina_oficial: https://dadosabertos.aneel.gov.br/dataset/interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao
  licenca: "Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br"
  periodicidade: "diária (arquivo do ano corrente regerado)"
  cobertura: {inicio: "2026", fim: em-curso}
  unidade: "uma interrupção do fornecimento (código de interrupção) em um conjunto de unidades consumidoras"
  granularidade: {espacial: "município, conjunto, alimentador e subestação", temporal: "instante de início e fim da interrupção"}
  formato_bruto: "um ZIP por ano com um CSV; separador ';', UTF-8, texto entre aspas, fim de linha CRLF"
  lake: {estado: convertido, particoes: [ano], chave: [], colunas: 25}
  unidades_de_medida:
    mes: "mês"
    nivel_tensao: "V"
    quantidade_consumidores_afetados: "consumidores"
    quantidade_consumidores_ativos: "consumidores"
  dados_pessoais: nenhum
  eras:
    - {desde: "2026", mudanca: "esquema de 26 colunas e chave `CodInterrupcao` (antes, 18 colunas)"}
  revisado_em: 2026-12-26
  versao_fetcher: 0.2.0
---

# Interrupções de energia nas redes de distribuição (2026 em diante)

## Resumo

Interrupções de fornecimento nas redes das distribuidoras a partir de 2026, no esquema novo de 26 colunas.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `aneel/interrupcoes-v2` |
| Órgão | Agência Nacional de Energia Elétrica (ANEEL) |
| Página oficial | https://dadosabertos.aneel.gov.br/dataset/interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao |
| Licença | Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br |
| Periodicidade | diária (arquivo do ano corrente regerado) |
| Cobertura | 2026 a em-curso |
| Unidade (uma linha) | uma interrupção do fornecimento (código de interrupção) em um conjunto de unidades consumidoras |
| Granularidade | espacial: município, conjunto, alimentador e subestação; temporal: instante de início e fim da interrupção |
| Formato bruto | um ZIP por ano com um CSV; separador ';', UTF-8, texto entre aspas, fim de linha CRLF |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | — |
| Colunas | 25 |
| Unidades de medida | `mes`: mês; `nivel_tensao`: V; `quantidade_consumidores_afetados`: consumidores; `quantidade_consumidores_ativos`: consumidores |
| Dados pessoais | nenhum |
| Eras | 2026: esquema de 26 colunas e chave `CodInterrupcao` (antes, 18 colunas) |
| Revisado em | 2026-12-26 |
| Versão do fetcher | 0.2.0 |

## Origem e coleta

- Conjunto `interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao` do CKAN, um ZIP por ano (2017 em diante). A fonte publica também um Parquet por ano; o fetcher baixa o ZIP (CSV dentro), que preserva o texto original.
- Fora do `sync` padrão: as interrupções (ordem de 1 a 3 GB por ano em CSV) só são baixadas sob pedido, com `quantilica aneel sync interrupcoes`.
- No bruto: `interrupcoes-v2/interrupcoes-v2_AAAA@AAAAMMDD.zip`; anos de 2026 em diante.

## Conteúdo

- Esquema de 26 colunas (conferido no cabeçalho do ZIP de 2026 em 9/12/2026), com dois dicionários de dados (antes e depois de jan/2026).
- O ZIP de 2026 tinha 265 MB compactados em 9/12/2026.

## Variáveis

Tabela derivada do contrato de colunas do fetcher: "Coluna no lake" é o nome gravado no Parquet e "Na fonte" o nome no CSV da ANEEL. As descrições seguem o nome da coluna e os valores observados nas amostras de 17/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao_arquivo` | `DatGeracaoConjuntoDados` | data | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | — |
| `cnpj` | `NumCNPJDistribuidora` | texto | CNPJ da distribuidora, 14 dígitos com zero à esquerda, sem máscara. | — | — |
| `nome_agente` | `NomAgente` | texto | Nome (razão social) da distribuidora. | — | — |
| `sigla_agente` | `SigAgente` | texto | Sigla da distribuidora, como a fonte publica (em vários arquivos preenchida com espaços à direita até 20 caracteres; o lake não os apara). | — | — |
| `codigo_municipio_ibge` | `CodMunicipioIBGE` | texto | Código IBGE do município (7 dígitos). | — | — |
| `codigo_interrupcao` | `CodInterrupcao` | texto | Código da interrupção, chave desta era (por exemplo 691266503_055 ou 2026-12220-1). | — | — |
| `codigo_evento` | `CodEvento` | texto | Código do evento, texto livre (inclui NA e N/A); vazio em parte das linhas. | — | — |
| `codigo_ocorrencia` | `CodOcorrencia` | texto | Código da ocorrência; mistura números, letras (M, P) e valores em notação científica (2,02642E+13) que a distribuidora enviou desfigurados. | — | — |
| `codigo_conjunto` | `CodConjUnidadeConsumidora` | texto | Código do conjunto de unidades consumidoras. | — | — |
| `nome_conjunto` | `DscConjuntoUnidadeConsumidora` | texto | Nome do conjunto de unidades consumidoras. | — | — |
| `codigo_alimentador` | `CodAlimentador` | texto | Código do alimentador, texto que mistura números e códigos (1, 01C1). | — | — |
| `codigo_subestacao` | `CodSubestacao` | texto | Código da subestação; vazio em parte das linhas. | — | — |
| `ano` | `AnoCompetencia` | inteiro | Ano de competência; é o mesmo valor da partição ano (o arquivo é por ano), por isso não é gravado dentro do Parquet. | ano | — |
| `mes` | `MesCompetencia` | inteiro | Mês de competência (1 a 12). | mês | — |
| `descricao_localizacao` | `DscLocalizacaoInterrupcao` | texto | Localização da interrupção: Área Urbana ou Área Rural. | — | — |
| `descricao_motivo_expurgo` | `DscMotivoExpurgo` | texto | Motivo de expurgo da interrupção do cálculo dos indicadores (por exemplo, Não houve Expurgo). | — | — |
| `data_hora_inicio_interrupcao` | `DatInicioInterrupcao` | data e hora | Data e hora de início da interrupção, sem fuso, no horário local da distribuidora; vazia em cerca de 0,2% das linhas. | — | — |
| `data_hora_fim_interrupcao` | `DatFimInterrupcao` | data e hora | Data e hora de fim da interrupção, sem fuso, no horário local da distribuidora; vazia em cerca de 0,2% das linhas. | — | — |
| `descricao_fato_gerador_origem` | `DscFatoGeradorOrigem` | texto | Origem do fato gerador: Interna ou Externa. | — | — |
| `descricao_fato_gerador_tipo` | `DscFatoGeradorTipo` | texto | Tipo do fato gerador: Programada ou Não Programada. | — | — |
| `descricao_fato_gerador_causa` | `DscFatoGeradorCausa` | texto | Causa do fato gerador (por exemplo Próprias do Sistema, Meio Ambiente, Terceiros). | — | — |
| `descricao_fato_gerador_detalhe` | `DscFatoGeradorDetalhe` | texto | Detalhe do fato gerador (por exemplo Falha de material ou equipamento, Vento). | — | — |
| `nivel_tensao` | `NumNivelTensao` | inteiro | Nível de tensão da rede, em volts; vazio em cerca de 6% das linhas. | V | — |
| `quantidade_consumidores_afetados` | `QtdConsumidoresAfetados` | inteiro | Quantidade de consumidores afetados pela interrupção. | consumidores | — |
| `quantidade_consumidores_ativos` | `QtdConsumidoresAtivos` | inteiro | Quantidade de consumidores ativos do conjunto. | consumidores | — |
| `descricao_tipo_elemento_interrompido` | `DscTipoElementoInterrompido` | texto | Tipo do elemento interrompido (por exemplo Transformador, Chave Fusível, Religador). | — | — |

## No lake

- Dataset `aneel/interrupcoes-v2`, partição `ano=`. `AnoCompetencia`, que repete o ano, é a própria partição e não é gravado no Parquet (igual ao ano do arquivo em todas as linhas conferidas).
- Um arquivo do esquema antigo (18 colunas) na pasta `interrupcoes-v2` falha na conversão (o contrato não declara as colunas dele).
- Estado: `convertido` na ficha desde a primeira conversão real, em 2026-12-26 (amostra: o ZIP de 2026, o único desta era): 8.802.960 linhas no bruto e 8.802.960 linhas no Parquet, tipos iguais aos do contrato de colunas e o mesmo número de valores não vazios em cada coluna. As colunas e os tipos do Parquet são iguais aos do esquema de referência (`interrupcoes-v2.schema.json`). O lake publicado ainda não inclui este dataset.

## Cuidados de uso

- **Não é continuação direta de `interrupcoes-v1`**: as chaves e os campos mudaram; não faça `UNION` sem mapear as colunas.
- **Campos vazios** em `codigo_evento` e `codigo_subestacao`.
- **Tipos e falhas.** O Parquet é tipado (veja a tabela Variáveis). Um valor fora do formato do contrato derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- Conversão tipada conferida em 2026-12-17 contra os arquivos reais da fonte (o ZIP de 2026 por inteiro (8.802.960 linhas)): nenhum valor falhou no cast.

## Exemplos

Interrupções por origem do fato gerador em 2026.

```python
import duckdb

duckdb.sql("""
    SELECT descricao_fato_gerador_origem AS origem, count(*) AS linhas
    FROM read_parquet('lake/aneel/interrupcoes-v2/**/*.parquet', hive_partitioning = true)
    WHERE ano = 2026
    GROUP BY 1 ORDER BY 2 DESC
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao
