SELECT a.id_artefato, a.nome, c.nome AS civilizacao, p.nome AS periodo,
       l.nome AS local, a.data_aquisicao
FROM artefato a
JOIN civilizacao c ON c.id_civilizacao = a.id_civilizacao
JOIN periodo_historico p ON p.id_periodo = a.id_periodo
JOIN local_de_origem l ON l.id_local = a.id_local
WHERE (%(nome)s::text IS NULL OR a.nome ILIKE %(nome)s)
  AND (%(civilizacao)s::int IS NULL OR a.id_civilizacao = %(civilizacao)s)
  AND (%(periodo)s::int IS NULL OR a.id_periodo = %(periodo)s)
  AND (%(local)s::int IS NULL OR a.id_local = %(local)s)
ORDER BY a.nome, a.id_artefato
LIMIT %(limite)s OFFSET %(offset)s;