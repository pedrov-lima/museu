import os
from dotenv import load_dotenv

load_dotenv(override=False)  # variáveis do ambiente têm prioridade


def conninfo(dbname: str | None = None) -> str:
    g = os.environ.get
    return (
        f"host={g('PGHOST', 'localhost')} port={g('PGPORT', '5432')} "
        f"dbname={dbname or g('PGDATABASE', 'museu')} "
        f"user={g('PGUSER', 'postgres')} password={g('PGPASSWORD', '')} "
        f"sslmode={g('PGSSLMODE', 'prefer')}"
    )


POOL_MAX = int(os.environ.get("POOL_MAX", "5"))