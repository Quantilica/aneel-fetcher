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
  lake: {estado: so-bruto, particoes: [], chave: [], colunas: 17}
  unidades_de_medida:
    vlrtusd: "conforme dscunidadeterciaria (kW ou MWh)"
    vlrte: "conforme dscunidadeterciaria (kW ou MWh)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-09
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
| Estado no lake | so-bruto |
| Partições | — |
| Chave | — |
| Colunas | 17 |
| Unidades de medida | `vlrtusd`: conforme dscunidadeterciaria (kW ou MWh); `vlrte`: conforme dscunidadeterciaria (kW ou MWh) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Conjunto `tarifas-distribuidoras-energia-eletrica` do CKAN. A fonte publica o mesmo dado em CSV (91 MB), XML (330 MB) e Parquet (1,7 MB); o fetcher baixa o CSV, porque o Parquet converte `NumCNPJDistribuidora` para inteiro.
- No bruto: `tarifas-distribuidoras/tarifas-homologadas-distribuidoras-energia-eletrica@AAAAMMDD.csv`. O arquivo é regerado todo dia; a versão nova é descartada quando só o carimbo mudou.

## Conteúdo

- Uma tabela única com o histórico de tarifas homologadas. Convertida por inteiro em 9/12/2026 (fetcher 0.1.0): 335.669 linhas, vigências de 2010-02-03 a 2027-12-01 (há vigências futuras), duas bases tarifárias (`Base Econômica` e `Tarifa de Aplicação`) e duas unidades (`kW` e `MWh`).
- Esquema de 17 colunas.

## Variáveis

O conversor normaliza os nomes de coluna (minúsculas, sem acento e sem separadores soltos); a coluna "Na fonte" mostra o nome do CSV da ANEEL. Todas as colunas são gravadas como texto, como a fonte as publica. As descrições seguem o nome da coluna e os valores observados nas amostras de 9/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `datgeracaoconjuntodados` | `DatGeracaoConjuntoDados` | texto | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | todo |
| `dscreh` | `DscREH` | texto | Resolução homologatória que fixou a tarifa. | — | todo |
| `sigagente` | `SigAgente` | texto | Sigla da distribuidora. | — | todo |
| `numcnpjdistribuidora` | `NumCNPJDistribuidora` | texto | CNPJ da distribuidora (14 dígitos, com zero à esquerda). | — | todo |
| `datiniciovigencia` | `DatInicioVigencia` | texto | Início da vigência (AAAA-MM-DD). | — | todo |
| `datfimvigencia` | `DatFimVigencia` | texto | Fim da vigência (AAAA-MM-DD). | — | todo |
| `dscbasetarifaria` | `DscBaseTarifaria` | texto | Base tarifária (por exemplo, Base Econômica, Tarifa de Aplicação). | — | todo |
| `dscsubgrupo` | `DscSubGrupo` | texto | Subgrupo tarifário (por exemplo, A2). | — | todo |
| `dscmodalidadetarifaria` | `DscModalidadeTarifaria` | texto | Modalidade tarifária (por exemplo, Azul, Verde, Convencional). | — | todo |
| `dscclasse` | `DscClasse` | texto | Classe de consumo. | — | todo |
| `dscsubclasse` | `DscSubClasse` | texto | Subclasse de consumo. | — | todo |
| `dscdetalhe` | `DscDetalhe` | texto | Detalhe do consumidor. | — | todo |
| `nompostotarifario` | `NomPostoTarifario` | texto | Posto tarifário (por exemplo, Fora ponta, Ponta). | — | todo |
| `dscunidadeterciaria` | `DscUnidadeTerciaria` | texto | Unidade do valor (por exemplo, kW, MWh). | — | todo |
| `sigagenteacessante` | `SigAgenteAcessante` | texto | Agente acessante ("Não se aplica" quando não há). | — | todo |
| `vlrtusd` | `VlrTUSD` | texto | Tarifa de uso do sistema de distribuição (TUSD), com vírgula decimal, na unidade de `dscunidadeterciaria`. | — | todo |
| `vlrte` | `VlrTE` | texto | Tarifa de energia (TE), com vírgula decimal (pode vir como `,00`). | — | todo |

## No lake

- Dataset `aneel/tarifas-distribuidoras`, sem partição; guarda a versão vigente.
- Colunas como texto, nomes normalizados.
- Estado: ainda não há carga completa deste dataset no lake; a página foi conferida contra o cabeçalho e linhas reais da fonte (9/12/2026). O esquema de referência (`<dataset>.schema.json`) e o estado `convertido` entram depois da primeira conversão completa.

## Cuidados de uso

- **`vlrtusd` e `vlrte` como texto com vírgula decimal** (em todas as 335.669 linhas há vírgula, nenhuma com ponto), e valores como `,00`.
- **A mesma tarifa aparece em mais de uma base tarifária** (`dscbasetarifaria`); filtre a base antes de comparar.
- **Compare com `componentes-tarifarias`** apenas depois de alinhar a resolução (`dscreh`).

## Exemplos

Maior TUSD em R$/MWh por distribuidora na vigência mais recente.

```python
import duckdb

duckdb.sql("""
    SELECT sigagente, max(replace(vlrtusd, ',', '.')::DOUBLE) AS tusd_max
    FROM read_parquet('lake/aneel/tarifas-distribuidoras/*.parquet')
    WHERE dscunidadeterciaria = 'MWh' AND datfimvigencia > current_date::VARCHAR
    GROUP BY 1 ORDER BY 2 DESC LIMIT 10
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/tarifas-distribuidoras-energia-eletrica
