---
dataset:
  id: continuidade
  fonte: aneel
  titulo: "Indicadores coletivos de continuidade (DEC e FEC)"
  resumo: "Indicadores de continuidade do fornecimento (DEC, FEC e número de consumidores) por conjunto de unidades consumidoras e período, em formato longo, desde 2000."
  orgao: Agência Nacional de Energia Elétrica (ANEEL)
  pagina_oficial: https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec
  licenca: "Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br"
  periodicidade: "diária (o arquivo é regerado todo dia; os dados mudam por revisão e novos períodos)"
  cobertura: {inicio: "2000", fim: em-curso}
  unidade: "um valor de um indicador, para um conjunto de unidades consumidoras de uma distribuidora, em um período"
  granularidade: {espacial: "conjunto de unidades consumidoras de uma distribuidora", temporal: "mensal (ano e período do ano)"}
  formato_bruto: "um ZIP por década (2000-2009, 2010-2019, 2020-2029) com um CSV; separador ';', UTF-8, texto entre aspas, fim de linha CRLF"
  lake: {estado: convertido, particoes: [decada], chave: [], colunas: 9}
  unidades_de_medida:
    ano_indice: "ano"
    periodo_indice: "período"
    valor_indice_enviado: "DEC em horas, FEC em número de interrupções, NumCon em consumidores (conforme sigla_indicador)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-26
  versao_fetcher: 0.2.0
---

# Indicadores coletivos de continuidade (DEC e FEC)

## Resumo

Indicadores de continuidade do fornecimento (DEC, FEC e número de consumidores) por conjunto de unidades consumidoras e período, em formato longo, desde 2000.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `aneel/continuidade` |
| Órgão | Agência Nacional de Energia Elétrica (ANEEL) |
| Página oficial | https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec |
| Licença | Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br |
| Periodicidade | diária (o arquivo é regerado todo dia; os dados mudam por revisão e novos períodos) |
| Cobertura | 2000 a em-curso |
| Unidade (uma linha) | um valor de um indicador, para um conjunto de unidades consumidoras de uma distribuidora, em um período |
| Granularidade | espacial: conjunto de unidades consumidoras de uma distribuidora; temporal: mensal (ano e período do ano) |
| Formato bruto | um ZIP por década (2000-2009, 2010-2019, 2020-2029) com um CSV; separador ';', UTF-8, texto entre aspas, fim de linha CRLF |
| Estado no lake | convertido |
| Partições | `decada` |
| Chave | — |
| Colunas | 9 |
| Unidades de medida | `ano_indice`: ano; `periodo_indice`: período; `valor_indice_enviado`: DEC em horas, FEC em número de interrupções, NumCon em consumidores (conforme sigla_indicador) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-26 |
| Versão do fetcher | 0.2.0 |

## Origem e coleta

- Conjunto `indicadores-coletivos-de-continuidade-dec-e-fec` do CKAN da ANEEL. A fonte publica o mesmo dado em ZIP e em Parquet; o fetcher baixa o ZIP (o Parquet da ANEEL converte o CNPJ para inteiro e perde o zero à esquerda).
- No bruto, os ZIPs ficam em `continuidade/continuidade_AAAA_AAAA@AAAAMMDD.zip` (década inicial e final, carimbo da data do arquivo na fonte).
- O fetcher descarta a documentação em PDF e os arquivos de compensação, limites e atributos, que são outros datasets (`continuidade-compensacao`, `continuidade-limite`, `continuidade-atributos`).

## Conteúdo

- Formato longo: uma linha por indicador, conjunto e período, com o mesmo esquema de 9 colunas desde 2000.
- O ZIP de 2000-2009, convertido por inteiro em 9/12/2026 (fetcher 0.1.0), tem 3.990.569 linhas, com `ano_indice` de 2000 a 2009 e `periodo_indice` de 1 a 12, para 10.033 conjuntos. Os ZIPs de 2010-2019 e 2020-2029 não foram convertidos nesta revisão.

## Variáveis

Tabela derivada do contrato de colunas do fetcher: "Coluna no lake" é o nome gravado no Parquet e "Na fonte" o nome no CSV da ANEEL. As descrições seguem o nome da coluna e os valores observados nas amostras de 17/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao_arquivo` | `DatGeracaoConjuntoDados` | data | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | — |
| `codigo_conjunto` | `IdeConjUndConsumidoras` | texto | Identificador do conjunto de unidades consumidoras; vazio em cerca de 0,3% das linhas de 2000 a 2009. | — | — |
| `nome_conjunto` | `DscConjUndConsumidoras` | texto | Nome do conjunto de unidades consumidoras; vazio em cerca de 0,3% das linhas de 2000 a 2009. | — | — |
| `sigla_agente` | `SigAgente` | texto | Sigla da distribuidora, como a fonte publica (em vários arquivos preenchida com espaços à direita até 20 caracteres; o lake não os apara). | — | — |
| `cnpj` | `NumCNPJ` | texto | CNPJ da distribuidora, 14 dígitos com zero à esquerda, sem máscara. | — | — |
| `sigla_indicador` | `SigIndicador` | texto | Sigla do indicador: DEC, FEC, suas variantes (DECi, FECi, DECx, FECx, DEC1i, FEC1i e outras), NumCon e NumConsAgt; o significado de cada uma está no dicionário oficial da ANEEL. | — | — |
| `ano_indice` | `AnoIndice` | inteiro | Ano de apuração do indicador. | ano | — |
| `periodo_indice` | `NumPeriodoIndice` | inteiro | Período de apuração dentro do ano, de 1 a 12. | período | — |
| `valor_indice_enviado` | `VlrIndiceEnviado` | decimal | Valor do indicador enviado pela distribuidora, com duas casas decimais; as unidades dos indicadores diferem, então filtre por sigla_indicador antes de agregar. Cerca de 40% dos valores vêm na fonte sem a parte inteira (,64, que é 0,64). | DEC em horas, FEC em número de interrupções, NumCon em consumidores (conforme sigla_indicador) | — |

## No lake

- Dataset `aneel/continuidade`, partição `decada=` (2000, 2010, 2020), do nome do arquivo. A fonte publica um arquivo por década; a divisão por `ano_indice` não é feita no conversor (filtre pela coluna).
- O Parquet é tipado pelo contrato de colunas do fetcher (`contratos/continuidade.columns.toml`), com nomes descritivos em português.
- Colunas que não são texto: datas (`date`): `data_geracao_arquivo`; inteiros (`int32`): `ano_indice`, `periodo_indice`; valores (`decimal(18,2)`): `valor_indice_enviado`.
- As demais colunas (códigos, CNPJ, siglas e descrições) são `string`, com os zeros à esquerda e os espaços que a ANEEL publica; o campo vazio vira nulo. Uma coluna nova na fonte faz a conversão do arquivo falhar até entrar no contrato.
- Estado: `convertido` na ficha desde a primeira conversão real, em 2026-12-26 (amostra: o ZIP de 2000-2009): 3.990.569 linhas no bruto e 3.990.569 linhas no Parquet, tipos iguais aos do contrato de colunas e o mesmo número de valores não vazios em cada coluna. As colunas e os tipos do Parquet são iguais aos do esquema de referência (`continuidade.schema.json`). O lake publicado ainda não inclui este dataset.

## Cuidados de uso

- **`valor_indice_enviado` é `decimal(18,2)`.** A fonte publica muitos valores sem a parte inteira (`,64` é 0,64; no arquivo de 2010-2019, a maior parte) e o conversor os lê; some direto, sem converter texto.
- **`sigla_agente` com espaços à direita.** Aplique `trim` antes de juntar com outras fontes.
- **Misturam-se indicadores de unidades diferentes na mesma coluna** (`valor_indice_enviado`): filtre por `sigla_indicador` antes de agregar.
- **`data_geracao_arquivo` muda todo dia** sem que o dado mude; não use como data do indicador.
- **Linhas repetidas na fonte.** No arquivo de 2000-2009, 3.990.569 linhas se reduzem a 2.588.077 linhas distintas (descontada a data de geração): cerca de 35% são repetições exatas (conversão de 9/12/2026). Deduplique antes de agregar (`SELECT DISTINCT * EXCLUDE (datgeracaoconjuntodados)`).
- **Tipos e falhas.** O Parquet é tipado (veja a tabela Variáveis). Um valor fora do formato do contrato derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- Conversão tipada conferida em 2026-12-17 contra os arquivos reais da fonte (os três ZIPs por inteiro: 2000-2009 com 3.990.569 linhas, 2010-2019 com 14.086.480 e 2020-2029 com 8.797.337): nenhum valor falhou no cast.

## Exemplos

Valor de DEC de uma distribuidora por mês em 2005, sem as linhas repetidas da fonte.

```python
import duckdb

duckdb.sql("""
    SELECT periodo_indice AS mes, sum(valor_indice_enviado) AS soma_dec
    FROM (
        SELECT DISTINCT * EXCLUDE (data_geracao_arquivo)
        FROM read_parquet('lake/aneel/continuidade/**/*.parquet', hive_partitioning = true)
    )
    WHERE sigla_indicador = 'DEC' AND ano_indice = 2005 AND trim(sigla_agente) = 'CEMIG-D'
    GROUP BY 1 ORDER BY 1
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/indicadores-coletivos-de-continuidade-dec-e-fec
- Dicionário de dados (PDF) publicado com o conjunto.
