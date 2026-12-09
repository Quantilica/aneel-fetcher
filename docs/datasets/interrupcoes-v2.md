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
  lake: {estado: so-bruto, particoes: [ano], chave: [], colunas: 26}
  dados_pessoais: nenhum
  eras:
    - {desde: "2026", mudanca: "esquema de 26 colunas e chave `codinterrupcao` (antes, 18 colunas)"}
  revisado_em: 2026-12-09
  versao_fetcher: 0.1.0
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
| Estado no lake | so-bruto |
| Partições | `ano` |
| Chave | — |
| Colunas | 26 |
| Unidades de medida | — |
| Dados pessoais | nenhum |
| Eras | 2026: esquema de 26 colunas e chave `codinterrupcao` (antes, 18 colunas) |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Conjunto `interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao` do CKAN, um ZIP por ano (2017 em diante). A fonte publica também um Parquet por ano; o fetcher baixa o ZIP (CSV dentro), que preserva o texto original.
- Fora do `sync` padrão: as interrupções (ordem de 1 a 3 GB por ano em CSV) só são baixadas sob pedido, com `quantilica aneel sync interrupcoes`.
- No bruto: `interrupcoes-v2/interrupcoes-v2_AAAA@AAAAMMDD.zip`; anos de 2026 em diante.

## Conteúdo

- Esquema de 26 colunas (conferido no cabeçalho do ZIP de 2026 em 9/12/2026), com dois dicionários de dados (antes e depois de jan/2026).
- O ZIP de 2026 tinha 265 MB compactados em 9/12/2026.

## Variáveis

O conversor normaliza os nomes de coluna (minúsculas, sem acento e sem separadores soltos); a coluna "Na fonte" mostra o nome do CSV da ANEEL. Todas as colunas são gravadas como texto, como a fonte as publica. As descrições seguem o nome da coluna e os valores observados nas amostras de 9/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `datgeracaoconjuntodados` | `DatGeracaoConjuntoDados` | texto | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | todo |
| `numcnpjdistribuidora` | `NumCNPJDistribuidora` | texto | CNPJ da distribuidora (14 dígitos, com zero à esquerda). | — | todo |
| `nomagente` | `NomAgente` | texto | Nome (razão social) da distribuidora. | — | todo |
| `sigagente` | `SigAgente` | texto | Sigla da distribuidora, preenchida com espaços à direita. | — | todo |
| `codmunicipioibge` | `CodMunicipioIBGE` | texto | Código IBGE do município (7 dígitos). | — | todo |
| `codinterrupcao` | `CodInterrupcao` | texto | Código da interrupção (chave da era; por exemplo, `691266503_055`). | — | todo |
| `codevento` | `CodEvento` | texto | Código do evento (vazio em parte das linhas). | — | todo |
| `codocorrencia` | `CodOcorrencia` | texto | Código da ocorrência. | — | todo |
| `codconjunidadeconsumidora` | `CodConjUnidadeConsumidora` | texto | Código do conjunto de unidades consumidoras. | — | todo |
| `dscconjuntounidadeconsumidora` | `DscConjuntoUnidadeConsumidora` | texto | Nome do conjunto de unidades consumidoras. | — | todo |
| `codalimentador` | `CodAlimentador` | texto | Código do alimentador. | — | todo |
| `codsubestacao` | `CodSubestacao` | texto | Código da subestação (vazio em parte das linhas). | — | todo |
| `anocompetencia` | `AnoCompetencia` | texto | Ano de competência. | — | todo |
| `mescompetencia` | `MesCompetencia` | texto | Mês de competência (1 a 12). | — | todo |
| `dsclocalizacaointerrupcao` | `DscLocalizacaoInterrupcao` | texto | Localização da interrupção (por exemplo, Área Rural). | — | todo |
| `dscmotivoexpurgo` | `DscMotivoExpurgo` | texto | Motivo de expurgo (por exemplo, `Não houve Expurgo`). | — | todo |
| `datiniciointerrupcao` | `DatInicioInterrupcao` | texto | Início da interrupção (AAAA-MM-DD HH:MM:SS). | — | todo |
| `datfiminterrupcao` | `DatFimInterrupcao` | texto | Fim da interrupção (AAAA-MM-DD HH:MM:SS). | — | todo |
| `dscfatogeradororigem` | `DscFatoGeradorOrigem` | texto | Origem do fato gerador (por exemplo, Interna). | — | todo |
| `dscfatogeradortipo` | `DscFatoGeradorTipo` | texto | Tipo do fato gerador (por exemplo, Não Programada). | — | todo |
| `dscfatogeradorcausa` | `DscFatoGeradorCausa` | texto | Causa do fato gerador (por exemplo, Próprias do Sistema). | — | todo |
| `dscfatogeradordetalhe` | `DscFatoGeradorDetalhe` | texto | Detalhe do fato gerador. | — | todo |
| `numniveltensao` | `NumNivelTensao` | texto | Nível de tensão (`23100` na amostra, em volts). | — | todo |
| `qtdconsumidoresafetados` | `QtdConsumidoresAfetados` | texto | Consumidores afetados pela interrupção. | — | todo |
| `qtdconsumidoresativos` | `QtdConsumidoresAtivos` | texto | Consumidores ativos do conjunto. | — | todo |
| `dsctipoelementointerrompido` | `DscTipoElementoInterrompido` | texto | Tipo do elemento interrompido (por exemplo, Religador). | — | todo |

## No lake

- Dataset `aneel/interrupcoes-v2`, partição `ano=`.
- Um arquivo do esquema antigo na pasta `interrupcoes-v2` falha na conversão (a coluna `codinterrupcao` não existe nele).
- Estado: ainda não há carga completa deste dataset no lake; a página foi conferida contra o cabeçalho e linhas reais da fonte (9/12/2026). O esquema de referência (`<dataset>.schema.json`) e o estado `convertido` entram depois da primeira conversão completa.

## Cuidados de uso

- **Não é continuação direta de `interrupcoes-v1`**: as chaves e os campos mudaram; não faça `UNION` sem mapear as colunas.
- **Campos vazios** em `codevento` e `codsubestacao`.

## Exemplos

Interrupções por origem do fato gerador em 2026.

```python
import duckdb

duckdb.sql("""
    SELECT dscfatogeradororigem AS origem, count(*) AS linhas
    FROM read_parquet('lake/aneel/interrupcoes-v2/**/*.parquet', hive_partitioning = true)
    WHERE ano = 2026
    GROUP BY 1 ORDER BY 2 DESC
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/interrupcoes-de-energia-eletrica-nas-redes-de-distribuicao
