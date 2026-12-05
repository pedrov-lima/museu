UPDATE categoria SET nome = COALESCE(%(nome)s, nome)
WHERE id_categoria = %(id)s
RETURNING id_categoria, nome;