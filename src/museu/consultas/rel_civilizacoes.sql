SELECT nome_civilizacao, periodo_historico, artefatos
FROM vw_detalhes_civilizacao
WHERE %(nome)s::text IS NULL OR nome_civilizacao ILIKE %(nome)s
ORDER BY nome_civilizacao, periodo_historico;