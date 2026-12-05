CREATE OR REPLACE VIEW vw_detalhes_artefato AS 
    SELECT
        a.nome AS nome_artefato,
        EXTRACT(YEAR FROM a.data_aquisicao) AS ano_aquisicao,
        COALESCE(STRING_AGG(DISTINCT c.nome, ', ' ORDER BY c.nome), 'Sem categoria') AS categorias
    FROM artefato a
    LEFT JOIN artefato_categoria ac
        ON ac.id_artefato = a.id_artefato
    LEFT JOIN categoria c
        ON ac.id_categoria = c.id_categoria
    GROUP BY
        a.nome,
        EXTRACT(YEAR FROM a.data_aquisicao)
    ORDER BY
        ano_aquisicao ASC,
        a.nome ASC;



CREATE OR REPLACE VIEW vw_detalhes_civilizacao AS 
    SELECT
        COALESCE(civ.nome, 'Sem civilização') AS nome_civilizacao,
        COALESCE(ph.nome, 'Sem período') AS periodo_historico,
        STRING_AGG(DISTINCT a.nome, ' - ' ORDER BY a.nome) AS artefatos
    FROM artefato a
    LEFT JOIN civilizacao civ
        ON a.id_civilizacao = civ.id_civilizacao
    LEFT JOIN periodo_historico ph
        ON a.id_periodo = ph.id_periodo
    GROUP BY
        civ.id_civilizacao,
        civ.nome,
        ph.id_periodo,
        ph.nome
    ORDER BY
        nome_civilizacao ASC,
        periodo_historico ASC;


CREATE OR REPLACE VIEW vw_detalhes_categorias AS 
    SELECT
        c.nome AS nome_categoria,
        COUNT(DISTINCT a.id_artefato) AS qtd_artefatos,
        COALESCE(STRING_AGG(DISTINCT civ.nome, ', ' ORDER BY civ.nome), 'Não informada') AS civilizacoes,
        COALESCE(STRING_AGG(DISTINCT lo.pais, ', ' ORDER BY lo.pais), 'Não informado') AS paises
    FROM categoria c
    LEFT JOIN artefato_categoria ac
        ON ac.id_categoria = c.id_categoria
    LEFT JOIN artefato a
        ON ac.id_artefato = a.id_artefato
    LEFT JOIN civilizacao civ 
        ON civ.id_civilizacao = a.id_civilizacao
    LEFT JOIN local_de_origem lo
        ON lo.id_local = a.id_local
    GROUP BY
        c.id_categoria,
        c.nome
    ORDER BY
        c.nome ASC;



CREATE OR REPLACE VIEW vw_detalhes_exposicao AS 
    SELECT
        exp.nome AS nome_exposicao,
        exp.data_inicio AS data_inicio,
        exp.data_fim AS data_fim,
        COUNT(DISTINCT a.id_artefato) AS qtd_artefatos,
        COALESCE(STRING_AGG(DISTINCT c.nome, ', ' ORDER BY c.nome), 'sem categoria') AS categorias
    FROM exposicao exp
    LEFT JOIN exposicao_artefato ea
        ON ea.id_exposicao = exp.id_exposicao
    LEFT JOIN artefato a
        ON ea.id_artefato = a.id_artefato
    LEFT JOIN artefato_categoria ac
        ON ac.id_artefato = a.id_artefato
    LEFT JOIN categoria c
        ON ac.id_categoria = c.id_categoria
    GROUP BY
        exp.id_exposicao,
        exp.nome,
        exp.data_inicio,
        exp.data_fim
    ORDER BY
        exp.data_inicio ASC;