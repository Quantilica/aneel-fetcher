---
dataset:
  id: siga-empreendimentos
  fonte: aneel
  titulo: "SIGA: empreendimentos de geração"
  resumo: "Retrato diário dos empreendimentos de geração de energia elétrica outorgados, em construção e em operação, com potência, fonte, localização e titular."
  orgao: Agência Nacional de Energia Elétrica (ANEEL)
  pagina_oficial: https://dadosabertos.aneel.gov.br/dataset/siga-sistema-de-informacoes-de-geracao-da-aneel
  licenca: "Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br"
  periodicidade: "diária (retrato do dia)"
  cobertura: {inicio: "2026-12", fim: em-curso}
  unidade: "um empreendimento de geração (e seu regime de participação)"
  granularidade: {espacial: "empreendimento (com UF principal e municípios)", temporal: "retrato do dia (sem histórico)"}
  formato_bruto: "um CSV único (`siga-empreendimentos-geracao-diario.csv`), 7,8 MB; separador ';', UTF-8, fim de linha CRLF, substituído todo dia"
  lake: {estado: convertido, particoes: [], chave: [], colunas: 23}
  unidades_de_medida:
    potencia_outorgada_kw: "kW"
    potencia_fiscalizada_kw: "kW"
    garantia_fisica_kw: "kW"
    latitude: "graus"
    longitude: "graus"
  dados_pessoais:
    - {coluna: descricao_proprietario_regime_participacao, categoria: "nome de titular (pode ser pessoa física)"}
  eras: []
  revisado_em: 2026-12-26
  versao_fetcher: 0.1.0
---

# SIGA: empreendimentos de geração

## Resumo

Retrato diário dos empreendimentos de geração de energia elétrica outorgados, em construção e em operação, com potência, fonte, localização e titular.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `aneel/siga-empreendimentos` |
| Órgão | Agência Nacional de Energia Elétrica (ANEEL) |
| Página oficial | https://dadosabertos.aneel.gov.br/dataset/siga-sistema-de-informacoes-de-geracao-da-aneel |
| Licença | Open Data Commons Open Database License (ODbL), conforme o CKAN da ANEEL: https://dadosabertos.aneel.gov.br |
| Periodicidade | diária (retrato do dia) |
| Cobertura | 2026-12 a em-curso |
| Unidade (uma linha) | um empreendimento de geração (e seu regime de participação) |
| Granularidade | espacial: empreendimento (com UF principal e municípios); temporal: retrato do dia (sem histórico) |
| Formato bruto | um CSV único (`siga-empreendimentos-geracao-diario.csv`), 7,8 MB; separador ';', UTF-8, fim de linha CRLF, substituído todo dia |
| Estado no lake | convertido |
| Partições | — |
| Chave | — |
| Colunas | 23 |
| Unidades de medida | `potencia_outorgada_kw`: kW; `potencia_fiscalizada_kw`: kW; `garantia_fisica_kw`: kW; `latitude`: graus; `longitude`: graus |
| Dados pessoais | `descricao_proprietario_regime_participacao` (nome de titular (pode ser pessoa física)) |
| Eras | nenhuma |
| Revisado em | 2026-12-26 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Conjunto `siga-sistema-de-informacoes-de-geracao-da-aneel` do CKAN. A fonte publica dois CSVs de mesmo esquema (`siga-empreendimentos-geracao.csv` e `siga-empreendimentos-geracao-diario.csv`) e dois XMLs; o fetcher baixa o `-diario` (gerado mais recentemente) e lista o outro como gêmeo.
- No bruto: `siga-empreendimentos/siga-empreendimentos-geracao-diario@AAAAMMDD.csv`. O arquivo é regerado todo dia; a comparação de conteúdo ignora `DatGeracaoConjuntoDados` e descarta a versão nova quando só o carimbo mudou.

## Conteúdo

- Retrato do dia, sem histórico: cada versão do bruto é um retrato. Convertido por inteiro em 9/12/2026 (fetcher 0.1.0): 24.767 linhas e 24.763 `codigo_ceg` distintos, em três fases (`Operação`, `Construção` e `Construção não iniciada`). Esquema de 23 colunas.
- `data_entrada_operacao` vai de `1900-01-03` (valor que parece ser um marcador, não uma data real) a 2026-11-27.

## Variáveis

Tabela derivada do contrato de colunas do fetcher: "Coluna no lake" é o nome gravado no Parquet e "Na fonte" o nome no CSV da ANEEL. As descrições seguem o nome da coluna e os valores observados nas amostras de 17/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_geracao_arquivo` | `DatGeracaoConjuntoDados` | data | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | — |
| `nome_empreendimento` | `NomEmpreendimento` | texto | Nome do empreendimento de geração. | — | — |
| `codigo_nucleo_ceg` | `IdeNucleoCEG` | texto | Identificador do núcleo do CEG (seis dígitos, com zeros à esquerda). | — | — |
| `codigo_ceg` | `CodCEG` | texto | Código Único de Empreendimentos de Geração (CEG), por exemplo PCH.PH.MG.000008-6.1; alguns códigos se repetem. | — | — |
| `sigla_uf` | `SigUFPrincipal` | texto | Sigla da unidade da federação principal do empreendimento. | — | — |
| `sigla_tipo_geracao` | `SigTipoGeracao` | texto | Tipo de geração (CGH, EOL, PCH, UFV, UHE, UTE, UTN). | — | — |
| `descricao_fase_usina` | `DscFaseUsina` | texto | Fase da usina: Operação, Construção ou Construção não iniciada. | — | — |
| `descricao_origem_combustivel` | `DscOrigemCombustivel` | texto | Origem do combustível (por exemplo Hídrica, Solar, Eólica, Fóssil). | — | — |
| `descricao_fonte_combustivel` | `DscFonteCombustivel` | texto | Fonte do combustível (por exemplo Potencial hidráulico, Radiação solar). | — | — |
| `descricao_tipo_outorga` | `DscTipoOutorga` | texto | Tipo de outorga: Autorização, Concessão ou Registro. | — | — |
| `nome_fonte_combustivel` | `NomFonteCombustivel` | texto | Nome da fonte de combustível. | — | — |
| `data_entrada_operacao` | `DatEntradaOperacao` | data | Data de entrada em operação do empreendimento; a fonte usa 1900-01-03 como valor sem data real em parte das linhas. | — | — |
| `potencia_outorgada_kw` | `MdaPotenciaOutorgadaKw` | decimal | Potência outorgada, em kW, com duas casas decimais (poucas linhas vêm na fonte sem a parte inteira). | kW | — |
| `potencia_fiscalizada_kw` | `MdaPotenciaFiscalizadaKw` | número | Potência fiscalizada, em kW; a fonte publica valores inteiros. | kW | — |
| `garantia_fisica_kw` | `MdaGarantiaFisicaKw` | decimal | Garantia física, em kW, com duas casas decimais; a maior parte das linhas vem na fonte como ,00 (zero, sem parte inteira). | kW | — |
| `e_geracao_qualificada` | `IdcGeracaoQualificada` | lógico | Verdadeiro quando a geração é qualificada (Sim na fonte) e falso quando não é (Não); vazio na maior parte das linhas. | — | — |
| `latitude` | `NumCoordNEmpreendimento` | número | Latitude do empreendimento, em graus decimais (a fonte a chama de coordenada norte); cerca de 2% das linhas trazem 0 em latitude e longitude, que a fonte usa para coordenada ausente, e a coluna as mantém como vieram. | graus | — |
| `longitude` | `NumCoordEEmpreendimento` | número | Longitude do empreendimento, em graus decimais (a fonte a chama de coordenada leste); vale 0 junto com a latitude 0 em cerca de 2% das linhas, que a fonte usa para coordenada ausente. | graus | — |
| `data_inicio_vigencia_outorga` | `DatInicioVigencia` | data | Início da vigência da outorga; vazio na maior parte das linhas. | — | — |
| `data_fim_vigencia_outorga` | `DatFimVigencia` | data | Fim da vigência da outorga; vazio na maior parte das linhas. | — | — |
| `descricao_proprietario_regime_participacao` | `DscPropriRegimePariticipacao` | texto | Titular(es) e regime de participação, em texto livre (por exemplo, 100% para <razão social> (APE)); pode citar pessoa física. | — | — |
| `descricao_sub_bacia` | `DscSubBacia` | texto | Sub-bacia hidrográfica, com o código à frente e um espaço no início do texto; vazia na maior parte das linhas. | — | — |
| `descricao_municipios` | `DscMuninicpios` | texto | Municípios do empreendimento, em texto livre (o nome da coluna tem erro de grafia na fonte). | — | — |

## No lake

- Dataset `aneel/siga-empreendimentos`, sem partição; o lake guarda o retrato vigente (os anteriores ficam no bruto).
- O Parquet é tipado pelo contrato de colunas do fetcher (`contratos/siga-empreendimentos.columns.toml`), com nomes descritivos em português; os nomes com erro de grafia da fonte (`DscMuninicpios`, `DscPropriRegimePariticipacao`) ficam só no `nome_na_fonte`.
- Colunas que não são texto: datas (`date`): `data_geracao_arquivo`, `data_entrada_operacao`, `data_inicio_vigencia_outorga`, `data_fim_vigencia_outorga`; medidas (`float64`): `potencia_fiscalizada_kw`, `latitude`, `longitude`; valores (`decimal(18,2)`): `potencia_outorgada_kw`, `garantia_fisica_kw`; indicadores lógicos (`bool`): `e_geracao_qualificada`.
- As demais colunas (códigos, siglas e descrições) são `string`; o campo vazio vira nulo. Uma coluna nova na fonte faz a conversão do arquivo falhar até entrar no contrato.
- Estado: `convertido` na ficha desde a primeira conversão real, em 2026-12-26 (amostra: o arquivo inteiro): 24.767 linhas no bruto e 24.767 linhas no Parquet, tipos iguais aos do contrato de colunas, o mesmo número de valores não vazios e o mesmo comprimento total de texto em cada coluna, e os 35 apóstrofos do bruto preservados no Parquet. As colunas e os tipos do Parquet são iguais aos do esquema de referência (`siga-empreendimentos.schema.json`). O conversor declara o dialeto de aspas do CSV (aspas duplas, aspa dobrada como escape), para o leitor não depender do detector de dialeto do DuckDB, que descartaria o apóstrofo do texto. O lake publicado ainda não inclui este dataset.

## Cuidados de uso

- **Retrato do dia**: para série histórica, junte os retratos do bruto pelo carimbo `@AAAAMMDD`.
- **Números sem parte inteira.** A fonte publica `potencia_outorgada_kw` e `garantia_fisica_kw` (a garantia física vem como `,00` na maior parte das linhas) e as coordenadas (`,00000000` em cerca de 2% das linhas) sem a parte inteira; o conversor as lê. `potencia_outorgada_kw` e `garantia_fisica_kw` são `decimal(18,2)`, `latitude` e `longitude` são `float64` (oito casas) e `potencia_fiscalizada_kw` é `float64` (a fonte publica inteiros).
- **Coordenada ausente vem como 0.** Em 499 linhas (cerca de 2%) `latitude` e `longitude` valem os dois 0, que a fonte usa para coordenada não informada (o ponto cairia no Atlântico). O lake as mantém como vieram; filtre `latitude <> 0 OR longitude <> 0` antes de mapear.
- **Titular em texto livre** (`descricao_proprietario_regime_participacao`): pode citar pessoa física; o fetcher espelha o texto sem tratamento.
- **Alguns `codigo_ceg` se repetem** (24.767 linhas para 24.763 códigos distintos); não conte linhas como usinas sem deduplicar por `codigo_ceg`.
- **`data_entrada_operacao` com `1900-01-03`**: trate como valor ausente.
- **Tipos e falhas.** O Parquet é tipado (veja a tabela Variáveis). Um valor fora do formato do contrato derruba a conversão do arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e a contagem fica no rodapé do Parquet (`quantilica.cast_nulls`).
- Conversão tipada conferida em 2026-12-17 contra os arquivos reais da fonte (o retrato de 2026-12-17 por inteiro (24.767 linhas)): nenhum valor falhou no cast.

## Exemplos

Potência outorgada em operação por tipo de geração (em MW).

```python
import duckdb

duckdb.sql("""
    SELECT sigla_tipo_geracao AS tipo, round(sum(potencia_outorgada_kw) / 1000, 0) AS mw
    FROM read_parquet('lake/aneel/siga-empreendimentos/*.parquet')
    WHERE descricao_fase_usina = 'Operação'
    GROUP BY 1 ORDER BY 2 DESC
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/siga-sistema-de-informacoes-de-geracao-da-aneel
