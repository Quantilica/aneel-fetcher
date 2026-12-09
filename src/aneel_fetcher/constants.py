"""Constantes da fonte: endereço do CKAN, política de tráfego e escolha de formato."""

from __future__ import annotations

from quantilica.core.http import HostPolicy

SOURCE_ID = "aneel"

CKAN_BASE_URL = "https://dadosabertos.aneel.gov.br"
"""Raiz do portal CKAN da ANEEL (a API fica em ``/api/3/action/``)."""

CKAN_HOST = "dadosabertos.aneel.gov.br"

#: Cortesia com o portal. Na sondagem de 29/10/2026 o host recusou TLS por alguns
#: minutos depois de ~140 requisições seguidas, e um 429 chega como página HTML. O
#: espaçamento de 2 s (0,5 req/s) fica abaixo do que derrubou o host; poucas
#: conexões simultâneas; qualquer 429 pausa o host inteiro (``Retry-After`` quando
#: houver, senão 30 s dobrando até 10 min). O disjuntor (``breaker_threshold``) fica
#: desligado: ele não teve segunda revisão no core. Os recursos que redirecionam
#: para a própria URL são cortados por ``client.SelfRedirectGuard`` (o
#: ``max_redirects`` da política ainda não vale no core).
HOST_POLICY = HostPolicy(
    min_interval=2.0,
    max_concurrency=2,
    backoff_base=30.0,
    backoff_max=600.0,
)

#: Páginas por requisição do ``package_search`` (72 conjuntos cabem numa só).
CKAN_PAGE_ROWS = 100

#: Preferência de representação quando o mesmo conteúdo sai em mais de um formato.
#: ZIP (com o CSV dentro) e CSV trazem o texto original, sem perda; o ZIP vence
#: porque é bem menor. O Parquet da ANEEL converte identificadores para inteiro
#: (``NumCPFCNPJ`` e ``NumCNPJDistribuidora`` perdem o zero à esquerda) e datas para
#: ``date32``: só entra quando a fonte não publica CSV nem ZIP do mesmo conteúdo.
FORMAT_PREFERENCE: tuple[str, ...] = ("ZIP", "CSV", "PARQUET")

#: ``Content-Type``/extensão que cada formato escolhido grava no bruto.
FORMAT_EXT: dict[str, str] = {"ZIP": "zip", "CSV": "csv", "PARQUET": "parquet"}

#: Um recurso redirecionado para a própria URL (laço de 302) é "morto na fonte".
DEAD_IN_SOURCE_REASON = "dead-in-source"

#: Motivo registrado quando um arquivo regerado sem mudança de dado é descartado.
REGENERATED_REASON = "regenerated-no-change"

#: Coluna com a data de geração do arquivo; é a única que muda numa regeração.
STAMP_COLUMN = "DatGeracaoConjuntoDados"

#: Ano a partir do qual o esquema das interrupções é o segundo (26 colunas).
INTERRUPCOES_V2_FROM = 2026
