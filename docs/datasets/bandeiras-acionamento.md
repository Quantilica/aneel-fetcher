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
  lake: {estado: convertido, particoes: [], chave: [], colunas: 4}
  unidades_de_medida:
    valor_adicional_bandeira: "R$/MWh"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-26
  versao_fetcher: 0.2.0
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
| Estado no lake | convertido |
| Partições | — |
| Chave | — |
| Colunas | 4 |
| Unidades de medida | `valor_adicional_bandeira`: R$/MWh |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-26 |
| Versão do fetcher | 0.2.0 |

## Origem e coleta

- Recurso `bandeira-tarifaria-acionamento.csv` do conjunto `bandeiras-tarifarias`.
- No bruto: `bandeiras-acionamento/bandeiras-acionamento@AAAAMMDD.csv`.

## Conteúdo

- Uma linha por mês de competência. Convertida por inteiro em 9/12/2026 (fetcher 0.1.0): 143 linhas, de 2015-01 a 2026-11, com cinco bandeiras (Verde, Amarela, Vermelha P1, Vermelha P2 e Escassez Hídrica).

## Variáveis

Tabela derivada do contrato de colunas do fetcher: "Coluna no lake" é o nome gravado no Parquet e "Na fonte" o nome no CSV da ANEEL. As descrições seguem o nome da coluna e os valores observados nas amostras de 17/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao_arquivo` | `DatGeracaoConjuntoDados` | data | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | — |
| `competencia` | `DatCompetencia` | data | Mês de competência, no primeiro dia do mês. | — | — |
| `nome_bandeira_acionada` | `NomBandeiraAcionada` | texto | Bandeira tarifária acionada no mês: Verde, Amarela, Vermelha P1, Vermelha P2 ou Escassez Hídrica. | — | — |
| `valor_adicional_bandeira` | `VlrAdicionalBandeira` | decimal | Adicional da bandeira, em R$ por MWh, com duas casas decimais (a bandeira Verde vem como ,00 na fonte, que vale zero). | R$/MWh | — |

## No lake

- Dataset `aneel/bandeiras-acionamento`, sem partição; a versão vigente substitui a anterior no lake.
- O Parquet é tipado pelo contrato de colunas do fetcher (`contratos/bandeiras-acionamento.columns.toml`), com nomes descritivos em português.
- Colunas que não são texto: datas (`date`): `data_geracao_arquivo`, `competencia`; valores em reais (`decimal(18,2)`): `valor_adicional_bandeira`.
- As demais colunas (códigos, CNPJ, siglas e descrições) são `string`, com os zeros à esquerda e os espaços que a ANEEL publica; o campo vazio vira nulo. Uma coluna nova na fonte faz a conversão do arquivo falhar até entrar no contrato.
- Estado: `convertido` na ficha desde a primeira conversão real, em 2026-12-26 (amostra: o arquivo inteiro): 144 linhas no bruto e 144 linhas no Parquet, tipos iguais aos do contrato de colunas e o mesmo número de valores não vazios em cada coluna. As colunas e os tipos do Parquet são iguais aos do esquema de referência (`bandeiras-acionamento.schema.json`). O lake publicado ainda não inclui este dataset.

## Cuidados de uso

- **`valor_adicional_bandeira` é `decimal(18,2)`.** A fonte publica `,00` (sem parte inteira) para a bandeira Verde, que o conversor lê como `0.00`; a bandeira Verde não tem adicional, então o zero é valor real, não ausência.
- **Confira os zeros** em `valor_adicional_bandeira` antes de calcular média: as competências em Verde puxam a média para baixo.
- **Tipos e falhas.** O Parquet é tipado (veja a tabela Variáveis). Um valor fora do formato do contrato derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- Conversão tipada conferida em 2026-12-17 contra os arquivos reais da fonte (o arquivo por inteiro (144 linhas)): nenhum valor falhou no cast.

## Exemplos

Meses por bandeira acionada.

```python
import duckdb

duckdb.sql("""
    SELECT nome_bandeira_acionada AS bandeira, count(*) AS meses
    FROM read_parquet('lake/aneel/bandeiras-acionamento/*.parquet')
    GROUP BY 1 ORDER BY 2 DESC
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/bandeiras-tarifarias
