"""Interface de linha de comando (item 15), feita com argparse.

Só lê argumentos, chama os serviços e formata a saída; não contém SQL nem
regras de negócio. Códigos de saída:
    0  sucesso
    1  erro de validação ou de regra de negócio
    2  uso incorreto (tratado pelo próprio argparse)
    3  banco de dados indisponível
"""

import argparse
import json
import sys

import psycopg

from . import banco, db
from .erros import ErroDominio
from .servicos import artefato as art
from .servicos import categoria as cat
from .servicos import exposicao as exp
from .servicos import relatorio as rel


def montar_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="museu")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    sub = p.add_subparsers(dest="grupo", required=True)

    b = sub.add_parser("banco").add_subparsers(dest="acao", required=True)
    b.add_parser("criar").add_argument("--recriar", action="store_true")
    b.add_parser("povoar").add_argument("--limpar", action="store_true")

    c = sub.add_parser("categoria").add_subparsers(dest="acao", required=True)
    lis = c.add_parser("listar")
    lis.add_argument("--nome")
    lis.add_argument("--limite", type=int, default=20)
    lis.add_argument("--pagina", type=int, default=1)
    c.add_parser("obter").add_argument("id", type=int)
    c.add_parser("criar").add_argument("--nome", required=True)
    atu = c.add_parser("atualizar")
    atu.add_argument("id", type=int)
    atu.add_argument("--nome")
    c.add_parser("remover").add_argument("id", type=int)

    a = sub.add_parser("artefato").add_subparsers(dest="acao", required=True)
    lis = a.add_parser("listar")
    lis.add_argument("--nome")
    lis.add_argument("--civilizacao", type=int)
    lis.add_argument("--periodo", type=int)
    lis.add_argument("--local", type=int)
    lis.add_argument("--limite", type=int, default=20)
    lis.add_argument("--pagina", type=int, default=1)
    a.add_parser("obter").add_argument("id", type=int)
    cri = a.add_parser("criar")
    cri.add_argument("--nome", required=True)
    cri.add_argument("--local", type=int, required=True)
    cri.add_argument("--periodo", type=int, required=True)
    cri.add_argument("--civilizacao", type=int, required=True)
    cri.add_argument("--data-aquisicao", required=True, help="AAAA-MM-DD")
    cri.add_argument("--descricao")
    atu = a.add_parser("atualizar")
    atu.add_argument("id", type=int)
    atu.add_argument("--nome")
    atu.add_argument("--local", type=int)
    atu.add_argument("--periodo", type=int)
    atu.add_argument("--civilizacao", type=int)
    atu.add_argument("--data-aquisicao", help="AAAA-MM-DD")
    atu.add_argument("--descricao")
    a.add_parser("remover").add_argument("id", type=int)

    e = sub.add_parser("exposicao").add_subparsers(dest="acao", required=True)
    lis = e.add_parser("listar")
    lis.add_argument("--nome")
    lis.add_argument("--em", help="exposições ativas na data AAAA-MM-DD")
    lis.add_argument("--limite", type=int, default=20)
    lis.add_argument("--pagina", type=int, default=1)
    e.add_parser("obter").add_argument("id", type=int)
    cri = e.add_parser("criar")
    cri.add_argument("--nome", required=True)
    cri.add_argument("--inicio", required=True, help="AAAA-MM-DD")
    cri.add_argument("--fim", required=True, help="AAAA-MM-DD")
    atu = e.add_parser("atualizar")
    atu.add_argument("id", type=int)
    atu.add_argument("--nome")
    atu.add_argument("--inicio", help="AAAA-MM-DD")
    atu.add_argument("--fim", help="AAAA-MM-DD")
    e.add_parser("remover").add_argument("id", type=int)
    ad = e.add_parser("adicionar-artefatos", help="vincula artefatos a uma exposição")
    ad.add_argument("id", type=int)
    ad.add_argument("--artefatos", type=int, nargs="+", required=True)

    r = sub.add_parser("relatorio").add_subparsers(dest="acao", required=True)
    r.add_parser("artefatos").add_argument("--ano", type=int)
    r.add_parser("civilizacoes").add_argument("--nome")
    r.add_parser("categorias").add_argument("--min", type=int, default=0)
    r.add_parser("exposicoes").add_argument("--em", help="AAAA-MM-DD")
    r.add_parser("exposicoes-pequenas").add_argument(
        "--max-artefatos", type=int, default=2
    )
    r.add_parser("ranking-civilizacoes").add_argument("--min", type=int, default=0)
    return p


def _categoria(a):
    if a.acao == "listar":
        return cat.listar(a.nome, a.limite, a.pagina)
    if a.acao == "obter":
        return cat.obter(a.id)
    if a.acao == "criar":
        return cat.criar(a.nome)
    if a.acao == "atualizar":
        return cat.atualizar(a.id, a.nome)
    cat.remover(a.id)
    return "Categoria removida."


def _artefato(a):
    if a.acao == "listar":
        return art.listar(a.nome, a.civilizacao, a.periodo, a.local, a.limite, a.pagina)
    if a.acao == "obter":
        return art.obter(a.id)
    if a.acao == "criar":
        return art.criar(
            nome=a.nome,
            id_local=a.local,
            id_periodo=a.periodo,
            id_civilizacao=a.civilizacao,
            descricao=a.descricao,
            data_aquisicao=a.data_aquisicao,
        )
    if a.acao == "atualizar":
        return art.atualizar(
            a.id,
            nome=a.nome,
            id_local=a.local,
            id_periodo=a.periodo,
            id_civilizacao=a.civilizacao,
            descricao=a.descricao,
            data_aquisicao=a.data_aquisicao,
        )
    art.remover(a.id)
    return "Artefato removido."


def _exposicao(a):
    if a.acao == "listar":
        return exp.listar(a.nome, a.em, a.limite, a.pagina)
    if a.acao == "obter":
        return exp.obter(a.id)
    if a.acao == "criar":
        return exp.criar(nome=a.nome, data_inicio=a.inicio, data_fim=a.fim)
    if a.acao == "atualizar":
        return exp.atualizar(a.id, nome=a.nome, data_inicio=a.inicio, data_fim=a.fim)
    if a.acao == "adicionar-artefatos":
        return exp.adicionar_artefatos(a.id, a.artefatos)
    exp.remover(a.id)
    return "Exposição removida."


def _relatorio(a):
    if a.acao == "artefatos":
        return rel.artefatos(a.ano)
    if a.acao == "civilizacoes":
        return rel.civilizacoes(a.nome)
    if a.acao == "categorias":
        return rel.categorias(a.min)
    if a.acao == "exposicoes":
        return rel.exposicoes(a.em)
    if a.acao == "exposicoes-pequenas":
        return rel.exposicoes_pequenas(a.max_artefatos)
    return rel.ranking_civilizacoes(a.min)


def executar(a):
    if a.grupo == "banco":
        if a.acao == "criar":
            banco.criar(a.recriar)
            return "Esquema criado."
        banco.povoar(a.limpar)
        return "Dados carregados."
    return {
        "categoria": _categoria,
        "artefato": _artefato,
        "exposicao": _exposicao,
        "relatorio": _relatorio,
    }[a.grupo](a)


def imprimir(res, como_json):
    if isinstance(res, str):
        print(res)
    elif como_json:
        print(json.dumps(res, ensure_ascii=False, indent=2, default=str))
    else:
        linhas = res if isinstance(res, list) else [res]
        for linha in linhas:
            print("\t".join(str(v) for v in linha.values()))
        if not linhas:
            print("Nenhum registro.")


def main() -> None:
    args = montar_parser().parse_args()  # uso incorreto sai com 2
    try:
        imprimir(executar(args), args.json)
    except ErroDominio as e:
        print(f"Erro: {e}", file=sys.stderr)
        sys.exit(e.codigo_saida)
    except psycopg.OperationalError as e:
        print(f"Erro: banco de dados indisponível ({e})", file=sys.stderr)
        sys.exit(3)
    finally:
        db.fechar()
