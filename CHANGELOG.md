# Changelog

Todas as mudanças notáveis deste projeto serão documentadas neste arquivo.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [0.2.2] - 2027-01-01

### Alterado

- A base do catálogo passa a vir do `quantilica-core`; ids, URLs, nomes de arquivo e o plano do `check` não mudam. O piso sobe para `quantilica-core>=0.43.0`.

## [0.2.1] - 2026-12-29

### Alterado

- **O que era cópia local passa a vir do `quantilica-core` e do `quantilica-analytics`.** `cli.py` usa `load_host_app`/`standalone_main`; o `convert` do plugin vem de `lazy_lake_convert`; `contrato()` usa `load_packaged_contract` do `quantilica-analytics`; os quatro testes de molde (identidade, CLI autônoma, `convert` sem o extra e documentação) viram uma classe de `quantilica.core.testing`. Nenhum comportamento muda; a CLI autônoma deixa de alterar `sys.argv`. Os pisos sobem para `quantilica-core>=0.40.0`.

## [0.2.0] - 2026-12-26

### Adicionado

- **Contrato de colunas por dataset** (`src/aneel_fetcher/contratos/<dataset_id>.columns.toml`, empacotado com o fetcher e lido por `aneel_fetcher.lake.contrato()`): nomes descritivos, nome na fonte, tipo, formato, descrição e unidade de cada coluna dos 11 datasets. A tabela Variáveis das páginas em `docs/datasets/` passa a derivar dele, e cada dataset ganha o esquema de referência (`<dataset_id>.schema.json`).

### Alterado

- **BREAKING (para quem lê o lake): o Parquet passa a ser tipado e os nomes das colunas mudam** (`contract_version` 2, `quantilica.schema_version` 2). Datas viram `date`, instantes viram `timestamp` (sem fuso), contagens viram `int32`, valores em reais da Conta Bandeira e o adicional das bandeiras viram `decimal`, `Sim`/`Não` vira lógico; CNPJ, códigos e textos continuam `string`. Exemplos de nomes: `datgeracaoconjuntodados` → `data_geracao_arquivo`, `sigagente` → `sigla_agente`, `numcnpj`, `numcnpjdistribuidora` e `numcpfcnpj` → `cnpj`, `datcompetencia` → `competencia`, `vlrreceitafaturada` → `valor_receita_faturada`, `dscreh` → `descricao_resolucao_homologatoria`, `codinterrupcao` e `numordeminterrupcao` → `codigo_interrupcao`. `numano` (interrupções v1) e `anocompetencia` (v2), que repetem a partição `ano`, deixam de ser gravados. Um lake gerado por versões anteriores precisa ser reconstruído (`convert --force` não basta: misturaria colunas antigas e novas).
- **Os números que a fonte publica sem parte inteira (`,00`, `,64`) ou em notação científica com vírgula (`2,9999999999999999E-2`) passam a ser lidos como número** (antes eram `string`), e as colunas ganham nome padronizado: `adicional_bandeira` → `valor_adicional_bandeira` (`decimal(18,2)`), `indice_enviado` → `valor_indice_enviado` (`decimal(18,2)`, em `continuidade` e `continuidade-atributos`), `limite_indicador` → `valor_limite_indicador` (`decimal(18,2)`), `tarifa_tusd` e `tarifa_te` → `valor_tarifa_tusd` e `valor_tarifa_te` (`decimal(18,2)`), `potencia_outorgada_kw` e `garantia_fisica_kw` (`decimal(18,2)`, mesmo nome), `coordenada_norte` e `coordenada_leste` → `latitude` e `longitude` (`float64`) e `componente_tarifario_valor` → `valor_componente_tarifario` (`float64`, porque a fonte mistura até 17 casas e notação científica). Um valor com mais casas do que o `decimal` declara derruba o arquivo, sem arredondar. Em 499 linhas do SIGA a fonte publica `latitude` e `longitude` iguais a 0 para coordenada ausente, e o lake as mantém.
- Uma coluna do CSV que o contrato não declara faz a conversão do arquivo falhar; antes ela era gravada como texto. É o que mantém a era errada fora da pasta (`interrupcoes-v1` e `interrupcoes-v2`).
- O extra `analysis` passa a exigir `quantilica-analytics>=0.26.0` (o piso era 0.18.0), a primeira versão com o contrato de colunas tipado (`DataContract.from_toml`, `DatasetSpec(contract=)`) e com a declaração do dialeto de aspas; o `quantilica-core` que ela exige (0.38.0 ou mais) traz `SCHEMA_VERSION`.
- O descritor do dataset (`_dataset.json`) passa a registrar `schema_version` 2, gravado pelo conversor por especificação do `quantilica-analytics` a partir do contrato tipado; o fetcher não sobrescreve mais `convert` para carimbá-lo. Exige o `quantilica-analytics` com essa mudança (0.26.0 ou mais).
- Os testes de fidelidade e de documentação passam a comparar com o contrato, em vez dos nomes normalizados do cabeçalho.
- **O dialeto de aspas do CSV passa a ser declarado em todos os datasets** (`DatasetSpec(quote='"', escape='"')`: texto entre aspas duplas, aspa dobrada como escape). Sem declarar, o DuckDB adivinha o dialeto numa amostra do arquivo e, num CSV em que só os campos com apóstrofo vêm entre aspas, escolhe `'` como escape e descarta o apóstrofo do texto (`d'Oeste` viraria `dOeste`) sem erro. Com o `quantilica-analytics` 0.26.0 a conversão de `continuidade-atributos` e `siga-empreendimentos` já falhava por isso (a trava nova recusa o arquivo); os demais nove só passavam porque o detector acertou. O resultado da conversão não muda para eles (mesmas linhas, valores e textos). O piso do `quantilica-analytics` do extra `analysis` sobe para 0.26.0, a primeira versão com `DatasetSpec.quote` e `escape`. O piso do `quantilica-cli` do grupo de desenvolvimento sobe para 0.33.0 (os testes de `sync` falham com a 0.30.0 na resolução `lowest-direct`). Teste com CSV sintético de 2.600 linhas: falha sem a declaração e passa com ela, e todo `DatasetSpec` do pacote tem de declarar o dialeto.
- **Estado das páginas de documentação acertado pela primeira conversão real** (26/12/2026, uma amostra baixada da fonte de cada dataset, o menor período disponível nos anuais): os 11 datasets passam de `so-bruto` a `convertido`. O Parquet tem as mesmas linhas do bruto, os tipos do contrato, o mesmo número de valores não vazios e o mesmo comprimento total de texto em cada coluna, e todos os apóstrofos do bruto.
- As páginas de `bandeiras-conta-bandeira`, `componentes-tarifarias`, `interrupcoes-v1` e `tarifas-distribuidoras` registram as linhas repetidas que a fonte publica (medidas nas amostras convertidas). O arquivo de 2013 de `componentes-tarifarias`, republicado pela fonte em 19/12/2026, tem 1.467.308 linhas, das quais 733.547 distintas (descontada a data de geração): 733.440 aparecem duas vezes e 107, quatro. A leitura de 17/12/2026 tinha 733.654 linhas, a metade. A conversão preserva o que a fonte entrega, sem deduplicar: quem soma valores deve deduplicar antes.

## [0.1.0] - 2026-12-09

### Adicionado

- Testes da política de frescor declarada (nome estável com o `Last-Modified`) e da saída do `convert` sem o extra `analysis`.
- Teste que percorre o catálogo gravado do CKAN e confere que o grupo, a pasta do bruto e o prefixo do arquivo coincidem, que cada dataset vem de um só conjunto, que os arquivos não colidem e que todos os ids seguem a gramática.
- Primeira versão do `aneel-fetcher` (`quantilica aneel`), a partir do `fetcher-template`.
- `list`: catálogo completo do CKAN da ANEEL (72 conjuntos e 634 recursos em 9/12/2026), com o que é baixado marcado (`padrao`, `pedido` ou `catalogo`) e o motivo de cada recurso que não é (documentação, gêmeo em outro formato, atalho externo).
- `sync`: baixa uma representação por conteúdo, na ordem ZIP, CSV, Parquet (o Parquet da ANEEL converte `NumCPFCNPJ` e `NumCNPJDistribuidora` para inteiro e perde o zero à esquerda). O conjunto padrão são 9 datasets (continuidade DEC e FEC, componentes tarifárias, tarifas das distribuidoras, bandeiras tarifárias e empreendimentos de geração do SIGA); as interrupções e os demais conjuntos do portal são baixados sob pedido (`sync interrupcoes`, `sync pedido`, `sync tudo` ou o nome do conjunto).
- Política de tráfego por host (`HostPolicy` do core): uma requisição a cada 2 s, no máximo 2 conexões e pausa do host inteiro num `429` (com corpo HTML ou não). O catálogo é pedido ao CKAN uma única vez por processo.
- Recursos que redirecionam para a própria URL (por exemplo `tarifasocial.csv`) são cortados na primeira volta e contados como pulados (`dead-in-source`), não como erro; o `check` os devolve como `skip-unavailable`.
- Arquivo regerado sem mudança de dado: depois de cada download o hash normalizado do CSV (sem `DatGeracaoConjuntoDados`) é comparado com o da versão anterior; se só o carimbo mudou, a versão nova é descartada (`regenerated-no-change`) e o lake não é reconvertido. Vale para CSV e para ZIP com um único CSV.
- Conversor do lake (extra `analysis`) para 11 datasets, com todas as colunas da fonte gravadas como texto: `continuidade` (partição `decada`), `continuidade-limite`, `continuidade-atributos`, `componentes-tarifarias` (`ano`), `bandeiras-acionamento`, `bandeiras-adicional`, `bandeiras-conta-bandeira`, `siga-empreendimentos`, `tarifas-distribuidoras`, `interrupcoes-v1` (2017 a 2025, 18 colunas, `ano`) e `interrupcoes-v2` (2026 em diante, 26 colunas, `ano`). Um arquivo da era errada falha na conversão, em vez de virar um Parquet com colunas faltando. O conversor traz `inventory()`.
- Documentação dos dados em `docs/` (página da fonte e uma página por dataset, com o dicionário de todas as variáveis), verificada por teste.
