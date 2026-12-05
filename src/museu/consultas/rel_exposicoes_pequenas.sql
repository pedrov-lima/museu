SELECT e.id_exposicao, e.nome, COUNT(ea.id_artefato) AS total_artefatos
FROM exposicao e
LEFT JOIN exposicao_artefato ea ON ea.id_exposicao = e.id_exposicao
GROUP BY e.id_exposicao, e.nome
HAVING COUNT(ea.id_artefato) <= %(max)s
ORDER BY total_artefatos, e.nome;