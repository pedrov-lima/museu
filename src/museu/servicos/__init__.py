"""Camada de serviços.

É aqui que a transação é aberta: cada função usa
`with db.pool().connection()`, que faz commit ao terminar e rollback se
ocorrer qualquer exceção. Assim, uma operação de negócio que altera várias
linhas (como adicionar_artefatos) é "tudo ou nada". Os serviços também
validam a entrada (dto.py) e traduzem violações de restrição (erros.traduzir).
"""
