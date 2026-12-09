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
  lake: {estado: so-bruto, particoes: [], chave: [], colunas: 23}
  unidades_de_medida:
    mdapotenciaoutorgadakw: "kW"
    mdapotenciafiscalizadakw: "kW"
    mdagarantiafisicakw: "kW"
  dados_pessoais:
    - {coluna: dscproprieregimepariticipacao, categoria: "nome de titular (pode ser pessoa física)"}
  eras: []
  revisado_em: 2026-12-09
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
| Estado no lake | so-bruto |
| Partições | — |
| Chave | — |
| Colunas | 23 |
| Unidades de medida | `mdapotenciaoutorgadakw`: kW; `mdapotenciafiscalizadakw`: kW; `mdagarantiafisicakw`: kW |
| Dados pessoais | `dscproprieregimepariticipacao` (nome de titular (pode ser pessoa física)) |
| Eras | nenhuma |
| Revisado em | 2026-12-09 |
| Versão do fetcher | 0.1.0 |

## Origem e coleta

- Conjunto `siga-sistema-de-informacoes-de-geracao-da-aneel` do CKAN. A fonte publica dois CSVs de mesmo esquema (`siga-empreendimentos-geracao.csv` e `siga-empreendimentos-geracao-diario.csv`) e dois XMLs; o fetcher baixa o `-diario` (gerado mais recentemente) e lista o outro como gêmeo.
- No bruto: `siga-empreendimentos/siga-empreendimentos-geracao-diario@AAAAMMDD.csv`. O arquivo é regerado todo dia; a comparação de conteúdo ignora `DatGeracaoConjuntoDados` e descarta a versão nova quando só o carimbo mudou.

## Conteúdo

- Retrato do dia, sem histórico: cada versão do bruto é um retrato. Convertido por inteiro em 9/12/2026 (fetcher 0.1.0): 24.767 linhas e 24.763 `codceg` distintos, em três fases (`Operação`, `Construção` e `Construção não iniciada`). Esquema de 23 colunas.
- `datentradaoperacao` vai de `1900-01-03` (valor que parece ser um marcador, não uma data real) a 2026-11-27.

## Variáveis

O conversor normaliza os nomes de coluna (minúsculas, sem acento e sem separadores soltos); a coluna "Na fonte" mostra o nome do CSV da ANEEL. Todas as colunas são gravadas como texto, como a fonte as publica. As descrições seguem o nome da coluna e os valores observados nas amostras de 9/12/2026; o dicionário oficial (PDF) publicado com o conjunto vale em caso de dúvida.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `datgeracaoconjuntodados` | `DatGeracaoConjuntoDados` | texto | Data em que a ANEEL gerou o arquivo. Muda a cada regeração, mesmo sem mudança nos dados; não é data de referência. | — | todo |
| `nomempreendimento` | `NomEmpreendimento` | texto | Nome do empreendimento. | — | todo |
| `idenucleoceg` | `IdeNucleoCEG` | texto | Identificador do núcleo do CEG (código do empreendimento). | — | todo |
| `codceg` | `CodCEG` | texto | Código Único de Empreendimentos de Geração (CEG). | — | todo |
| `sigufprincipal` | `SigUFPrincipal` | texto | UF principal do empreendimento. | — | todo |
| `sigtipogeracao` | `SigTipoGeracao` | texto | Tipo de geração (por exemplo, PCH, UHE, UTE, EOL, UFV). | — | todo |
| `dscfaseusina` | `DscFaseUsina` | texto | Fase da usina (por exemplo, Operação, Construção). | — | todo |
| `dscorigemcombustivel` | `DscOrigemCombustivel` | texto | Origem do combustível (por exemplo, Hídrica). | — | todo |
| `dscfontecombustivel` | `DscFonteCombustivel` | texto | Fonte do combustível. | — | todo |
| `dsctipooutorga` | `DscTipoOutorga` | texto | Tipo de outorga (por exemplo, Autorização, Concessão). | — | todo |
| `nomfontecombustivel` | `NomFonteCombustivel` | texto | Nome da fonte de combustível. | — | todo |
| `datentradaoperacao` | `DatEntradaOperacao` | texto | Data de entrada em operação (AAAA-MM-DD). | — | todo |
| `mdapotenciaoutorgadakw` | `MdaPotenciaOutorgadaKw` | texto | Potência outorgada, em kW, com vírgula decimal. | — | todo |
| `mdapotenciafiscalizadakw` | `MdaPotenciaFiscalizadaKw` | texto | Potência fiscalizada, em kW. | — | todo |
| `mdagarantiafisicakw` | `MdaGarantiaFisicaKw` | texto | Garantia física, em kW (pode vir como `,00`). | — | todo |
| `idcgeracaoqualificada` | `IdcGeracaoQualificada` | texto | Indica geração qualificada (Sim ou Não). | — | todo |
| `numcoordnempreendimento` | `NumCoordNEmpreendimento` | texto | Coordenada norte (latitude) do empreendimento, com vírgula decimal. | — | todo |
| `numcoordeempreendimento` | `NumCoordEEmpreendimento` | texto | Coordenada leste (longitude) do empreendimento, com vírgula decimal. | — | todo |
| `datiniciovigencia` | `DatInicioVigencia` | texto | Início da vigência da outorga (AAAA-MM-DD). | — | todo |
| `datfimvigencia` | `DatFimVigencia` | texto | Fim da vigência da outorga (AAAA-MM-DD). | — | todo |
| `dscpropriregimepariticipacao` | `DscPropriRegimePariticipacao` | texto | Titular(es) e regime de participação, em texto livre (por exemplo, `100% para <razão social> (APE)`). | — | todo |
| `dscsubbacia` | `DscSubBacia` | texto | Sub-bacia hidrográfica, com o código à frente e espaço no início do texto. | — | todo |
| `dscmuninicpios` | `DscMuninicpios` | texto | Municípios do empreendimento, em texto livre (o nome da coluna tem erro de grafia na fonte). | — | todo |

## No lake

- Dataset `aneel/siga-empreendimentos`, sem partição; o lake guarda o retrato vigente (os anteriores ficam no bruto).
- Colunas como texto, nomes normalizados; os nomes com erro de grafia da fonte (`DscMuninicpios`, `DscPropriRegimePariticipacao`) são mantidos.
- Estado: ainda não há carga completa deste dataset no lake; a página foi conferida contra o cabeçalho e linhas reais da fonte (9/12/2026). O esquema de referência (`<dataset>.schema.json`) e o estado `convertido` entram depois da primeira conversão completa.

## Cuidados de uso

- **Retrato do dia**: para série histórica, junte os retratos do bruto pelo carimbo `@AAAAMMDD`.
- **Números como texto** com vírgula decimal e valores como `,00`.
- **Titular em texto livre** (`dscproprieregimepariticipacao`): pode citar pessoa física; o fetcher espelha o texto sem tratamento.
- **Alguns `codceg` se repetem** (24.767 linhas para 24.763 códigos distintos); não conte linhas como usinas sem deduplicar por `codceg`.
- **`datentradaoperacao` com `1900-01-03`**: trate como valor ausente.

## Exemplos

Potência outorgada em operação por tipo de geração (em MW).

```python
import duckdb

duckdb.sql("""
    SELECT sigtipogeracao AS tipo, round(sum(replace(mdapotenciaoutorgadakw, ',', '.')::DOUBLE) / 1000, 0) AS mw
    FROM read_parquet('lake/aneel/siga-empreendimentos/*.parquet')
    WHERE dscfaseusina = 'Operação'
    GROUP BY 1 ORDER BY 2 DESC
""").show()
```

## Referências

- Página do conjunto: https://dadosabertos.aneel.gov.br/dataset/siga-sistema-de-informacoes-de-geracao-da-aneel
