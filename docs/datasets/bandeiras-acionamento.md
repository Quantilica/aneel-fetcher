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
    adicional_bandeira: "R$/MWh"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-17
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
| Unidades de medida | `adicional_bandeira`: R$/MWh |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-17 |
| Versão do fetcher | 0.1.0 |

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
| `adicional_bandeira` | `VlrAdicionalBandeira` | texto | Adicional da bandeira, em R$ por MWh, como texto com vírgula decimal (a bandeira Verde vem como ,00, sem parte inteira). | R$/MWh | — |

## No lake

- Dataset `aneel/bandeiras-acionamento`, sem partição; a versão vigente substitui a anterior no lake.
- O Parquet é tipado pelo contrato de colunas do fetcher (`contratos/bandeiras-acionamento.columns.toml`), com nomes descritivos em português.
- Colunas que não são texto: datas (`date`): `data_geracao_arquivo`, `competencia`.
- As demais colunas (códigos, CNPJ, siglas, descrições e os números que o conversor ainda não lê) são `string`, com os zeros à esquerda e os espaços que a ANEEL publica; o campo vazio vira nulo. Uma coluna nova na fonte faz a conversão do arquivo falhar até entrar no contrato.
- Estado: este dataset ainda não está no lake de produção (estado `so-bruto` na ficha); a conversão tipada foi conferida em 2026-12-17 e o esquema de referência (`bandeiras-acionamento.schema.json`) sai dela. O estado passa a `convertido` quando o dataset entrar no lake.

## Cuidados de uso

- **`adicional_bandeira` é texto com vírgula decimal.** A fonte publica `,00` (sem parte inteira) para a bandeira Verde, forma que o conversor ainda não lê; converta com `replace(adicional_bandeira, ',', '.')::DOUBLE` (`.00` vale 0).
- **Confira vazios e zeros** em `adicional_bandeira` antes de calcular média.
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
