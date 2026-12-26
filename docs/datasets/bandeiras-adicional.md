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
  lake: {estado: convertido, particoes: [], chave: [], colunas: 5}
  unidades_de_medida:
    valor_adicional_bandeira: "R$/MWh"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-26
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
| Estado no lake | convertido |
| Partições | — |
| Chave | — |
| Colunas | 5 |
| Unidades de medida | `valor_adicional_bandeira`: R$/MWh |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-26 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Recurso `bandeira-tarifaria-adicional.csv` do conjunto `bandeiras-tarifarias`.
- No bruto: `bandeiras-adicional/bandeiras-adicional@AAAAMMDD.csv`.

## Conteúdo

- Tabela de referência. Convertida por inteiro em 9/12/2026 (fetcher 0.1.0): 27 linhas, vigências de 2015-03-02 a 2024-04-01, para as bandeiras Amarela, Vermelha P1, Vermelha P2 e Escassez Hídrica (a Verde não tem adicional).

## Variáveis

Tabela derivada do contrato de colunas do fetcher: "Coluna no lake" é o nome gravado no Parquet e "Na fonte" o nome no CSV da ANEEL. As descrições seguem o nome da coluna e os valores observados nas amostras de 17/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao_arquivo` | `DatGeracaoConjuntoDados` | data | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | — |
| `descricao_resolucao` | `DscResolucao` | texto | Resolução homologatória que fixou o adicional (por exemplo, REH nº 1.859/2015). | — | — |
| `data_vigencia` | `DatVigencia` | data | Data de início da vigência do adicional. | — | — |
| `nome_bandeira_acionada` | `NomBandeiraAcionada` | texto | Bandeira tarifária a que o adicional se refere. | — | — |
| `valor_adicional_bandeira` | `VlrAdicionalBandeiraRSMWh` | decimal | Adicional da bandeira, em R$ por MWh, com duas casas decimais. | R$/MWh | — |

## No lake

- Dataset `aneel/bandeiras-adicional`, sem partição.
- O Parquet é tipado pelo contrato de colunas do fetcher (`contratos/bandeiras-adicional.columns.toml`), com nomes descritivos em português.
- Colunas que não são texto: datas (`date`): `data_geracao_arquivo`, `data_vigencia`; valores em reais (`decimal`): `valor_adicional_bandeira`.
- As demais colunas (códigos, CNPJ, siglas e descrições) são `string`, com os zeros à esquerda e os espaços que a ANEEL publica; o campo vazio vira nulo. Uma coluna nova na fonte faz a conversão do arquivo falhar até entrar no contrato.
- Estado: `convertido` na ficha desde a primeira conversão real, em 2026-12-26 (amostra: o arquivo inteiro): 27 linhas no bruto e 27 linhas no Parquet, tipos iguais aos do contrato de colunas e o mesmo número de valores não vazios em cada coluna. As colunas e os tipos do Parquet são iguais aos do esquema de referência (`bandeiras-adicional.schema.json`). O lake publicado ainda não inclui este dataset.

## Cuidados de uso

- **O adicional vale a partir de `data_vigencia`** até a próxima resolução; para ligar a um mês, use a vigência mais recente que não ultrapasse o mês.
- **`valor_adicional_bandeira` é `decimal`** com duas casas, em R$/MWh: some e compare sem converter.
- **Tipos e falhas.** O Parquet é tipado (veja a tabela Variáveis). Um valor fora do formato do contrato derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- Conversão tipada conferida em 2026-12-17 contra os arquivos reais da fonte (o arquivo por inteiro (27 linhas)): nenhum valor falhou no cast.

## Exemplos

Adicional vigente de cada bandeira na resolução mais recente.

```python
import duckdb

duckdb.sql("""
    SELECT nome_bandeira_acionada AS bandeira, data_vigencia, valor_adicional_bandeira AS adicional
    FROM read_parquet('lake/aneel/bandeiras-adicional/*.parquet')
    QUALIFY data_vigencia = max(data_vigencia) OVER ()
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/bandeiras-tarifarias
