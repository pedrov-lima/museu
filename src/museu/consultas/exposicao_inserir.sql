INSERT INTO exposicao (nome, data_inicio, data_fim)
VALUES (%(nome)s, %(data_inicio)s, %(data_fim)s)
RETURNING id_exposicao, nome, data_inicio, data_fim;