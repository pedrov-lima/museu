from importlib import resources


def sql_de(nome: str) -> str:
    return (resources.files("museu") / "consultas" / f"{nome}.sql").read_text(
        encoding="utf-8"
    )