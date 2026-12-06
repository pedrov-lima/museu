import sys

from fastapi.testclient import TestClient

from museu import cli
from museu.api import app

client = TestClient(app)


def test_api_categorias():
    r = client.post("/categorias", json={"nome": "Vidro"})
    assert r.status_code == 201
    id_ = r.json()["id_categoria"]
    assert client.post("/categorias", json={"nome": "Vidro"}).status_code == 409
    assert client.post("/categorias", json={"nome": " "}).status_code == 422
    assert client.get("/categorias/999").status_code == 404
    assert client.delete(f"/categorias/{id_}").status_code == 204


def test_api_operacao_transacional_e_relatorio():
    r = client.post("/exposicoes/8/artefatos", json={"artefatos": [21, 13, 2]})
    assert r.status_code == 409
    assert "período sobreposto" in r.json()["erros"][0]
    r = client.get("/relatorios/exposicoes-pequenas", params={"max_artefatos": 0})
    assert [x["id_exposicao"] for x in r.json()] == [10]


def executar_cli(monkeypatch, *args):
    monkeypatch.setattr(sys, "argv", ["museu", *args])
    try:
        cli.main()
    except SystemExit as e:
        return e.code
    return 0


def test_cli_codigos_de_saida(monkeypatch, capsys):
    assert executar_cli(monkeypatch, "categoria", "listar", "--limite", "2") == 0
    assert executar_cli(monkeypatch, "categoria", "criar", "--nome", "Cerâmica") == 1
    assert "Já existe uma categoria" in capsys.readouterr().err
    assert executar_cli(monkeypatch, "categoria", "obter", "abc") == 2
