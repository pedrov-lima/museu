"""Criação e povoamento do banco.

Os scripts ficam em sql/ e são executados em uma única transação: ou tudo é
aplicado, ou nada muda. Nenhum comando sobrescreve dados existentes sem uma
opção explícita (--recriar, --limpar)."""

import os
from importlib import resources

import psycopg
from psycopg import sql

from . import config
from .erros import ErroDominio, EsquemaJaExiste

SQL_DIR = resources.files("museu") / "sql"


def _ler(nome: str) -> str:
    return (SQL_DIR / nome).read_text(encoding="utf-8")


def garantir_banco() -> None:
    """CREATE DATABASE não roda em transação, por isso autocommit."""
    nome = os.environ.get("PGDATABASE", "museu")
    with psycopg.connect(config.conninfo("postgres"), autocommit=True) as conn:
        existe = conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (nome,)
        ).fetchone()
        if not existe:
            conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(nome)))


def criar(recriar: bool = False) -> None:
    """Cria o esquema (tabelas, restrições e visões) numa única transação.

    Se o esquema já existe, recusa, a menos que recriar=True. O CREATE
    DATABASE fica fora da transação (garantir_banco), pois o PostgreSQL não
    permite executá-lo dentro de uma.
    """
    garantir_banco()
    # O bloco with é uma única transação: commit no fim, rollback se der erro.
    with psycopg.connect(config.conninfo()) as conn:
        existe = conn.execute(
            "SELECT to_regclass('public.artefato') IS NOT NULL"
        ).fetchone()[0]
        if existe and not recriar:
            raise EsquemaJaExiste(
                "O esquema já existe. Use --recriar para apagar e criar de novo."
            )
        if existe:
            conn.execute(_ler("remover.sql"))
        conn.execute(_ler("01_esquema.sql"))
        if (SQL_DIR / "02_visoes.sql").is_file():
            conn.execute(_ler("02_visoes.sql"))


TABELAS = [
    "exposicao",
    "categoria",
    "periodo_historico",
    "local_de_origem",
    "civilizacao",
    "artefato",
]


def povoar(limpar: bool = False) -> None:
    """Carrega os dados de exemplo numa única transação, sem duplicar.

    Recusa se já houver dados, a menos que limpar=True (que reinicia os ids
    com RESTART IDENTITY, pois o script de dados usa ids fixos nas ligações).
    """
    with psycopg.connect(config.conninfo()) as conn:
        existe = conn.execute(
            "SELECT to_regclass('public.artefato') IS NOT NULL"
        ).fetchone()[0]
        if not existe:
            raise ErroDominio("O esquema não existe. Rode 'museu banco criar'.")
        tem_dados = any(
            conn.execute(
                sql.SQL("SELECT EXISTS (SELECT 1 FROM {})").format(sql.Identifier(t))
            ).fetchone()[0]
            for t in TABELAS
        )
        if tem_dados and not limpar:
            raise ErroDominio(
                "Já existem dados. Use --limpar para trocá-los pelos de exemplo."
            )
        if tem_dados:
            conn.execute(_ler("limpar_dados.sql"))
        conn.execute(_ler("03_dados_exemplo.sql"))
