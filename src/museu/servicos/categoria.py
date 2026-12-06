from psycopg import errors as pgerr

from .. import db
from ..dto import CategoriaAtualizacao, CategoriaNova, validar
from ..erros import DadosInvalidos, NaoEncontrado, traduzir
from ..repositorios import categoria as repo


def _nao_encontrada(id_):
    return NaoEncontrado(f"Categoria {id_} não encontrada.")


def criar(nome):
    dados = validar(CategoriaNova, nome=nome)
    try:
        with db.pool().connection() as conn:  # commit no fim, rollback se falhar
            return repo.inserir(conn, dados.nome)
    except pgerr.IntegrityError as e:
        raise traduzir(e) from e


def obter(id_):
    with db.pool().connection() as conn:
        linha = repo.obter(conn, id_)
    if linha is None:
        raise _nao_encontrada(id_)
    return linha


def listar(nome=None, limite=20, pagina=1):
    if not 1 <= limite <= 100:
        raise DadosInvalidos(["O limite deve estar entre 1 e 100."])
    if pagina < 1:
        raise DadosInvalidos(["A página deve ser maior ou igual a 1."])
    like = f"%{nome.strip()}%" if nome and nome.strip() else None
    with db.pool().connection() as conn:
        return repo.listar(conn, like, limite, (pagina - 1) * limite)


def atualizar(id_, nome=None):
    dados = validar(CategoriaAtualizacao, nome=nome)
    if dados.nome is None:
        raise DadosInvalidos(["Informe ao menos um campo para atualizar."])
    try:
        with db.pool().connection() as conn:
            linha = repo.atualizar(conn, id_, dados.nome)
    except pgerr.IntegrityError as e:
        raise traduzir(e) from e
    if linha is None:
        raise _nao_encontrada(id_)
    return linha


def remover(id_):
    try:
        with db.pool().connection() as conn:
            apagadas = repo.remover(conn, id_)
    except pgerr.IntegrityError as e:
        raise traduzir(e) from e
    if apagadas == 0:
        raise _nao_encontrada(id_)
