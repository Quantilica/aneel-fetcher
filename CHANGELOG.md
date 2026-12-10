# Changelog

Todas as mudanças notáveis deste projeto serão documentadas neste arquivo.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Semantic Versioning](https://semver.org/lang/pt-BR/).

## [Não lançado]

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
