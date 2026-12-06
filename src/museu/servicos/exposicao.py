from datetime import date

from psycopg import errors as pgerr

from .. import db
from ..dto import ArtefatosNaExposicao, ExposicaoAtualizacao, ExposicaoNova, validar
from ..erros import Conflito, DadosInvalidos, NaoEncontrado, traduzir
from ..repositorios import exposicao as repo


def _nao_encontrada(id_):
    return NaoEncontrado(f"Exposição {id_} não encontrada.")


def criar(**campos):
    dados = validar(ExposicaoNova, **campos)
    try:
        with db.pool().connection() as conn:
            return repo.inserir(conn, dados.model_dump())
    except pgerr.IntegrityError as e:
        raise traduzir(e) from e


def obter(id_):
    with db.pool().connection() as conn:
        linha = repo.obter(conn, id_)
    if linha is None:
        raise _nao_encontrada(id_)
    return linha


def listar(nome=None, em=None, limite=20, pagina=1):
    if not 1 <= limite <= 100:
        raise DadosInvalidos(["O limite deve estar entre 1 e 100."])
    if pagina < 1:
        raise DadosInvalidos(["A página deve ser maior ou igual a 1."])
    if em is not None:
        try:
            em = date.fromisoformat(str(em))
        except ValueError:
            raise DadosInvalidos(["A data deve estar no formato AAAA-MM-DD."])
    filtros = {
        "nome": f"%{nome.strip()}%" if nome and nome.strip() else None,
        "em": em,
        "limite": limite,
        "offset": (pagina - 1) * limite,
    }
    with db.pool().connection() as conn:
        return repo.listar(conn, filtros)


def atualizar(id_, **campos):
    dados = validar(ExposicaoAtualizacao, **campos).model_dump()
    if all(v is None for v in dados.values()):
        raise DadosInvalidos(["Informe ao menos um campo para atualizar."])
    try:
        with db.pool().connection() as conn:
            linha = repo.atualizar(conn, id_, dados)
    except pgerr.IntegrityError as e:  # inclui ck_exposicao_datas
        raise traduzir(e) from e
    if linha is None:
        raise _nao_encontrada(id_)
    return linha


def remover(id_):
    # Os vínculos com categorias são apagados e depois o artefato, na mesma
    # transação. Se o artefato estiver em alguma exposição, o DELETE viola
    # fk_exposicao_artefato_artefato e o rollback restaura as categorias.
    try:
        with db.pool().connection() as conn:
            repo.remover_artefatos(conn, id_)
            apagadas = repo.remover(conn, id_)
    except pgerr.IntegrityError as e:
        raise traduzir(e) from e
    if apagadas == 0:
        raise _nao_encontrada(id_)


def adicionar_artefatos(id_exposicao, artefatos):
    """Vincula artefatos a uma exposição.

    Regra de domínio que uma restrição do banco não garante: um artefato não
    pode estar em duas exposições com períodos sobrepostos.

    Passos, todos na MESMA transação:
      1. trava a exposição e os artefatos (FOR UPDATE), para que duas
         operações simultâneas não passem pela verificação ao mesmo tempo;
      2. confere se todos os artefatos existem;
      3. busca conflitos de período com outras exposições;
      4. só então insere todos os vínculos.
    Se qualquer passo levantar erro, o rollback desfaz tudo: nada é gravado.
    """
    dados = validar(ArtefatosNaExposicao, artefatos=artefatos)
    ids = sorted(set(dados.artefatos))
    try:
        # Transação única: qualquer exceção abaixo desfaz tudo (rollback).
        with db.pool().connection() as conn:
            expo = repo.bloquear(conn, id_exposicao)
            if expo is None:
                raise _nao_encontrada(id_exposicao)
            existentes = {r["id_artefato"] for r in repo.bloquear_artefatos(conn, ids)}
            faltando = [i for i in ids if i not in existentes]
            if faltando:
                lista = ", ".join(map(str, faltando))
                raise NaoEncontrado(f"Artefato(s) não encontrado(s): {lista}.")
            conflitos = repo.conflitos(
                conn,
                {
                    "exposicao": id_exposicao,
                    "ids": ids,
                    "inicio": expo["data_inicio"],
                    "fim": expo["data_fim"],
                },
            )
            if conflitos:
                partes = [
                    f"artefato {c['id_artefato']} ({c['artefato']}) já está em "
                    f"'{c['exposicao']}' ({c['id_exposicao']}) com período sobreposto"
                    for c in conflitos
                ]
                raise Conflito("; ".join(partes) + ".")
            repo.vincular(conn, id_exposicao, ids)
    except pgerr.IntegrityError as e:
        raise traduzir(e) from e
    return {"id_exposicao": id_exposicao, "artefatos_adicionados": ids}
