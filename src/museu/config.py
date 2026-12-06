"""Configuração da conexão, lida das variáveis PG* do ambiente.

Nenhuma senha fica no código: tudo vem do arquivo .env (ou do ambiente).
Como a aplicação só usa essas variáveis, o mesmo código funciona com banco
local, na nuvem ou no Docker, bastando trocar o .env.
"""

import os

from dotenv import load_dotenv

load_dotenv(override=False)  # variáveis do ambiente têm prioridade


def conninfo(dbname: str | None = None) -> str:
    """Monta a string de conexão do Psycopg.

    dbname permite apontar para outro banco (ex.: 'postgres', usado para
    criar o banco da aplicação). Os valores padrão deixam a execução local
    funcionar sem configuração extra.
    """
    g = os.environ.get
    return (
        f"host={g('PGHOST', 'localhost')} port={g('PGPORT', '5432')} "
        f"dbname={dbname or g('PGDATABASE', 'museu')} "
        f"user={g('PGUSER', 'postgres')} password={g('PGPASSWORD', '')} "
        f"sslmode={g('PGSSLMODE', 'prefer')}"
    )


POOL_MAX = int(os.environ.get("POOL_MAX", "5"))
