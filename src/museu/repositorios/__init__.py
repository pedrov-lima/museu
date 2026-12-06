"""Camada de repositórios.

Só executa SQL (lido de consultas/) e devolve as linhas como dicionários.
Não abre nem fecha transação: recebe a conexão do serviço. Isso permite que
vários repositórios participem da mesma transação.
"""
