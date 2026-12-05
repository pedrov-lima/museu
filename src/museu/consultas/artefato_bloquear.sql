SELECT id_artefato FROM artefato
WHERE id_artefato = ANY(%(ids)s)
ORDER BY id_artefato FOR UPDATE;