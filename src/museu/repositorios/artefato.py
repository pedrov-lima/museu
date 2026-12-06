from ..consultas import sql_de


def inserir(conn, dados):
    return conn.execute(sql_de("artefato_inserir"), dados).fetchone()


def obter(conn, id_):
    return conn.execute(sql_de("artefato_obter"), {"id": id_}).fetchone()


def listar(conn, filtros):
    return conn.execute(sql_de("artefato_listar"), filtros).fetchall()


def atualizar(conn, id_, dados):
    return conn.execute(sql_de("artefato_atualizar"), {**dados, "id": id_}).fetchone()


def remover_categorias(conn, id_):
    conn.execute(sql_de("artefato_remover_categorias"), {"id": id_})


def remover(conn, id_):
    return conn.execute(sql_de("artefato_remover"), {"id": id_}).rowcount
