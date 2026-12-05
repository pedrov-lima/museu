UPDATE exposicao SET
    nome        = COALESCE(%(nome)s, nome),
    data_inicio = COALESCE(%(data_inicio)s, data_inicio),
    data_fim    = COALESCE(%(data_fim)s, data_fim)
WHERE id_exposicao = %(id)s
RETURNING id_exposicao, nome, data_inicio, data_fim;