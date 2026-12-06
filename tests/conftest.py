import os
import uuid

import psycopg
import pytest
from psycopg import sql

from museu import banco, config, db

NOME_TESTE = f"museu_teste_{uuid.uuid4().hex[:8]}"


@pytest.fixture(scope="session", autouse=True)
def banco_de_teste():
    original = os.environ.get("PGDATABASE")
    os.environ["PGDATABASE"] = NOME_TESTE
    banco.criar()  # cria o banco descartável, o esquema e as visões
    yield
    db.fechar()
    with psycopg.connect(config.conninfo("postgres"), autocommit=True) as conn:
        conn.execute(
            sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(
                sql.Identifier(NOME_TESTE)
            )
        )
    if original is None:
        os.environ.pop("PGDATABASE", None)
    else:
        os.environ["PGDATABASE"] = original


@pytest.fixture(autouse=True)
def dados_de_exemplo(banco_de_teste):
    banco.povoar(limpar=True)  # estado conhecido antes de cada teste


@pytest.fixture
def consultar():
    def _consultar(consulta, params=None):
        with db.pool().connection() as conn:
            return conn.execute(consulta, params or {}).fetchall()

    return _consultar
