---
dataset:
  id: componentes-tarifarias
  fonte: aneel
  titulo: "Componentes tarifárias"
  resumo: "Valores das componentes das tarifas homologadas das distribuidoras (TUSD, TE e encargos), por resolução homologatória e classe de consumo, de 2012 em diante."
  orgao: Agência Nacional de Energia Elétrica (ANEEL)
  pagina_oficial: https://dadosabertos.aneel.gov.br/dataset/componentes-tarifarias
  licenca: "Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br"
  periodicidade: "diária (os arquivos do ano corrente são regerados todo dia; os anos fechados, em lote)"
  cobertura: {inicio: "2012", fim: em-curso}
  unidade: "o valor de uma componente tarifária, para uma distribuidora, um período de vigência e uma combinação de classe, modalidade e posto"
  granularidade: {espacial: "distribuidora", temporal: "vigência da tarifa (data inicial e final)"}
  formato_bruto: "um CSV por ano; separador ';', UTF-8, texto entre aspas, fim de linha CRLF, vírgula decimal (os arquivos de 2012 a 2026 conferidos em 2026-12-17 usam vírgula)"
  lake: {estado: so-bruto, particoes: [ano], chave: [], colunas: 17}
  unidades_de_medida:
    componente_tarifario_valor: "conforme descricao_unidade (por exemplo, R$/MWh)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-17
  versao_fetcher: 0.1.0
---

# Componentes tarifárias

## Resumo

Valores das componentes das tarifas homologadas das distribuidoras (TUSD, TE e encargos), por resolução homologatória e classe de consumo, de 2012 em diante.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `aneel/componentes-tarifarias` |
| Órgão | Agência Nacional de Energia Elétrica (ANEEL) |
| Página oficial | https://dadosabertos.aneel.gov.br/dataset/componentes-tarifarias |
| Licença | Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br |
| Periodicidade | diária (os arquivos do ano corrente são regerados todo dia; os anos fechados, em lote) |
| Cobertura | 2012 a em-curso |
| Unidade (uma linha) | o valor de uma componente tarifária, para uma distribuidora, um período de vigência e uma combinação de classe, modalidade e posto |
| Granularidade | espacial: distribuidora; temporal: vigência da tarifa (data inicial e final) |
| Formato bruto | um CSV por ano; separador ';', UTF-8, texto entre aspas, fim de linha CRLF, vírgula decimal (os arquivos de 2012 a 2026 conferidos em 2026-12-17 usam vírgula) |
| Estado no lake | so-bruto |
| Partições | `ano` |
| Chave | — |
| Colunas | 17 |
| Unidades de medida | `componente_tarifario_valor`: conforme descricao_unidade (por exemplo, R$/MWh) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-17 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Conjunto `componentes-tarifarias` do CKAN da ANEEL, um CSV por ano (2012 a 2026). A fonte publica também um Parquet por ano, 50 a 100 vezes menor, mas o Parquet converte `NumCPFCNPJ` para inteiro e perde o zero à esquerda; o fetcher baixa o CSV.
- No bruto: `componentes-tarifarias/componentes-tarifarias_AAAA@AAAAMMDD.csv`. A coluna de data de geração muda a cada regeração: o fetcher compara o conteúdo sem essa coluna e descarta a versão nova quando só o carimbo mudou.

## Conteúdo

- Os CSV anuais somam 5,4 GB declarados no CKAN (de 200 MB a 878 MB cada). O arquivo de 2013, convertido por inteiro em 9/12/2026 (fetcher 0.1.0), tem 733.654 linhas, 41 componentes tarifárias e vigências de 2013-02-03 a 2015-02-03; o de 2026 tem 1.585.716 linhas (conforme o Parquet gêmeo declarado no CKAN). Os demais anos não foram convertidos nesta revisão.
- O esquema tem 17 colunas. A sondagem de 29/10/2026 registrou o mesmo esquema em todos os anos; nesta revisão só o cabeçalho de 2026 foi conferido. Os arquivos de 2012 a 2024 têm a mesma data de modificação no CKAN (21/11/2026, regeração em lote).

## Variáveis

Tabela derivada do contrato de colunas do fetcher: "Coluna no lake" é o nome gravado no Parquet e "Na fonte" o nome no CSV da ANEEL. As descrições seguem o nome da coluna e os valores observados nas amostras de 17/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao_arquivo` | `DatGeracaoConjuntoDados` | data | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | — |
| `descricao_resolucao_homologatoria` | `DscResolucaoHomologatoria` | texto | Resolução homologatória que fixou a tarifa. | — | — |
| `sigla_agente` | `SigNomeAgente` | texto | Sigla ou nome da distribuidora, como a fonte publica. | — | — |
| `cnpj` | `NumCPFCNPJ` | texto | CNPJ da distribuidora, 14 dígitos com zero à esquerda, sem máscara. O nome da coluna na fonte admite CPF, mas os valores observados são CNPJ. | — | — |
| `data_inicio_vigencia` | `DatInicioVigencia` | data | Início da vigência da tarifa. | — | — |
| `data_fim_vigencia` | `DatFimVigencia` | data | Fim da vigência da tarifa. | — | — |
| `descricao_base_tarifaria` | `DscBaseTarifaria` | texto | Base tarifária: Base Econômica, Tarifa de Aplicação ou CVA. | — | — |
| `codigo_subgrupo_tarifario` | `DscSubGrupoTarifario` | texto | Subgrupo tarifário (por exemplo A2, A3a, A4, B1, B2). | — | — |
| `descricao_modalidade_tarifaria` | `DscModalidadeTarifaria` | texto | Modalidade tarifária (por exemplo Azul, Verde, Branca, Convencional). | — | — |
| `descricao_classe_consumidor` | `DscClasseConsumidor` | texto | Classe do consumidor (por exemplo Residencial, Rural); Não se aplica quando não há. | — | — |
| `descricao_subclasse_consumidor` | `DscSubClasseConsumidor` | texto | Subclasse do consumidor; Não se aplica quando não há. | — | — |
| `descricao_detalhe_consumidor` | `DscDetalheConsumidor` | texto | Detalhe do consumidor; Não se aplica quando não há. | — | — |
| `descricao_posto_tarifario` | `DscPostoTarifario` | texto | Posto tarifário (por exemplo Ponta, Fora ponta, Intermediário); Não se aplica quando não há. | — | — |
| `descricao_unidade` | `DscUnidade` | texto | Unidade do valor da componente tarifária (R$/MWh ou R$/kW). | — | — |
| `sigla_agente_acessante` | `SigNomeAgenteAcessante` | texto | Agente acessante; Não se aplica quando não há. | — | — |
| `descricao_componente_tarifario` | `DscComponenteTarifario` | texto | Componente tarifária (por exemplo TUSD, TE e seus encargos; 41 componentes em 2013). | — | — |
| `componente_tarifario_valor` | `VlrComponenteTarifario` | texto | Valor da componente, na unidade de descricao_unidade, como texto com vírgula decimal. Mistura inteiros (0), decimais (0,02) e notação científica com vírgula (2,9999999999999999E-2, em cerca de 2% das linhas). | conforme descricao_unidade (por exemplo, R$/MWh) | — |

## No lake

- Dataset `aneel/componentes-tarifarias`, partição `ano=` (do nome do arquivo).
- O Parquet é tipado pelo contrato de colunas do fetcher (`contratos/componentes-tarifarias.columns.toml`), com nomes descritivos em português.
- Colunas que não são texto: datas (`date`): `data_geracao_arquivo`, `data_inicio_vigencia`, `data_fim_vigencia`.
- As demais colunas (códigos, CNPJ, siglas, descrições e os números que o conversor ainda não lê) são `string`, com os zeros à esquerda e os espaços que a ANEEL publica; o campo vazio vira nulo. Uma coluna nova na fonte faz a conversão do arquivo falhar até entrar no contrato.
- Estado: este dataset ainda não está no lake de produção (estado `so-bruto` na ficha); a conversão tipada foi conferida em 2026-12-17 e o esquema de referência (`componentes-tarifarias.schema.json`) sai dela. O estado passa a `convertido` quando o dataset entrar no lake.

## Cuidados de uso

- **`componente_tarifario_valor` é texto.** Mistura inteiros (`0`), decimais com vírgula (`0,02`) e notação científica com vírgula (`2,9999999999999999E-2`, cerca de 2% das linhas), e o conversor ainda não lê a última forma. Todos os arquivos conferidos em 2026-12-17 (2012 a 2026) usam vírgula, sem ponto; converta com `replace(componente_tarifario_valor, ',', '.')::DOUBLE`.
- **O ano da partição é o do arquivo**, não o ano de vigência: uma tarifa vigente de 2025 a 2026 aparece no arquivo em que a ANEEL a publicou.
- **Valores repetidos** de uma resolução entre arquivos de anos vizinhos são possíveis; confira antes de somar.
- **Tipos e falhas.** O Parquet é tipado (veja a tabela Variáveis). Um valor fora do formato do contrato derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- Conversão tipada conferida em 2026-12-17 contra os arquivos reais da fonte (o arquivo de 2013 por inteiro (733.654 linhas) e as primeiras 14 mil linhas de cada um dos de 2012, 2014, 2016, 2018, 2020, 2022, 2024, 2025 e 2026): nenhum valor falhou no cast.

## Exemplos

Valor médio da TUSD por classe em 2013 (cuidado com o separador decimal).

```python
import duckdb

duckdb.sql("""
    SELECT descricao_classe_consumidor AS classe,
           round(avg(replace(componente_tarifario_valor, ',', '.')::DOUBLE), 2) AS media
    FROM read_parquet('lake/aneel/componentes-tarifarias/**/*.parquet', hive_partitioning = true)
    WHERE ano = 2013 AND descricao_componente_tarifario LIKE 'TUSD%'
    GROUP BY 1 ORDER BY 2 DESC
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/componentes-tarifarias
