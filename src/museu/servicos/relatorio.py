from datetime import date

from .. import db
from ..erros import DadosInvalidos
from ..repositorios import relatorio as repo


def _consultar(nome, params):
    with db.pool().connection() as conn:
        return repo.executar(conn, nome, params)


def _nao_negativo(valor, rotulo):
    if valor < 0:
        raise DadosInvalidos([f"{rotulo} não pode ser negativo."])


def artefatos(ano=None):
    if ano is not None and not 1 <= ano <= 9999:
        raise DadosInvalidos(["Ano inválido."])
    return _consultar("rel_artefatos", {"ano": ano})


def civilizacoes(nome=None):
    like = f"%{nome.strip()}%" if nome and nome.strip() else None
    return _consultar("rel_civilizacoes", {"nome": like})


def categorias(minimo=0):
    _nao_negativo(minimo, "O mínimo de artefatos")
    return _consultar("rel_categorias", {"min": minimo})


def exposicoes(em=None):
    if em is not None:
        try:
            em = date.fromisoformat(str(em))
        except ValueError:
            raise DadosInvalidos(["A data deve estar no formato AAAA-MM-DD."])
    return _consultar("rel_exposicoes", {"em": em})


def exposicoes_pequenas(maximo=2):
    _nao_negativo(maximo, "O máximo de artefatos")
    return _consultar("rel_exposicoes_pequenas", {"max": maximo})


def ranking_civilizacoes(minimo=0):
    _nao_negativo(minimo, "O mínimo de artefatos")
    return _consultar("rel_ranking_civilizacoes", {"min": minimo})
