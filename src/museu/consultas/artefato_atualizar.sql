-- COALESCE mantém o valor atual quando o parâmetro é nulo, então só os
-- campos informados são alterados.
UPDATE artefato SET
    id_local       = COALESCE(%(id_local)s, id_local),
    id_periodo     = COALESCE(%(id_periodo)s, id_periodo),
    id_civilizacao = COALESCE(%(id_civilizacao)s, id_civilizacao),
    nome           = COALESCE(%(nome)s, nome),
    descricao      = COALESCE(%(descricao)s, descricao),
    data_aquisicao = COALESCE(%(data_aquisicao)s, data_aquisicao)
WHERE id_artefato = %(id)s
RETURNING id_artefato, id_local, id_periodo, id_civilizacao, nome, descricao, data_aquisicao;