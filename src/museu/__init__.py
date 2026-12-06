"""Aplicação do museu: Python + PostgreSQL, sem ORM.

Organização em camadas. Cada camada só chama a de baixo:

    cli.py, api.py   apresentação: lê argumentos ou requisições, chama os
                     serviços e formata a saída. Não contém SQL.
    servicos/        regras de negócio. Abrem a transação e traduzem os
                     erros do banco em erros do domínio.
    repositorios/    executam o SQL e devolvem linhas. Não abrem transação.
    consultas/       os arquivos .sql usados pelos repositórios.
    sql/             esquema (DDL), visões e dados de exemplo.

Transversais: config.py (variáveis PG* do .env), db.py (pool de conexões),
dto.py (validação com Pydantic), erros.py (erros do domínio e tradução das
restrições do banco) e banco.py (criação e povoamento do banco).
"""
