---
dataset:
  id: bandeiras-adicional
  fonte: aneel
  titulo: "Adicional das bandeiras tarifárias"
  resumo: "Valor do adicional de cada bandeira tarifária por resolução homologatória, em R$/MWh."
  orgao: Agência Nacional de Energia Elétrica (ANEEL)
  pagina_oficial: https://dadosabertos.aneel.gov.br/dataset/bandeiras-tarifarias
  licenca: "Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br"
  periodicidade: "irregular (muda a cada resolução)"
  cobertura: {inicio: "2015-03", fim: em-curso}
  unidade: "o adicional de uma bandeira em uma resolução"
  granularidade: {espacial: "Brasil (sem recorte regional)", temporal: "vigência da resolução"}
  formato_bruto: "um CSV único; separador ';', UTF-8, fim de linha CRLF, substituído a cada geração"
  lake: {estado: so-bruto, particoes: [], chave: [], colunas: 5}
  unidades_de_medida:
    vlradicionalbandeirarsmwh: "R$/MWh"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-09
  versao_fetcher: 0.1.0
---

# Adicional das bandeiras tarifárias

## Resumo

Valor do adicional de cada bandeira tarifária por resolução homologatória, em R$/MWh.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `aneel/bandeiras-adicional` |
| Órgão | Agência Nacional de Energia Elétrica (ANEEL) |
| Página oficial | https://dadosabertos.aneel.gov.br/dataset/bandeiras-tarifarias |
| Licença | Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br |
| Periodicidade | irregular (muda a cada resolução) |
| Cobertura | 2015-03 a em-curso |
| Unidade (uma linha) | o adicional de uma bandeira em uma resolução |
| Granularidade | espacial: Brasil (sem recorte regional); temporal: vigência da resolução |
| Formato bruto | um CSV único; separador ';', UTF-8, fim de linha CRLF, substituído a cada geração |
| Estado no lake | so-bruto |
| Partições | — |
| Chave | — |
| Colunas | 5 |
| Unidades de medida | `vlradicionalbandeirarsmwh`: R$/MWh |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Recurso `bandeira-tarifaria-adicional.csv` do conjunto `bandeiras-tarifarias`.
- No bruto: `bandeiras-adicional/bandeiras-adicional@AAAAMMDD.csv`.

## Conteúdo

- Tabela de referência. Convertida por inteiro em 9/12/2026 (fetcher 0.1.0): 27 linhas, vigências de 2015-03-02 a 2024-04-01, para as bandeiras Amarela, Vermelha P1, Vermelha P2 e Escassez Hídrica (a Verde não tem adicional).

## Variáveis

O conversor normaliza os nomes de coluna (minúsculas, sem acento e sem separadores soltos); a coluna "Na fonte" mostra o nome do CSV da ANEEL. Todas as colunas são gravadas como texto, como a fonte as publica. As descrições seguem o nome da coluna e os valores observados nas amostras de 9/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `datgeracaoconjuntodados` | `DatGeracaoConjuntoDados` | texto | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | todo |
| `dscresolucao` | `DscResolucao` | texto | Resolução homologatória que fixou o adicional (por exemplo, `REH nº 1.859/2015`). | — | todo |
| `datvigencia` | `DatVigencia` | texto | Início da vigência (AAAA-MM-DD). | — | todo |
| `nombandeiraacionada` | `NomBandeiraAcionada` | texto | Bandeira a que o adicional se refere. | — | todo |
| `vlradicionalbandeirarsmwh` | `VlrAdicionalBandeiraRSMWh` | texto | Adicional em R$/MWh, com vírgula decimal. | — | todo |

## No lake

- Dataset `aneel/bandeiras-adicional`, sem partição.
- Colunas como texto, nomes normalizados.
- Estado: ainda não há carga completa deste dataset no lake; a página foi conferida contra o cabeçalho e linhas reais da fonte (9/12/2026). O esquema de referência (`<dataset>.schema.json`) e o estado `convertido` entram depois da primeira conversão completa.

## Cuidados de uso

- **O adicional vale a partir de `datvigencia`** até a próxima resolução; para ligar a um mês, use a vigência mais recente que não ultrapasse o mês.
- **Vírgula decimal.**

## Exemplos

Adicional vigente de cada bandeira na resolução mais recente.

```python
import duckdb

duckdb.sql("""
    SELECT nombandeiraacionada AS bandeira, datvigencia, vlradicionalbandeirarsmwh AS adicional
    FROM read_parquet('lake/aneel/bandeiras-adicional/*.parquet')
    QUALIFY datvigencia = max(datvigencia) OVER ()
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/bandeiras-tarifarias
