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
  lake: {estado: convertido, particoes: [], chave: [], colunas: 26}
  unidades_de_medida:
    valor_receita_faturada: "R$"
    valor_repasse_conta_bandeira: "R$"
    valor_resultado_mcp: "R$"
    valor_cceard: "R$"
    valor_risco_hidrologico_ccgf_repactuadas: "R$"
    valor_risco_hidrologico_itaipu: "R$"
    valor_risco_hidrologico_repactuadas: "R$"
    valor_risco_hidrologico_ccgf: "R$"
    valor_previsao_risco_hidrologico: "R$"
    valor_premio_risco: "R$"
    valor_ess_eer: "R$"
    valor_ressarcimento_coner: "R$"
    valor_cva_energia_mes_anterior: "R$"
    valor_ess_eer_mes_anterior: "R$"
    valor_exposicao_involuntaria_mes_anterior: "R$"
    valor_cva_energia_receita_alocada: "R$"
    valor_cva_ess_eer_receita_alocada: "R$"
    valor_exposicao_involuntaria_receita_alocada: "R$"
    valor_cva_energia_apos_repasse: "R$"
    valor_cva_ess_eer_apos_repasse: "R$"
    valor_exposicao_involuntaria_apos_repasse: "R$"
    valor_ajuste_repasse: "R$"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-26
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
| Estado no lake | convertido |
| Partições | — |
| Chave | — |
| Colunas | 26 |
| Unidades de medida | `valor_receita_faturada`: R$; `valor_repasse_conta_bandeira`: R$; `valor_resultado_mcp`: R$; `valor_cceard`: R$; `valor_risco_hidrologico_ccgf_repactuadas`: R$; `valor_risco_hidrologico_itaipu`: R$; `valor_risco_hidrologico_repactuadas`: R$; `valor_risco_hidrologico_ccgf`: R$; `valor_previsao_risco_hidrologico`: R$; `valor_premio_risco`: R$; `valor_ess_eer`: R$; `valor_ressarcimento_coner`: R$; `valor_cva_energia_mes_anterior`: R$; `valor_ess_eer_mes_anterior`: R$; `valor_exposicao_involuntaria_mes_anterior`: R$; `valor_cva_energia_receita_alocada`: R$; `valor_cva_ess_eer_receita_alocada`: R$; `valor_exposicao_involuntaria_receita_alocada`: R$; `valor_cva_energia_apos_repasse`: R$; `valor_cva_ess_eer_apos_repasse`: R$; `valor_exposicao_involuntaria_apos_repasse`: R$; `valor_ajuste_repasse`: R$ |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-26 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Recurso `bandeira-tarifaria-conta-bandeira.csv` do conjunto `bandeiras-tarifarias`.
- No bruto: `bandeiras-conta-bandeira/bandeiras-conta-bandeira@AAAAMMDD.csv`.

## Conteúdo

- Uma linha por distribuidora e mês. Convertida por inteiro em 9/12/2026 (fetcher 0.1.0): 24.377 linhas, 114 distribuidoras (`sigla_agente` aparado), competências de 2015-01 a 2026-10.
- As descrições das colunas `Vlr...` seguem o nome da coluna; o significado regulatório exato está no dicionário oficial (PDF), que o fetcher não baixa.

## Variáveis

Tabela derivada do contrato de colunas do fetcher: "Coluna no lake" é o nome gravado no Parquet e "Na fonte" o nome no CSV da ANEEL. As descrições seguem o nome da coluna e os valores observados nas amostras de 17/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `sigla_agente` | `SigAgente` | texto | Sigla da distribuidora, como a fonte publica (em vários arquivos preenchida com espaços à direita até 20 caracteres; o lake não os apara). | — | — |
| `data_geracao_arquivo` | `DatGeracaoConjuntoDados` | data | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | — |
| `cnpj` | `NumCNPJDistribuidora` | texto | CNPJ da distribuidora, 14 dígitos com zero à esquerda, sem máscara. | — | — |
| `competencia` | `DatCompetencia` | data | Mês de competência, no primeiro dia do mês. | — | — |
| `valor_receita_faturada` | `VlrReceitaFaturada` | decimal | Receita faturada com as bandeiras no mês, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_repasse_conta_bandeira` | `VlrRepasseContaBandeira` | decimal | Repasse da Conta Bandeira à distribuidora, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_resultado_mcp` | `VlrResultadoMCP` | decimal | Resultado no mercado de curto prazo (MCP), em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_cceard` | `VlrCCEARD` | decimal | Valor ligado aos contratos de energia da distribuidora (CCEAR-D), em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_risco_hidrologico_ccgf_repactuadas` | `VlrRiscoHidrologicoCCGFRepactuadas` | decimal | Risco hidrológico (CCGF, repactuadas), em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_risco_hidrologico_itaipu` | `VlrRiscoHidrologicoItaipu` | decimal | Risco hidrológico de Itaipu, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_risco_hidrologico_repactuadas` | `VlrRiscoHidrologicoRepactuadas` | decimal | Risco hidrológico das usinas repactuadas, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_risco_hidrologico_ccgf` | `VlrRiscoHidrologicoCCGF` | decimal | Risco hidrológico do regime de cotas (CCGF), em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_previsao_risco_hidrologico` | `VlrPrevisaoRiscoHidrologico` | decimal | Previsão do risco hidrológico, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_premio_risco` | `VlrPremioDeRisco` | decimal | Prêmio de risco, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_ess_eer` | `VlrESSEER` | decimal | Encargo de serviço do sistema e de energia de reserva (ESS/EER), em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_ressarcimento_coner` | `VlrRessarcimentoCONER` | decimal | Ressarcimento da CONER, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_cva_energia_mes_anterior` | `VlrCVAEnergiaMesAnterior` | decimal | CVA de energia do mês anterior, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_ess_eer_mes_anterior` | `VlrESSEERMesAnterior` | decimal | ESS/EER do mês anterior, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_exposicao_involuntaria_mes_anterior` | `VlrExposicaoInvoluntariaMesAnt` | decimal | Exposição involuntária do mês anterior, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_cva_energia_receita_alocada` | `VlrCVAEnergiaReceitaAlocada` | decimal | CVA de energia com a receita alocada, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_cva_ess_eer_receita_alocada` | `VlrCVAESSEERReceitaAlocada` | decimal | CVA de ESS/EER com a receita alocada, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_exposicao_involuntaria_receita_alocada` | `VlrExposicaoInvolunReceitaAloc` | decimal | Exposição involuntária com a receita alocada, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_cva_energia_apos_repasse` | `VlrCVAEnergiaAposRepasse` | decimal | CVA de energia depois do repasse, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_cva_ess_eer_apos_repasse` | `VlrCVAESSEERAposRepasse` | decimal | CVA de ESS/EER depois do repasse, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_exposicao_involuntaria_apos_repasse` | `VlrExposicaoInvolunAposRepasse` | decimal | Exposição involuntária depois do repasse, em reais, com até quatro casas decimais; o significado regulatório exato está no dicionário oficial da ANEEL. | R$ | — |
| `valor_ajuste_repasse` | `VlrAjusteRepasse` | decimal | Ajuste do repasse, em reais, com até quatro casas decimais; vazio em mais da metade das linhas. | R$ | — |

## No lake

- Dataset `aneel/bandeiras-conta-bandeira`, sem partição.
- O Parquet é tipado pelo contrato de colunas do fetcher (`contratos/bandeiras-conta-bandeira.columns.toml`), com nomes descritivos em português.
- Colunas que não são texto: datas (`date`): `data_geracao_arquivo`, `competencia`; valores em reais (`decimal`): `valor_receita_faturada`, `valor_repasse_conta_bandeira`, `valor_resultado_mcp`, `valor_cceard`, `valor_risco_hidrologico_ccgf_repactuadas`, `valor_risco_hidrologico_itaipu`, `valor_risco_hidrologico_repactuadas`, `valor_risco_hidrologico_ccgf`, `valor_previsao_risco_hidrologico`, `valor_premio_risco`, `valor_ess_eer`, `valor_ressarcimento_coner`, `valor_cva_energia_mes_anterior`, `valor_ess_eer_mes_anterior`, `valor_exposicao_involuntaria_mes_anterior`, `valor_cva_energia_receita_alocada`, `valor_cva_ess_eer_receita_alocada`, `valor_exposicao_involuntaria_receita_alocada`, `valor_cva_energia_apos_repasse`, `valor_cva_ess_eer_apos_repasse`, `valor_exposicao_involuntaria_apos_repasse`, `valor_ajuste_repasse`.
- As demais colunas (códigos, CNPJ, siglas e descrições) são `string`, com os zeros à esquerda e os espaços que a ANEEL publica; o campo vazio vira nulo. Uma coluna nova na fonte faz a conversão do arquivo falhar até entrar no contrato.
- Estado: `convertido` na ficha desde a primeira conversão real, em 2026-12-26 (amostra: o arquivo inteiro): 14.060 linhas no bruto e 14.060 linhas no Parquet, tipos iguais aos do contrato de colunas e o mesmo número de valores não vazios em cada coluna. As colunas e os tipos do Parquet são iguais aos do esquema de referência (`bandeiras-conta-bandeira.schema.json`). O lake publicado ainda não inclui este dataset.

## Cuidados de uso

- **`sigla_agente` é a primeira coluna** neste arquivo (nos demais é a segunda): junte por nome, não por posição.
- **Valores negativos e campos vazios** (`valor_ajuste_repasse`, vazio em mais da metade das linhas). Os `valor_*` são `decimal` com até quatro casas, em reais: somam sem erro de arredondamento.
- **Tipos e falhas.** O Parquet é tipado (veja a tabela Variáveis). Um valor fora do formato do contrato derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- Conversão tipada conferida em 2026-12-17 contra os arquivos reais da fonte (o arquivo por inteiro (14.060 linhas)): nenhum valor falhou no cast.
- **Linhas repetidas na fonte.** Na conversão de 26/12/2026, 2 das 14.060 linhas são repetições exatas (descontada a data de geração); deduplique antes de somar.

## Exemplos

Receita faturada total da Conta Bandeira por ano.

```python
import duckdb

duckdb.sql("""
    SELECT year(competencia) AS ano, round(sum(valor_receita_faturada) / 1e6, 1) AS milhoes_rs
    FROM read_parquet('lake/aneel/bandeiras-conta-bandeira/*.parquet')
    GROUP BY 1 ORDER BY 1
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/bandeiras-tarifarias
