INSERT INTO exposicao_artefato (id_exposicao, id_artefato)
SELECT %(exposicao)s, unnest(%(ids)s::int[]);