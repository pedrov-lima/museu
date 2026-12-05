SELECT id_exposicao, nome, data_inicio, data_fim
FROM exposicao WHERE id_exposicao = %(id)s FOR UPDATE;