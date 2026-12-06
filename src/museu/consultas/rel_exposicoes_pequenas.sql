-- LEFT JOIN mantém as exposições sem artefatos. O filtro sobre
-- a contagem fica no HAVING, que roda depois do GROUP BY. No WHERE não
-- funcionaria, porque o WHERE é aplicado antes do agrupamento.
SELECT e.id_exposicao, e.nome, COUNT(ea.id_artefato) AS total_artefatos
FROM exposicao e
LEFT JOIN exposicao_artefato ea ON ea.id_exposicao = e.id_exposicao
GROUP BY e.id_exposicao, e.nome
HAVING COUNT(ea.id_artefato) <= %(max)s
ORDER BY total_artefatos, e.nome;