INSERT INTO artefato (id_local, id_periodo, id_civilizacao, nome, descricao, data_aquisicao)
VALUES (%(id_local)s, %(id_periodo)s, %(id_civilizacao)s, %(nome)s, %(descricao)s, %(data_aquisicao)s)
RETURNING id_artefato, id_local, id_periodo, id_civilizacao, nome, descricao, data_aquisicao;