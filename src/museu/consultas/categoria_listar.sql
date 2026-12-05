SELECT id_categoria, nome FROM categoria
WHERE (%(nome)s::text IS NULL OR nome ILIKE %(nome)s)
ORDER BY nome
LIMIT %(limite)s OFFSET %(offset)s;