# Agência Nacional de Energia Elétrica — ANEEL (`aneel`)

O `aneel-fetcher` coleta os dados abertos da Agência Nacional de Energia Elétrica (ANEEL), a agência que regula o setor elétrico brasileiro, e os converte para o lake em Parquet. Os dados cobrem a qualidade do fornecimento (continuidade e interrupções), as tarifas das distribuidoras, as bandeiras tarifárias e o cadastro de empreendimentos de geração.

O fetcher declara **11 datasets** (os conjuntos que baixa e converte hoje). O portal tem 72 conjuntos e 634 recursos; `quantilica aneel list` mostra todos, com o que o fetcher baixa marcado.

## Qualidade do fornecimento

| Dataset | O que é | Granularidade | Cobertura | Página |
|---|---|---|---|---|
| `continuidade` | Indicadores coletivos de continuidade (DEC, FEC) | mensal, por conjunto | 2000 em diante | [continuidade](datasets/continuidade.md) |
| `continuidade-limite` | Limites de DEC e FEC | anual, por conjunto | 1990 em diante | [continuidade-limite](datasets/continuidade-limite.md) |
| `continuidade-atributos` | Atributos dos conjuntos | anual, por conjunto | 2008 em diante | [continuidade-atributos](datasets/continuidade-atributos.md) |
| `interrupcoes-v1` | Interrupções nas redes de distribuição, 2017 a 2025 | por interrupção | 2017 a 2025 | [interrupcoes-v1](datasets/interrupcoes-v1.md) |
| `interrupcoes-v2` | Interrupções, esquema novo | por interrupção | 2026 em diante | [interrupcoes-v2](datasets/interrupcoes-v2.md) |

## Tarifas

| Dataset | O que é | Granularidade | Cobertura | Página |
|---|---|---|---|---|
| `componentes-tarifarias` | Componentes das tarifas homologadas | por vigência | 2012 em diante | [componentes-tarifarias](datasets/componentes-tarifarias.md) |
| `tarifas-distribuidoras` | Tarifas de aplicação (TUSD e TE) | por vigência | 2010 em diante | [tarifas-distribuidoras](datasets/tarifas-distribuidoras.md) |
| `bandeiras-acionamento` | Bandeira acionada por mês | mensal | 2015 em diante | [bandeiras-acionamento](datasets/bandeiras-acionamento.md) |
| `bandeiras-adicional` | Adicional de cada bandeira | por resolução | 2015 em diante | [bandeiras-adicional](datasets/bandeiras-adicional.md) |
| `bandeiras-conta-bandeira` | Conta Bandeira por distribuidora | mensal | 2015 em diante | [bandeiras-conta-bandeira](datasets/bandeiras-conta-bandeira.md) |

## Geração

| Dataset | O que é | Granularidade | Cobertura | Página |
|---|---|---|---|---|
| `siga-empreendimentos` | Empreendimentos de geração (SIGA) | retrato do dia | retrato do dia | [siga-empreendimentos](datasets/siga-empreendimentos.md) |

## Como a ANEEL publica

- A ANEEL mantém um portal CKAN de dados abertos (https://dadosabertos.aneel.gov.br) com 12 grupos temáticos e uma organização. Cada conjunto tem recursos em CSV, ZIP, Parquet, XML ou JSON e um dicionário de dados em PDF. A licença declarada no CKAN é a Open Database License (ODbL).
- **O mesmo dado costuma sair em mais de um formato** (CSV, ZIP e Parquet; às vezes XML e JSON). O fetcher escolhe **um** por conteúdo: ZIP (com o CSV dentro), depois CSV, depois Parquet. O Parquet da ANEEL converte identificadores como `NumCPFCNPJ` e `NumCNPJDistribuidora` para inteiro e perde o zero à esquerda, e converte datas; o lake parte do texto do CSV, que preserva o zero à esquerda, e aplica o tipo de cada coluna pelo contrato. O custo é o volume: os CSV de `componentes-tarifarias` somam 5,4 GB contra cerca de 80 MB do Parquet.
- Vários CSV são **regerados todo dia sem mudança de dado**: a coluna `DatGeracaoConjuntoDados` e o `ETag` mudam. O fetcher compara o conteúdo sem essa coluna e descarta a versão nova quando só o carimbo mudou; o lake não é reconvertido.
- O portal **recusa conexões TLS** por alguns minutos depois de cerca de 140 requisições seguidas, e um `429` chega como página HTML. O fetcher espaça as requisições (uma a cada 2 s), usa poucas conexões e pausa o host inteiro num `429`.
- Cerca de uma dúzia de recursos pequenos **redirecionam para a própria URL** (por exemplo `tarifasocial.csv`). O fetcher os trata como mortos na fonte: corta o laço na primeira volta e os conta como pulados.
- O `sync` padrão baixa só os datasets acima. Os demais conjuntos (beneficiários da CDE, com cerca de 33 GB, MMGD, SAMP, ocorrências emergenciais, entre outros) aparecem no `list` e se baixam sob pedido (`sync pedido`, `sync tudo`); ainda não têm conversor para o lake. Cada um ocupa no bruto uma pasta com o nome do conjunto sem artigos, preposições, o nome da fonte e anos (`beneficiarios-da-cde` vira `beneficiarios-cde`), e o arquivo começa pelo nome da pasta.

## Como os conjuntos se relacionam

- `continuidade`, `continuidade-limite` e `continuidade-atributos` compartilham o conjunto de unidades consumidoras (`ideconjundconsumidoras`) e o CNPJ da distribuidora (`numcnpj`).
- `componentes-tarifarias` e `tarifas-distribuidoras` descrevem as mesmas tarifas por ângulos diferentes (componentes por resolução e classe, tarifas de aplicação); ligam-se pela distribuidora (CNPJ) e pela resolução homologatória.
- `bandeiras-acionamento` e `bandeiras-adicional` dão, juntos, a bandeira e o adicional de cada mês.

## Quebras que valem para mais de um dataset

| Desde | Mudança | Afeta |
|---|---|---|
| 2026-01 | O esquema das interrupções passa de 18 para 26 colunas, com chave nova (`codinterrupcao`) e dois dicionários | `interrupcoes-v1`, `interrupcoes-v2` |
- No lake as colunas chegam tipadas, com nomes descritivos em português: datas como `date`, instantes como `timestamp` sem fuso, contagens como `int32`, valores em reais como `decimal` e `Sim`/`Não` como lógico; CNPJ, códigos e textos ficam `string`. Os números que a ANEEL publica sem parte inteira (`,00`) ou em notação científica com vírgula ficam `string`, com vírgula decimal, porque o conversor ainda não os lê: a página de cada dataset diz quais. O dicionário de cada coluna (nome na fonte, tipo, descrição e unidade) está na tabela Variáveis de cada página e deriva do contrato de colunas do fetcher.
