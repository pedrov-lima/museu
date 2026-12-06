from ..consultas import sql_de


def inserir(conn, nome):
    return conn.execute(sql_de("categoria_inserir"), {"nome": nome}).fetchone()


def obter(conn, id_):
    return conn.execute(sql_de("categoria_obter"), {"id": id_}).fetchone()


def listar(conn, nome_like, limite, offset):
    return conn.execute(
        sql_de("categoria_listar"),
        {"nome": nome_like, "limite": limite, "offset": offset},
    ).fetchall()


def atualizar(conn, id_, nome):
    return conn.execute(
        sql_de("categoria_atualizar"), {"id": id_, "nome": nome}
    ).fetchone()


def remover(conn, id_):
    return conn.execute(sql_de("categoria_remover"), {"id": id_}).rowcount
