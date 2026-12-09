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
  formato_bruto: "um CSV por ano; separador ';', UTF-8, texto entre aspas, fim de linha CRLF, vírgula ou ponto decimal conforme o arquivo"
  lake: {estado: so-bruto, particoes: [ano], chave: [], colunas: 17}
  unidades_de_medida:
    vlrcomponentetarifario: "conforme dscunidade (por exemplo, R$/MWh)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-09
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
| Formato bruto | um CSV por ano; separador ';', UTF-8, texto entre aspas, fim de linha CRLF, vírgula ou ponto decimal conforme o arquivo |
| Estado no lake | so-bruto |
| Partições | `ano` |
| Chave | — |
| Colunas | 17 |
| Unidades de medida | `vlrcomponentetarifario`: conforme dscunidade (por exemplo, R$/MWh) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Conjunto `componentes-tarifarias` do CKAN da ANEEL, um CSV por ano (2012 a 2026). A fonte publica também um Parquet por ano, 50 a 100 vezes menor, mas o Parquet converte `NumCPFCNPJ` para inteiro e perde o zero à esquerda; o fetcher baixa o CSV.
- No bruto: `componentes-tarifarias/componentes-tarifarias_AAAA@AAAAMMDD.csv`. A coluna de data de geração muda a cada regeração: o fetcher compara o conteúdo sem essa coluna e descarta a versão nova quando só o carimbo mudou.

## Conteúdo

- Os CSV anuais somam 5,4 GB declarados no CKAN (de 200 MB a 878 MB cada). O arquivo de 2013, convertido por inteiro em 9/12/2026 (fetcher 0.1.0), tem 733.654 linhas, 41 componentes tarifárias e vigências de 2013-02-03 a 2015-02-03; o de 2026 tem 1.585.716 linhas (conforme o Parquet gêmeo declarado no CKAN). Os demais anos não foram convertidos nesta revisão.
- O esquema tem 17 colunas. A sondagem de 29/10/2026 registrou o mesmo esquema em todos os anos; nesta revisão só o cabeçalho de 2026 foi conferido. Os arquivos de 2012 a 2024 têm a mesma data de modificação no CKAN (21/11/2026, regeração em lote).

## Variáveis

O conversor normaliza os nomes de coluna (minúsculas, sem acento e sem separadores soltos); a coluna "Na fonte" mostra o nome do CSV da ANEEL. Todas as colunas são gravadas como texto, como a fonte as publica. As descrições seguem o nome da coluna e os valores observados nas amostras de 9/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `datgeracaoconjuntodados` | `DatGeracaoConjuntoDados` | texto | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | todo |
| `dscresolucaohomologatoria` | `DscResolucaoHomologatoria` | texto | Resolução homologatória que fixou a tarifa. | — | todo |
| `signomeagente` | `SigNomeAgente` | texto | Sigla ou nome do agente (distribuidora). | — | todo |
| `numcpfcnpj` | `NumCPFCNPJ` | texto | CNPJ da distribuidora (14 dígitos, com zero à esquerda). O nome admite CPF, mas os valores observados são CNPJ. | — | todo |
| `datiniciovigencia` | `DatInicioVigencia` | texto | Início da vigência da tarifa (AAAA-MM-DD). | — | todo |
| `datfimvigencia` | `DatFimVigencia` | texto | Fim da vigência da tarifa (AAAA-MM-DD). | — | todo |
| `dscbasetarifaria` | `DscBaseTarifaria` | texto | Base tarifária (por exemplo, Base Econômica, CVA). | — | todo |
| `dscsubgrupotarifario` | `DscSubGrupoTarifario` | texto | Subgrupo tarifário (por exemplo, A2, B1, B2). | — | todo |
| `dscmodalidadetarifaria` | `DscModalidadeTarifaria` | texto | Modalidade tarifária (por exemplo, Branca, Convencional pré-pagamento). | — | todo |
| `dscclasseconsumidor` | `DscClasseConsumidor` | texto | Classe do consumidor (por exemplo, Residencial, Rural). | — | todo |
| `dscsubclasseconsumidor` | `DscSubClasseConsumidor` | texto | Subclasse do consumidor. | — | todo |
| `dscdetalheconsumidor` | `DscDetalheConsumidor` | texto | Detalhe do consumidor ("Não se aplica" quando não há). | — | todo |
| `dscpostotarifario` | `DscPostoTarifario` | texto | Posto tarifário (por exemplo, Fora ponta). | — | todo |
| `dscunidade` | `DscUnidade` | texto | Unidade do valor da componente (por exemplo, R$/MWh). | — | todo |
| `signomeagenteacessante` | `SigNomeAgenteAcessante` | texto | Agente acessante ("Não se aplica" quando não há). | — | todo |
| `dsccomponentetarifario` | `DscComponenteTarifario` | texto | Componente tarifária (por exemplo, TUSD, TE e seus encargos). | — | todo |
| `vlrcomponentetarifario` | `VlrComponenteTarifario` | texto | Valor da componente, na unidade de `dscunidade`. | — | todo |

## No lake

- Dataset `aneel/componentes-tarifarias`, partição `ano=` (do nome do arquivo).
- Todas as colunas como texto; `vlrcomponentetarifario` fica com o texto da fonte (ponto ou vírgula decimal conforme o arquivo).
- Estado: ainda não há carga completa deste dataset no lake; a página foi conferida contra o cabeçalho e linhas reais da fonte (9/12/2026). O esquema de referência (`<dataset>.schema.json`) e o estado `convertido` entram depois da primeira conversão completa.

## Cuidados de uso

- **Separador decimal misto.** O arquivo de 2013 usa só vírgula (e inteiros sem separador); a sondagem da fonte registrou arquivos com ponto. Detecte o separador por arquivo antes de converter.
- **O ano da partição é o do arquivo**, não o ano de vigência: uma tarifa vigente de 2025 a 2026 aparece no arquivo em que a ANEEL a publicou.
- **Valores repetidos** de uma resolução entre arquivos de anos vizinhos são possíveis; confira antes de somar.

## Exemplos

Valor médio da TUSD por classe em 2013 (cuidado com o separador decimal).

```python
import duckdb

duckdb.sql("""
    SELECT dscclasseconsumidor AS classe, round(avg(replace(vlrcomponentetarifario, ',', '.')::DOUBLE), 2) AS media
    FROM read_parquet('lake/aneel/componentes-tarifarias/**/*.parquet', hive_partitioning = true)
    WHERE ano = 2013 AND dsccomponentetarifario LIKE 'TUSD%'
    GROUP BY 1 ORDER BY 2 DESC
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/componentes-tarifarias
