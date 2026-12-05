SELECT a.id_artefato, a.nome AS artefato, e.id_exposicao, e.nome AS exposicao
FROM exposicao_artefato ea
JOIN exposicao e ON e.id_exposicao = ea.id_exposicao
JOIN artefato a ON a.id_artefato = ea.id_artefato
WHERE ea.id_artefato = ANY(%(ids)s)
  AND e.id_exposicao <> %(exposicao)s
  AND e.data_inicio <= %(fim)s
  AND e.data_fim >= %(inicio)s
ORDER BY a.id_artefato, e.data_inicio;