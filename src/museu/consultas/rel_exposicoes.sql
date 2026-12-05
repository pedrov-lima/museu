SELECT nome_exposicao, data_inicio, data_fim, qtd_artefatos, categorias
FROM vw_detalhes_exposicao
WHERE %(em)s::date IS NULL OR %(em)s::date BETWEEN data_inicio AND data_fim
ORDER BY data_inicio, nome_exposicao;