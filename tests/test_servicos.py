import psycopg
import pytest

from museu import db
from museu.erros import Conflito, DadosInvalidos, NaoEncontrado, traduzir
from museu.servicos import artefato as art
from museu.servicos import categoria as cat
from museu.servicos import exposicao as exp
from museu.servicos import relatorio as rel

CAMPOS = {
    "id_local": 1,
    "id_periodo": 6,
    "id_civilizacao": 1,
    "data_aquisicao": "2024-05-01",
}


def vinculos(consultar, id_exposicao):
    linhas = consultar(
        "SELECT id_artefato FROM exposicao_artefato WHERE id_exposicao = %(e)s",
        {"e": id_exposicao},
    )
    return {r["id_artefato"] for r in linhas}


# ---------- CRUD: categoria ----------
def test_categoria_crud():
    nova = cat.criar("Vidro")
    id_ = nova["id_categoria"]
    assert cat.obter(id_)["nome"] == "Vidro"
    assert [c["nome"] for c in cat.listar(nome="vidr")] == ["Vidro"]
    assert len(cat.listar(limite=3)) == 3
    assert cat.atualizar(id_, "Vidro antigo")["nome"] == "Vidro antigo"
    cat.remover(id_)
    with pytest.raises(NaoEncontrado):
        cat.obter(id_)


def test_categoria_erros():
    with pytest.raises(Conflito, match="Já existe uma categoria"):
        cat.criar("Cerâmica")
    with pytest.raises(DadosInvalidos, match="obrigatório"):
        cat.criar("  ")
    with pytest.raises(Conflito, match="associada a artefatos"):
        cat.remover(1)
    with pytest.raises(NaoEncontrado):
        cat.remover(999)
    with pytest.raises(DadosInvalidos):
        cat.atualizar(1)  # nenhum campo informado


# ---------- CRUD: artefato ----------
def test_artefato_crud():
    id_ = art.criar(nome="Teste", **CAMPOS)["id_artefato"]
    assert art.obter(id_)["nome"] == "Teste"
    atualizado = art.atualizar(id_, descricao="Nova")
    assert atualizado["descricao"] == "Nova"
    assert atualizado["nome"] == "Teste"  # só o campo informado muda
    art.remover(id_)
    with pytest.raises(NaoEncontrado):
        art.obter(id_)


def test_artefato_listar_filtros_e_paginacao():
    assert len(art.listar(limite=100)) == 22
    assert len(art.listar(limite=5, pagina=2)) == 5
    assert {a["civilizacao"] for a in art.listar(civilizacao=1)} == {"Egípcia"}


def test_artefato_erros(consultar):
    with pytest.raises(Conflito, match="local de origem"):
        art.criar(nome="X", **{**CAMPOS, "id_local": 99})
    with pytest.raises(DadosInvalidos):
        art.criar(nome="X", **{**CAMPOS, "data_aquisicao": "31/12/2024"})
    with pytest.raises(Conflito, match="em exposições"):
        art.remover(1)
    # rollback: as categorias do artefato 1 continuam gravadas
    n = consultar("SELECT count(*) AS n FROM artefato_categoria WHERE id_artefato = 1")
    assert n[0]["n"] == 2
    with pytest.raises(NaoEncontrado):
        art.remover(999)


# ---------- CRUD: exposição ----------
def test_exposicao_crud():
    nova = exp.criar(nome="Teste", data_inicio="2027-01-01", data_fim="2027-02-01")
    id_ = nova["id_exposicao"]
    assert exp.obter(id_)["nome"] == "Teste"
    assert exp.atualizar(id_, nome="Teste 2")["nome"] == "Teste 2"
    exp.remover(id_)
    with pytest.raises(NaoEncontrado):
        exp.obter(id_)


def test_exposicao_erros_e_remocao(consultar):
    with pytest.raises(Conflito, match="Já existe uma exposição"):
        exp.criar(
            nome="Tesouros do Nilo", data_inicio="2023-03-01", data_fim="2023-08-31"
        )
    with pytest.raises(DadosInvalidos, match="início"):  # validação (Pydantic)
        exp.criar(nome="Y", data_inicio="2027-03-01", data_fim="2027-02-01")
    with pytest.raises(DadosInvalidos, match="início"):  # CHECK do banco traduzido
        exp.atualizar(1, data_fim="2020-01-01")
    assert len(exp.listar(em="2026-07-01")) == 2
    exp.remover(1)  # remove também os vínculos, na mesma transação
    n = consultar("SELECT count(*) AS n FROM exposicao_artefato WHERE id_exposicao = 1")
    assert n[0]["n"] == 0
    with pytest.raises(NaoEncontrado):
        exp.remover(1)


# ---------- operação transacional ----------
def test_adicionar_artefatos_sucesso(consultar):
    r = exp.adicionar_artefatos(8, [21, 13, 13])
    assert r["artefatos_adicionados"] == [13, 21]
    assert vinculos(consultar, 8) == {10, 20, 13, 21}


def test_adicionar_artefatos_falha_nao_grava_nada(consultar):
    antes = vinculos(consultar, 8)
    with pytest.raises(Conflito, match="período sobreposto"):
        exp.adicionar_artefatos(8, [21, 13, 2])  # o 2 já está na exposição 7
    assert vinculos(consultar, 8) == antes  # 21 e 13 também não ficaram


def test_adicionar_artefatos_erros():
    with pytest.raises(Conflito, match="já está nessa exposição"):
        exp.adicionar_artefatos(8, [10])
    with pytest.raises(NaoEncontrado, match="999"):
        exp.adicionar_artefatos(8, [999])
    with pytest.raises(NaoEncontrado):
        exp.adicionar_artefatos(99, [1])
    with pytest.raises(DadosInvalidos):
        exp.adicionar_artefatos(8, [])


# ---------- tradução de erros do banco ----------
def test_traduzir_check_violation():
    with (
        pytest.raises(psycopg.errors.CheckViolation) as exc,
        db.pool().connection() as conn,
    ):
        conn.execute(
            "INSERT INTO exposicao (nome, data_inicio, data_fim) "
            "VALUES ('X', '2027-02-01', '2027-01-01')"
        )
    erro = traduzir(exc.value)
    assert isinstance(erro, DadosInvalidos)
    assert "início" in str(erro)


# ---------- relatórios ----------
def test_relatorio_exposicoes_pequenas():  # LEFT JOIN + GROUP BY + HAVING
    linhas = rel.exposicoes_pequenas(0)
    assert [r["id_exposicao"] for r in linhas] == [10]
    assert linhas[0]["total_artefatos"] == 0


def test_relatorio_ranking_e_validacao():
    assert [r["nome"] for r in rel.ranking_civilizacoes(3)] == [
        "Egípcia",
        "Grega",
        "Romana",
    ]
    with pytest.raises(DadosInvalidos):
        rel.ranking_civilizacoes(-1)


def test_relatorio_visao():
    assert len(rel.exposicoes()) == 10
