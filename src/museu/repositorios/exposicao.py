from ..consultas import sql_de


def inserir(conn, dados):
    return conn.execute(sql_de("exposicao_inserir"), dados).fetchone()


def obter(conn, id_):
    return conn.execute(sql_de("exposicao_obter"), {"id": id_}).fetchone()


def listar(conn, filtros):
    return conn.execute(sql_de("exposicao_listar"), filtros).fetchall()


def atualizar(conn, id_, dados):
    return conn.execute(sql_de("exposicao_atualizar"), {**dados, "id": id_}).fetchone()


def remover_artefatos(conn, id_):
    conn.execute(sql_de("exposicao_remover_artefatos"), {"id": id_})


def remover(conn, id_):
    return conn.execute(sql_de("exposicao_remover"), {"id": id_}).rowcount


def bloquear(conn, id_):
    return conn.execute(sql_de("exposicao_bloquear"), {"id": id_}).fetchone()


def bloquear_artefatos(conn, ids):
    return conn.execute(sql_de("artefato_bloquear"), {"ids": ids}).fetchall()


def conflitos(conn, exposicao):
    return conn.execute(sql_de("exposicao_conflitos"), exposicao).fetchall()


def vincular(conn, id_exposicao, ids):
    conn.execute(sql_de("exposicao_vincular"), {"exposicao": id_exposicao, "ids": ids})
