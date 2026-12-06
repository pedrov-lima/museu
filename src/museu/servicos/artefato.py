from psycopg import errors as pgerr

from .. import db
from ..dto import ArtefatoAtualizacao, ArtefatoNovo, validar
from ..erros import DadosInvalidos, NaoEncontrado, traduzir
from ..repositorios import artefato as repo


def _nao_encontrado(id_):
    return NaoEncontrado(f"Artefato {id_} não encontrado.")


def criar(**campos):
    dados = validar(ArtefatoNovo, **campos)
    try:
        with db.pool().connection() as conn:
            return repo.inserir(conn, dados.model_dump())
    except pgerr.IntegrityError as e:
        raise traduzir(e) from e


def obter(id_):
    with db.pool().connection() as conn:
        linha = repo.obter(conn, id_)
    if linha is None:
        raise _nao_encontrado(id_)
    return linha


def listar(nome=None, civilizacao=None, periodo=None, local=None, limite=20, pagina=1):
    if not 1 <= limite <= 100:
        raise DadosInvalidos(["O limite deve estar entre 1 e 100."])
    if pagina < 1:
        raise DadosInvalidos(["A página deve ser maior ou igual a 1."])
    filtros = {
        "nome": f"%{nome.strip()}%" if nome and nome.strip() else None,
        "civilizacao": civilizacao,
        "periodo": periodo,
        "local": local,
        "limite": limite,
        "offset": (pagina - 1) * limite,
    }
    with db.pool().connection() as conn:
        return repo.listar(conn, filtros)


def atualizar(id_, **campos):
    dados = validar(ArtefatoAtualizacao, **campos).model_dump()
    if all(v is None for v in dados.values()):
        raise DadosInvalidos(["Informe ao menos um campo para atualizar."])
    try:
        with db.pool().connection() as conn:
            linha = repo.atualizar(conn, id_, dados)
    except pgerr.IntegrityError as e:
        raise traduzir(e) from e
    if linha is None:
        raise _nao_encontrado(id_)
    return linha


def remover(id_):
    # Transação única: se o artefato estiver em exposição, o DELETE falha
    # e a remoção das categorias é desfeita (nada fica gravado).
    try:
        with db.pool().connection() as conn:
            repo.remover_categorias(conn, id_)
            apagados = repo.remover(conn, id_)
    except pgerr.IntegrityError as e:
        raise traduzir(e) from e
    if apagados == 0:
        raise _nao_encontrado(id_)
