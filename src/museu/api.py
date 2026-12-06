"""Interface web, feita com FastAPI.

Usa os mesmos serviços da CLI. Os erros do domínio viram status HTTP, sempre
no formato {"erros": [...]}:
    422  dados inválidos ou regra violada
    404  registro não encontrado
    409  duplicidade, referência ou conflito de regra
    503  banco indisponível ou esquema inexistente
"""

from contextlib import asynccontextmanager
from typing import Any

import psycopg
from fastapi import Body, FastAPI, Query
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from . import db
from .erros import Conflito, DadosInvalidos, EsquemaJaExiste, NaoEncontrado
from .servicos import artefato as art
from .servicos import categoria as cat
from .servicos import exposicao as exp
from .servicos import relatorio as rel


@asynccontextmanager
async def lifespan(app):
    yield
    db.fechar()


app = FastAPI(title="API do Museu", lifespan=lifespan)


def _erro(status, mensagens):
    return JSONResponse(status_code=status, content={"erros": mensagens})


@app.exception_handler(DadosInvalidos)
async def _invalidos(request, e):
    return _erro(422, e.mensagens)


@app.exception_handler(NaoEncontrado)
async def _nao_encontrado(request, e):
    return _erro(404, [str(e)])


@app.exception_handler(Conflito)
async def _conflito(request, e):
    return _erro(409, [str(e)])


@app.exception_handler(EsquemaJaExiste)
async def _esquema(request, e):
    return _erro(409, [str(e)])


@app.exception_handler(RequestValidationError)
async def _requisicao(request, e):
    return _erro(
        422, ["Requisição inválida: verifique os parâmetros e o corpo enviado."]
    )


async def _indisponivel(request, e):
    return _erro(
        503, ["Banco indisponível ou esquema inexistente (rode 'museu banco criar')."]
    )


app.add_exception_handler(psycopg.OperationalError, _indisponivel)
app.add_exception_handler(psycopg.errors.UndefinedTable, _indisponivel)


CAMPOS_ARTEFATO = {
    "id_local",
    "id_periodo",
    "id_civilizacao",
    "nome",
    "descricao",
    "data_aquisicao",
}
CAMPOS_EXPOSICAO = {"nome", "data_inicio", "data_fim"}


def _so(corpo, permitidos):
    return {k: v for k, v in corpo.items() if k in permitidos}


# ---------- categorias ----------
@app.post("/categorias", status_code=201)
def criar_categoria(corpo: dict[str, Any] = Body(...)):
    return cat.criar(corpo.get("nome"))


@app.get("/categorias")
def listar_categorias(nome: str | None = None, limite: int = 20, pagina: int = 1):
    return cat.listar(nome, limite, pagina)


@app.get("/categorias/{id_}")
def obter_categoria(id_: int):
    return cat.obter(id_)


@app.patch("/categorias/{id_}")
def atualizar_categoria(id_: int, corpo: dict[str, Any] = Body(...)):
    return cat.atualizar(id_, corpo.get("nome"))


@app.delete("/categorias/{id_}", status_code=204)
def remover_categoria(id_: int):
    cat.remover(id_)


# ---------- artefatos ----------
@app.post("/artefatos", status_code=201)
def criar_artefato(corpo: dict[str, Any] = Body(...)):
    return art.criar(**_so(corpo, CAMPOS_ARTEFATO))


@app.get("/artefatos")
def listar_artefatos(
    nome: str | None = None,
    civilizacao: int | None = None,
    periodo: int | None = None,
    local: int | None = None,
    limite: int = 20,
    pagina: int = 1,
):
    return art.listar(nome, civilizacao, periodo, local, limite, pagina)


@app.get("/artefatos/{id_}")
def obter_artefato(id_: int):
    return art.obter(id_)


@app.patch("/artefatos/{id_}")
def atualizar_artefato(id_: int, corpo: dict[str, Any] = Body(...)):
    return art.atualizar(id_, **_so(corpo, CAMPOS_ARTEFATO))


@app.delete("/artefatos/{id_}", status_code=204)
def remover_artefato(id_: int):
    art.remover(id_)


# ---------- exposições ----------
@app.post("/exposicoes", status_code=201)
def criar_exposicao(corpo: dict[str, Any] = Body(...)):
    return exp.criar(**_so(corpo, CAMPOS_EXPOSICAO))


@app.get("/exposicoes")
def listar_exposicoes(
    nome: str | None = None, em: str | None = None, limite: int = 20, pagina: int = 1
):
    return exp.listar(nome, em, limite, pagina)


@app.get("/exposicoes/{id_}")
def obter_exposicao(id_: int):
    return exp.obter(id_)


@app.patch("/exposicoes/{id_}")
def atualizar_exposicao(id_: int, corpo: dict[str, Any] = Body(...)):
    return exp.atualizar(id_, **_so(corpo, CAMPOS_EXPOSICAO))


@app.delete("/exposicoes/{id_}", status_code=204)
def remover_exposicao(id_: int):
    exp.remover(id_)


@app.post("/exposicoes/{id_}/artefatos", status_code=201)
def adicionar_artefatos(id_: int, corpo: dict[str, Any] = Body(...)):
    return exp.adicionar_artefatos(id_, corpo.get("artefatos"))


# ---------- relatórios ----------
@app.get("/relatorios/artefatos")
def rel_artefatos(ano: int | None = None):
    return rel.artefatos(ano)


@app.get("/relatorios/civilizacoes")
def rel_civilizacoes(nome: str | None = None):
    return rel.civilizacoes(nome)


@app.get("/relatorios/categorias")
def rel_categorias(minimo: int = Query(0, alias="min")):
    return rel.categorias(minimo)


@app.get("/relatorios/exposicoes")
def rel_exposicoes(em: str | None = None):
    return rel.exposicoes(em)


@app.get("/relatorios/exposicoes-pequenas")
def rel_exposicoes_pequenas(max_artefatos: int = 2):
    return rel.exposicoes_pequenas(max_artefatos)


@app.get("/relatorios/ranking-civilizacoes")
def rel_ranking(minimo: int = Query(0, alias="min")):
    return rel.ranking_civilizacoes(minimo)
