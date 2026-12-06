"""Pool de conexões com o PostgreSQL.

Concentra a criação das conexões em um único ponto. Os serviços usam
`db.pool().connection()` para abrir uma transação: commit ao sair do bloco,
rollback se houver exceção.
"""

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from . import config

_pool: ConnectionPool | None = None


def pool() -> ConnectionPool:
    """Pool único de conexões, criado na primeira chamada.

    Reaproveitar conexões evita abrir uma nova a cada requisição da API.
    row_factory=dict_row devolve cada linha como dicionário, que a CLI e a
    API convertem direto em tabela ou JSON.
    """
    global _pool
    if _pool is None:
        _pool = ConnectionPool(
            config.conninfo(),
            max_size=config.POOL_MAX,
            kwargs={"row_factory": dict_row},
            open=True,
        )
    return _pool


def fechar() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None
