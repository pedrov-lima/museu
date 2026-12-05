SELECT id_exposicao, nome, data_inicio, data_fim
FROM exposicao
WHERE (%(nome)s::text IS NULL OR nome ILIKE %(nome)s)
  AND (%(em)s::date IS NULL OR %(em)s::date BETWEEN data_inicio AND data_fim)
ORDER BY data_inicio, id_exposicao
LIMIT %(limite)s OFFSET %(offset)s;