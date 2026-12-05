SELECT c.id_civilizacao, c.nome, COUNT(a.id_artefato) AS total_artefatos
FROM civilizacao c
LEFT JOIN artefato a ON a.id_civilizacao = c.id_civilizacao
GROUP BY c.id_civilizacao, c.nome
HAVING COUNT(a.id_artefato) >= %(min)s
ORDER BY total_artefatos DESC, c.nome;