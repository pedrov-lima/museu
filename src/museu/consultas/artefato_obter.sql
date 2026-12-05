SELECT id_artefato, id_local, id_periodo, id_civilizacao, nome, descricao, data_aquisicao
FROM artefato WHERE id_artefato = %(id)s;