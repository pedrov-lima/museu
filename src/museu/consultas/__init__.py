"""Consultas SQL em arquivos .sql, com parâmetros nomeados.

Manter o SQL em arquivos separados deixa as consultas testáveis no psql e
mantém o código Python sem strings SQL. Os valores sempre vão como
parâmetros (nunca concatenados), o que evita injeção de SQL.
"""

from importlib import resources


def sql_de(nome: str) -> str:
    return (resources.files("museu") / "consultas" / f"{nome}.sql").read_text(
        encoding="utf-8"
    )
