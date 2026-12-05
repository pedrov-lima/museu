SELECT nome_artefato, ano_aquisicao::int AS ano_aquisicao, categorias
FROM vw_detalhes_artefato
WHERE %(ano)s::int IS NULL OR ano_aquisicao = %(ano)s::int
ORDER BY ano_aquisicao, nome_artefato;