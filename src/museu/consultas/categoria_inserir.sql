INSERT INTO categoria (nome) VALUES (%(nome)s)
RETURNING id_categoria, nome;