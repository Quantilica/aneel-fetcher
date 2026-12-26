---
dataset:
  id: tarifas-distribuidoras
  fonte: aneel
  titulo: "Tarifas homologadas das distribuidoras"
  resumo: "Tarifas de aplicação (TUSD e TE) homologadas para as distribuidoras, por resolução, classe, modalidade e posto."
  orgao: Agência Nacional de Energia Elétrica (ANEEL)
  pagina_oficial: https://dadosabertos.aneel.gov.br/dataset/tarifas-distribuidoras-energia-eletrica
  licenca: "Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br"
  periodicidade: "diária (arquivo regerado todo dia)"
  cobertura: {inicio: "2010", fim: em-curso}
  unidade: "a tarifa (TUSD e TE) de uma combinação de distribuidora, vigência, base, subgrupo, modalidade, classe e posto"
  granularidade: {espacial: "distribuidora", temporal: "vigência da tarifa (data inicial e final)"}
  formato_bruto: "um CSV único (91 MB declarados), separador ';', UTF-8, texto entre aspas, fim de linha CRLF, substituído a cada geração"
  lake: {estado: convertido, particoes: [], chave: [], colunas: 17}
  unidades_de_medida:
    valor_tarifa_tusd: "conforme descricao_unidade (R$/kW ou R$/MWh)"
    valor_tarifa_te: "conforme descricao_unidade (R$/kW ou R$/MWh)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-26
  versao_fetcher: 0.1.0
---

# Tarifas homologadas das distribuidoras

## Resumo

Tarifas de aplicação (TUSD e TE) homologadas para as distribuidoras, por resolução, classe, modalidade e posto.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `aneel/tarifas-distribuidoras` |
| Órgão | Agência Nacional de Energia Elétrica (ANEEL) |
| Página oficial | https://dadosabertos.aneel.gov.br/dataset/tarifas-distribuidoras-energia-eletrica |
| Licença | Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br |
| Periodicidade | diária (arquivo regerado todo dia) |
| Cobertura | 2010 a em-curso |
| Unidade (uma linha) | a tarifa (TUSD e TE) de uma combinação de distribuidora, vigência, base, subgrupo, modalidade, classe e posto |
| Granularidade | espacial: distribuidora; temporal: vigência da tarifa (data inicial e final) |
| Formato bruto | um CSV único (91 MB declarados), separador ';', UTF-8, texto entre aspas, fim de linha CRLF, substituído a cada geração |
| Estado no lake | convertido |
| Partições | — |
| Chave | — |
| Colunas | 17 |
| Unidades de medida | `valor_tarifa_tusd`: conforme descricao_unidade (R$/kW ou R$/MWh); `valor_tarifa_te`: conforme descricao_unidade (R$/kW ou R$/MWh) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-26 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Conjunto `tarifas-distribuidoras-energia-eletrica` do CKAN. A fonte publica o mesmo dado em CSV (91 MB), XML (330 MB) e Parquet (1,7 MB); o fetcher baixa o CSV, porque o Parquet converte `NumCNPJDistribuidora` para inteiro.
- No bruto: `tarifas-distribuidoras/tarifas-homologadas-distribuidoras-energia-eletrica@AAAAMMDD.csv`. O arquivo é regerado todo dia; a versão nova é descartada quando só o carimbo mudou.

## Conteúdo

- Uma tabela única com o histórico de tarifas homologadas. Convertida por inteiro em 9/12/2026 (fetcher 0.1.0): 335.669 linhas, vigências de 2010-02-03 a 2027-12-01 (há vigências futuras), duas bases tarifárias (`Base Econômica` e `Tarifa de Aplicação`) e duas unidades (`kW` e `MWh`).
- Esquema de 17 colunas.

## Variáveis

Tabela derivada do contrato de colunas do fetcher: "Coluna no lake" é o nome gravado no Parquet e "Na fonte" o nome no CSV da ANEEL. As descrições seguem o nome da coluna e os valores observados nas amostras de 17/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao_arquivo` | `DatGeracaoConjuntoDados` | data | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | — |
| `descricao_resolucao_homologatoria` | `DscREH` | texto | Resolução homologatória que fixou a tarifa; vazia em poucas linhas. | — | — |
| `sigla_agente` | `SigAgente` | texto | Sigla da distribuidora, como a fonte publica. | — | — |
| `cnpj` | `NumCNPJDistribuidora` | texto | CNPJ da distribuidora, 14 dígitos com zero à esquerda, sem máscara. | — | — |
| `data_inicio_vigencia` | `DatInicioVigencia` | data | Início da vigência da tarifa. | — | — |
| `data_fim_vigencia` | `DatFimVigencia` | data | Fim da vigência da tarifa; há vigências futuras. | — | — |
| `descricao_base_tarifaria` | `DscBaseTarifaria` | texto | Base tarifária: Base Econômica ou Tarifa de Aplicação; a mesma tarifa aparece nas duas. | — | — |
| `codigo_subgrupo_tarifario` | `DscSubGrupo` | texto | Subgrupo tarifário (por exemplo A2, A4, B1, B2). | — | — |
| `descricao_modalidade_tarifaria` | `DscModalidadeTarifaria` | texto | Modalidade tarifária (por exemplo Azul, Verde, Branca, Convencional). | — | — |
| `descricao_classe_consumidor` | `DscClasse` | texto | Classe de consumo; Não se aplica quando não há. | — | — |
| `descricao_subclasse_consumidor` | `DscSubClasse` | texto | Subclasse de consumo; Não se aplica quando não há. | — | — |
| `descricao_detalhe_consumidor` | `DscDetalhe` | texto | Detalhe do consumidor (por exemplo APE, SCEE); Não se aplica quando não há. | — | — |
| `descricao_posto_tarifario` | `NomPostoTarifario` | texto | Posto tarifário (por exemplo Ponta, Fora ponta, Intermediário); Não se aplica quando não há. | — | — |
| `descricao_unidade` | `DscUnidadeTerciaria` | texto | Unidade do valor da tarifa: kW ou MWh. | — | — |
| `sigla_agente_acessante` | `SigAgenteAcessante` | texto | Agente acessante; Não se aplica quando não há; vazio em poucas linhas. | — | — |
| `valor_tarifa_tusd` | `VlrTUSD` | decimal | Tarifa de uso do sistema de distribuição (TUSD), na unidade de descricao_unidade, com duas casas decimais; cerca de 2% dos valores vêm na fonte sem a parte inteira (,00) e poucos são negativos. | conforme descricao_unidade (R$/kW ou R$/MWh) | — |
| `valor_tarifa_te` | `VlrTE` | decimal | Tarifa de energia (TE), na unidade de descricao_unidade, com duas casas decimais; cerca de 44% dos valores vêm na fonte sem a parte inteira (,xx) e poucos são negativos. | conforme descricao_unidade (R$/kW ou R$/MWh) | — |

## No lake

- Dataset `aneel/tarifas-distribuidoras`, sem partição; guarda a versão vigente.
- O Parquet é tipado pelo contrato de colunas do fetcher (`contratos/tarifas-distribuidoras.columns.toml`), com nomes descritivos em português.
- Colunas que não são texto: datas (`date`): `data_geracao_arquivo`, `data_inicio_vigencia`, `data_fim_vigencia`; tarifas (`decimal(18,2)`): `valor_tarifa_tusd`, `valor_tarifa_te`.
- As demais colunas (códigos, CNPJ, siglas e descrições) são `string`, com os zeros à esquerda e os espaços que a ANEEL publica; o campo vazio vira nulo. Uma coluna nova na fonte faz a conversão do arquivo falhar até entrar no contrato.
- Estado: `convertido` na ficha desde a primeira conversão real, em 2026-12-26 (amostra: o arquivo inteiro): 336.175 linhas no bruto e 336.175 linhas no Parquet, tipos iguais aos do contrato de colunas e o mesmo número de valores não vazios em cada coluna. As colunas e os tipos do Parquet são iguais aos do esquema de referência (`tarifas-distribuidoras.schema.json`). O lake publicado ainda não inclui este dataset.

## Cuidados de uso

- **`valor_tarifa_tusd` e `valor_tarifa_te` são `decimal(18,2)`** (duas casas em todas as linhas; todas usam vírgula, nenhuma ponto). Cerca de 2% dos valores de `valor_tarifa_tusd` e 44% dos de `valor_tarifa_te` vêm sem parte inteira (`,00`, `,97`), que o conversor lê como 0,00 e 0,97; há também valores negativos (139 em TUSD e 2.726 em TE). A coluna `descricao_unidade` diz se o valor é por kW ou por MWh: não some tarifas de unidades diferentes.
- **A mesma tarifa aparece em mais de uma base tarifária** (`descricao_base_tarifaria`); filtre a base antes de comparar.
- **Compare com `componentes-tarifarias`** apenas depois de alinhar a resolução (`descricao_resolucao_homologatoria`).
- **Tipos e falhas.** O Parquet é tipado (veja a tabela Variáveis). Um valor fora do formato do contrato derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- Conversão tipada conferida em 2026-12-17 contra os arquivos reais da fonte (o arquivo por inteiro (336.175 linhas)): nenhum valor falhou no cast.
- **Linhas repetidas na fonte.** Na conversão de 26/12/2026, 2 das 336.175 linhas são repetições exatas (descontada a data de geração); deduplique antes de agregar.

## Exemplos

Maior TUSD em R$/MWh por distribuidora na vigência mais recente.

```python
import duckdb

duckdb.sql("""
    SELECT sigla_agente, max(valor_tarifa_tusd) AS tusd_max
    FROM read_parquet('lake/aneel/tarifas-distribuidoras/*.parquet')
    WHERE descricao_unidade = 'MWh' AND data_fim_vigencia > current_date
    GROUP BY 1 ORDER BY 2 DESC LIMIT 10
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/tarifas-distribuidoras-energia-eletrica
