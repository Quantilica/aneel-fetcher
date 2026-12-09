---
dataset:
  id: bandeiras-conta-bandeira
  fonte: aneel
  titulo: "Conta Bandeira por distribuidora e mês"
  resumo: "Receita faturada, repasses e saldos da Conta Bandeira de cada distribuidora, por mês de competência."
  orgao: Agência Nacional de Energia Elétrica (ANEEL)
  pagina_oficial: https://dadosabertos.aneel.gov.br/dataset/bandeiras-tarifarias
  licenca: "Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br"
  periodicidade: "mensal (arquivo regerado a cada atualização)"
  cobertura: {inicio: "2015-01", fim: em-curso}
  unidade: "uma distribuidora e um mês de competência"
  granularidade: {espacial: "distribuidora", temporal: "mensal"}
  formato_bruto: "um CSV único; separador ';', UTF-8, fim de linha CRLF; `SigAgente` é a primeira coluna"
  lake: {estado: so-bruto, particoes: [], chave: [], colunas: 26}
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-09
  versao_fetcher: 0.1.0
---

# Conta Bandeira por distribuidora e mês

## Resumo

Receita faturada, repasses e saldos da Conta Bandeira de cada distribuidora, por mês de competência.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `aneel/bandeiras-conta-bandeira` |
| Órgão | Agência Nacional de Energia Elétrica (ANEEL) |
| Página oficial | https://dadosabertos.aneel.gov.br/dataset/bandeiras-tarifarias |
| Licença | Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br |
| Periodicidade | mensal (arquivo regerado a cada atualização) |
| Cobertura | 2015-01 a em-curso |
| Unidade (uma linha) | uma distribuidora e um mês de competência |
| Granularidade | espacial: distribuidora; temporal: mensal |
| Formato bruto | um CSV único; separador ';', UTF-8, fim de linha CRLF; `SigAgente` é a primeira coluna |
| Estado no lake | so-bruto |
| Partições | — |
| Chave | — |
| Colunas | 26 |
| Unidades de medida | — |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Recurso `bandeira-tarifaria-conta-bandeira.csv` do conjunto `bandeiras-tarifarias`.
- No bruto: `bandeiras-conta-bandeira/bandeiras-conta-bandeira@AAAAMMDD.csv`.

## Conteúdo

- Uma linha por distribuidora e mês. Convertida por inteiro em 9/12/2026 (fetcher 0.1.0): 24.377 linhas, 114 distribuidoras (`sigagente` aparado), competências de 2015-01 a 2026-10.
- As descrições das colunas `Vlr...` seguem o nome da coluna; o significado regulatório exato está no dicionário oficial (PDF), que o fetcher não baixa.

## Variáveis

O conversor normaliza os nomes de coluna (minúsculas, sem acento e sem separadores soltos); a coluna "Na fonte" mostra o nome do CSV da ANEEL. Todas as colunas são gravadas como texto, como a fonte as publica. As descrições seguem o nome da coluna e os valores observados nas amostras de 9/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `sigagente` | `SigAgente` | texto | Sigla da distribuidora, preenchida com espaços à direita. | — | todo |
| `datgeracaoconjuntodados` | `DatGeracaoConjuntoDados` | texto | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | todo |
| `numcnpjdistribuidora` | `NumCNPJDistribuidora` | texto | CNPJ da distribuidora (14 dígitos, com zero à esquerda). | — | todo |
| `datcompetencia` | `DatCompetencia` | texto | Mês de competência (primeiro dia do mês, AAAA-MM-DD). | — | todo |
| `vlrreceitafaturada` | `VlrReceitaFaturada` | texto | Receita faturada com as bandeiras no mês, em R$. | — | todo |
| `vlrrepassecontabandeira` | `VlrRepasseContaBandeira` | texto | Repasse da Conta Bandeira à distribuidora, em R$. | — | todo |
| `vlrresultadomcp` | `VlrResultadoMCP` | texto | Resultado no mercado de curto prazo, em R$. | — | todo |
| `vlrcceard` | `VlrCCEARD` | texto | Valor ligado aos contratos de energia da distribuidora (CCEAR-D), em R$. | — | todo |
| `vlrriscohidrologicoccgfrepactuadas` | `VlrRiscoHidrologicoCCGFRepactuadas` | texto | Risco hidrológico (CCGF, repactuadas), em R$. | — | todo |
| `vlrriscohidrologicoitaipu` | `VlrRiscoHidrologicoItaipu` | texto | Risco hidrológico de Itaipu, em R$. | — | todo |
| `vlrriscohidrologicorepactuadas` | `VlrRiscoHidrologicoRepactuadas` | texto | Risco hidrológico das usinas repactuadas, em R$. | — | todo |
| `vlrriscohidrologicoccgf` | `VlrRiscoHidrologicoCCGF` | texto | Risco hidrológico do regime de cotas (CCGF), em R$. | — | todo |
| `vlrprevisaoriscohidrologico` | `VlrPrevisaoRiscoHidrologico` | texto | Previsão do risco hidrológico, em R$. | — | todo |
| `vlrpremioderisco` | `VlrPremioDeRisco` | texto | Prêmio de risco, em R$. | — | todo |
| `vlresseer` | `VlrESSEER` | texto | Encargo de serviço do sistema e de energia de reserva, em R$. | — | todo |
| `vlrressarcimentoconer` | `VlrRessarcimentoCONER` | texto | Ressarcimento da CONER, em R$. | — | todo |
| `vlrcvaenergiamesanterior` | `VlrCVAEnergiaMesAnterior` | texto | CVA de energia do mês anterior, em R$. | — | todo |
| `vlresseermesanterior` | `VlrESSEERMesAnterior` | texto | ESS/EER do mês anterior, em R$. | — | todo |
| `vlrexposicaoinvoluntariamesant` | `VlrExposicaoInvoluntariaMesAnt` | texto | Exposição involuntária do mês anterior, em R$. | — | todo |
| `vlrcvaenergiareceitaalocada` | `VlrCVAEnergiaReceitaAlocada` | texto | CVA de energia com a receita alocada, em R$. | — | todo |
| `vlrcvaesseerreceitaalocada` | `VlrCVAESSEERReceitaAlocada` | texto | CVA de ESS/EER com a receita alocada, em R$. | — | todo |
| `vlrexposicaoinvolunreceitaaloc` | `VlrExposicaoInvolunReceitaAloc` | texto | Exposição involuntária com a receita alocada, em R$. | — | todo |
| `vlrcvaenergiaaposrepasse` | `VlrCVAEnergiaAposRepasse` | texto | CVA de energia depois do repasse, em R$. | — | todo |
| `vlrcvaesseeraposrepasse` | `VlrCVAESSEERAposRepasse` | texto | CVA de ESS/EER depois do repasse, em R$. | — | todo |
| `vlrexposicaoinvolunaposrepasse` | `VlrExposicaoInvolunAposRepasse` | texto | Exposição involuntária depois do repasse, em R$. | — | todo |
| `vlrajusterepasse` | `VlrAjusteRepasse` | texto | Ajuste do repasse, em R$ (vazio em algumas linhas). | — | todo |

## No lake

- Dataset `aneel/bandeiras-conta-bandeira`, sem partição.
- Colunas como texto, nomes normalizados.
- Estado: ainda não há carga completa deste dataset no lake; a página foi conferida contra o cabeçalho e linhas reais da fonte (9/12/2026). O esquema de referência (`<dataset>.schema.json`) e o estado `convertido` entram depois da primeira conversão completa.

## Cuidados de uso

- **`sigagente` é a primeira coluna** neste arquivo (nos demais é a segunda): junte por nome, não por posição.
- **Vírgula decimal**, valores negativos e campos vazios (`vlrajusterepasse`).

## Exemplos

Receita faturada total da Conta Bandeira por ano.

```python
import duckdb

duckdb.sql("""
    SELECT year(datcompetencia::DATE) AS ano, round(sum(replace(vlrreceitafaturada, ',', '.')::DOUBLE) / 1e6, 1) AS milhoes_rs
    FROM read_parquet('lake/aneel/bandeiras-conta-bandeira/*.parquet')
    GROUP BY 1 ORDER BY 1
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/bandeiras-tarifarias
