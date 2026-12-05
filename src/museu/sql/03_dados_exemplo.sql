
SET client_encoding = 'UTF8';


INSERT INTO periodo_historico (nome, ano_inicio, ano_fim) VALUES
('Paleolítico',          -2500000, -10000),  
('Neolítico',            -10000,   -3000),   
('Idade do Bronze',      -3300,    -1200),   
('Idade do Ferro',       -1200,    -550),    
('Antiguidade Clássica', -800,      476),    
('Egito Dinástico',      -3100,    -30),     
('Idade Média',           476,      1453),   
('Pré-Colombiano',       -1500,     1532),   
('Idade Moderna',         1453,     1789),   
('Brasil Colonial',       1500,     1822),   
('Idade Contemporânea',   1789,     2026);   


INSERT INTO civilizacao (nome) VALUES
('Egípcia'),                
('Grega'),                  
('Romana'),                 
('Maia'),                   
('Inca'),                   
('Asteca'),                 
('Suméria'),                
('Fenícia'),                
('Viking'),                 
('Marajoara'),              
('Chinesa (Dinastia Han)'), 
('Bizantina'),              
('Etrusca');                


INSERT INTO local_de_origem (nome, pais) VALUES
('Vale dos Reis',  'Egito'),     
('Atenas',         'Grécia'),    
('Roma',           'Itália'),    
('Chichén Itzá',   'México'),    
('Cusco',          'Peru'),      
('Tenochtitlán',   'México'),    
('Ur',             'Iraque'),    
('Ilha de Marajó', 'Brasil'),    
('Xi''an',         'China'),     
('Istambul',       'Turquia'),   
('Tiro',           'Líbano'),    
('Birka',          'Suécia'),    
('Tarquinia',      'Itália');    


INSERT INTO categoria (nome) VALUES
('Cerâmica'),              
('Escultura'),             
('Joalheria'),             
('Armamento'),             
('Ritual e Religião'),     
('Manuscritos'),           
('Ferramentas'),           
('Numismática'),           
('Têxtil'),                
('Instrumentos Musicais'), 
('Funerário'),             
('Mosaico');               


INSERT INTO exposicao (nome, data_inicio, data_fim) VALUES
('Tesouros do Nilo',                     '2023-03-01', '2023-08-31'),  
('Grécia e Roma: Berço do Ocidente',     '2022-05-10', '2022-11-30'),  
('Civilizações das Américas',            '2024-02-01', '2024-07-31'),  
('Mesopotâmia: Onde a Escrita Nasceu',   '2021-09-01', '2022-02-28'),  
('Armas e Guerra na Antiguidade',        '2025-03-15', '2025-09-15'),  
('Ouro e Adornos através dos Tempos',    '2025-10-01', '2026-04-30'),  
('Rituais e Vida Após a Morte',          '2026-01-10', '2026-12-20'),  
('Mosaicos do Mediterrâneo',             '2026-06-01', '2027-01-31'),  
('Povos do Norte',                       '2026-09-01', '2027-03-31'),  
('Arte Indígena Brasileira',             '2027-02-01', '2027-06-30');  



INSERT INTO artefato (id_local, id_periodo, id_civilizacao, nome, descricao, data_aquisicao) VALUES
(1,  6, 1,  'Máscara funerária dourada',      'Máscara de madeira revestida em folha de ouro, usada em sepultamento de nobre.', '2005-03-14'),  
(1,  6, 1,  'Sarcófago de cedro pintado',     'Sarcófago antropomorfo com inscrições em hieróglifos.',                          '2005-03-14'),  
(1,  6, 1,  'Estátua de Anúbis',              'Estátua em basalto do deus com cabeça de chacal.',                               '2009-07-22'),  
(1,  6, 1,  'Papiro do Livro dos Mortos',     'Rolo de papiro com feitiços para a travessia ao além.',                          '2012-11-05'),  
(2,  5, 2,  'Ânfora de figuras negras',       'Ânfora de cerâmica com cenas mitológicas.',                                      '1998-09-10'),  
(2,  5, 2,  'Busto de mármore de filósofo',   'Busto em mármore de um pensador grego.',                                         '2001-04-18'),  
(2,  5, 2,  'Capacete de bronze coríntio',    'Capacete de hoplita que cobria quase todo o rosto.',                             '2003-06-30'),  
(2,  5, 2,  'Tetradracma de prata',           'Moeda de prata ateniense com a coruja de Atena.',                                '2015-02-12'),  
(3,  5, 3,  'Gládio romano',                  'Espada curta de ferro usada por legionários.',                                   '2008-10-01'),  
(3,  5, 3,  'Mosaico de piso romano',         'Painel de mosaico com motivos geométricos e marinhos.',                          '2010-05-17'),  
(3,  5, 3,  'Áureo romano',                   'Moeda de ouro cunhada no período imperial.',                                     '2018-08-09'),  
(4,  8, 4,  'Calendário maia em pedra',       'Disco de pedra com glifos do calendário ritual.',                                '2014-03-03'),  
(4,  8, 4,  'Vaso cerimonial maia',           'Vaso policromado usado em oferendas.',                                           '2014-03-03'),  
(5,  8, 5,  'Quipu inca',                     'Conjunto de cordas com nós usado para registrar dados numéricos.',               '2016-12-01'),  
(6,  8, 6,  'Máscara de turquesa',            'Máscara cerimonial com mosaico de turquesa.',                                    '2019-06-25'),  
(7,  3, 7,  'Tabuleta cuneiforme',            'Tabuleta de argila com registro administrativo.',                                '2011-01-20'),  
(7,  3, 7,  'Estatueta de oração',            'Estatueta votiva de calcário com as mãos postas.',                               '2011-01-20'),  
(8,  8, 10, 'Urna funerária marajoara',       'Urna de cerâmica com grafismos incisos.',                                        '2020-09-14'),  
(9,  5, 11, 'Guerreiro de terracota',         'Escultura de soldado em terracota proveniente de túmulo imperial.',              '2022-04-08'),  
(10, 7, 12, 'Mosaico bizantino',              'Painel de parede com tesselas de vidro dourado.',                                '2017-10-30'),  
(11, 4, 8,  'Anel de ouro fenício',           'Anel de ouro com selo gravado.',                                                 '2021-07-19'),  
(12, 7, 9,  'Machado de ferro viking',        'Machado de guerra de ferro com cabo restaurado.',                                '2023-11-02');  


INSERT INTO artefato_categoria (id_artefato, id_categoria) VALUES
(1, 11), (1, 3),
(2, 11),
(3, 2),  (3, 5),
(4, 6),  (4, 11),
(5, 1),
(6, 2),
(7, 4),
(8, 8),
(9, 4),
(10, 12),
(11, 8),
(12, 2), (12, 5),
(13, 1), (13, 5),
(14, 9), (14, 6),
(15, 3), (15, 5),
(16, 6),
(17, 2), (17, 5),
(18, 1), (18, 11),
(19, 2), (19, 11),
(20, 12),
(21, 3),
(22, 7), (22, 4);


INSERT INTO exposicao_artefato (id_exposicao, id_artefato) VALUES
(1, 1), (1, 2), (1, 3), (1, 4),
(2, 5), (2, 6), (2, 7), (2, 8), (2, 9), (2, 10), (2, 11),
(3, 12), (3, 14), (3, 15),
(4, 16), (4, 17),
(5, 7), (5, 9), (5, 22),
(6, 1), (6, 8), (6, 11), (6, 15),
(7, 2), (7, 4), (7, 18), (7, 19),
(8, 10), (8, 20),
(9, 22);


UPDATE exposicao
   SET data_fim = '2027-01-31'
 WHERE nome = 'Rituais e Vida Após a Morte';


UPDATE artefato
   SET descricao = descricao || ' Restaurado em 2024.'
 WHERE nome = 'Machado de ferro viking';