SELECT nome_categoria, qtd_artefatos, civilizacoes, paises
FROM vw_detalhes_categorias
WHERE qtd_artefatos >= %(min)s
ORDER BY nome_categoria;