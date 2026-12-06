from ..consultas import sql_de


def executar(conn, nome, params=None):
    return conn.execute(sql_de(nome), params or {}).fetchall()
