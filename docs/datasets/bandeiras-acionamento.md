---
dataset:
  id: bandeiras-acionamento
  fonte: aneel
  titulo: "Bandeiras tarifárias acionadas"
  resumo: "Bandeira tarifária acionada em cada mês desde 2015, com o adicional correspondente."
  orgao: Agência Nacional de Energia Elétrica (ANEEL)
  pagina_oficial: https://dadosabertos.aneel.gov.br/dataset/bandeiras-tarifarias
  licenca: "Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br"
  periodicidade: "mensal (arquivo regerado a cada acionamento)"
  cobertura: {inicio: "2015-01", fim: em-curso}
  unidade: "um mês de competência e a bandeira acionada"
  granularidade: {espacial: "Brasil (sem recorte regional)", temporal: "mensal"}
  formato_bruto: "um CSV único; separador ';', UTF-8, fim de linha CRLF, substituído a cada geração"
  lake: {estado: so-bruto, particoes: [], chave: [], colunas: 4}
  unidades_de_medida:
    vlradicionalbandeira: "R$/MWh"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-09
  versao_fetcher: 0.1.0
---

# Bandeiras tarifárias acionadas

## Resumo

Bandeira tarifária acionada em cada mês desde 2015, com o adicional correspondente.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `aneel/bandeiras-acionamento` |
| Órgão | Agência Nacional de Energia Elétrica (ANEEL) |
| Página oficial | https://dadosabertos.aneel.gov.br/dataset/bandeiras-tarifarias |
| Licença | Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br |
| Periodicidade | mensal (arquivo regerado a cada acionamento) |
| Cobertura | 2015-01 a em-curso |
| Unidade (uma linha) | um mês de competência e a bandeira acionada |
| Granularidade | espacial: Brasil (sem recorte regional); temporal: mensal |
| Formato bruto | um CSV único; separador ';', UTF-8, fim de linha CRLF, substituído a cada geração |
| Estado no lake | so-bruto |
| Partições | — |
| Chave | — |
| Colunas | 4 |
| Unidades de medida | `vlradicionalbandeira`: R$/MWh |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Recurso `bandeira-tarifaria-acionamento.csv` do conjunto `bandeiras-tarifarias`.
- No bruto: `bandeiras-acionamento/bandeiras-acionamento@AAAAMMDD.csv`.

## Conteúdo

- Uma linha por mês de competência. Convertida por inteiro em 9/12/2026 (fetcher 0.1.0): 143 linhas, de 2015-01 a 2026-11, com cinco bandeiras (Verde, Amarela, Vermelha P1, Vermelha P2 e Escassez Hídrica).

## Variáveis

O conversor normaliza os nomes de coluna (minúsculas, sem acento e sem separadores soltos); a coluna "Na fonte" mostra o nome do CSV da ANEEL. Todas as colunas são gravadas como texto, como a fonte as publica. As descrições seguem o nome da coluna e os valores observados nas amostras de 9/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `datgeracaoconjuntodados` | `DatGeracaoConjuntoDados` | texto | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | todo |
| `datcompetencia` | `DatCompetencia` | texto | Mês de competência (primeiro dia do mês, AAAA-MM-DD). | — | todo |
| `nombandeiraacionada` | `NomBandeiraAcionada` | texto | Bandeira acionada: Verde, Amarela, Vermelha P1, Vermelha P2 ou Escassez Hídrica. | — | todo |
| `vlradicionalbandeira` | `VlrAdicionalBandeira` | texto | Adicional da bandeira, com vírgula decimal (R$/MWh; a coluna equivalente de `bandeiras-adicional` traz a unidade no próprio nome). | — | todo |

## No lake

- Dataset `aneel/bandeiras-acionamento`, sem partição; a versão vigente substitui a anterior no lake.
- Colunas como texto, nomes normalizados.
- Estado: ainda não há carga completa deste dataset no lake; a página foi conferida contra o cabeçalho e linhas reais da fonte (9/12/2026). O esquema de referência (`<dataset>.schema.json`) e o estado `convertido` entram depois da primeira conversão completa.

## Cuidados de uso

- **Vírgula decimal** em `vlradicionalbandeira`.
- **Confira vazios e zeros** em `vlradicionalbandeira` antes de calcular média.

## Exemplos

Meses por bandeira acionada.

```python
import duckdb

duckdb.sql("""
    SELECT nombandeiraacionada AS bandeira, count(*) AS meses
    FROM read_parquet('lake/aneel/bandeiras-acionamento/*.parquet')
    GROUP BY 1 ORDER BY 2 DESC
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/bandeiras-tarifarias
