# Museu

Aplicação Python integrada ao PostgreSQL para o domínio de museu (TP3), seguindo a arquitetura de referência da disciplina com SQL explícito via **Psycopg 3**, transações controladas pela camada de serviço, validação de entrada com **Pydantic** e duas interfaces sobre o mesmo núcleo: **linha de comando (`argparse`)** e **web (`FastAPI`)**.

O mesmo código funciona com banco local, na nuvem ou no Docker: a aplicação lê as variáveis `PG*` e `POOL_MAX` do `.env` (sem sobrescrever variáveis já definidas no ambiente), sem uso de ORM.

## Pré-requisitos

- **`uv`**: gerencia o ambiente virtual, dependências e a versão do Python (`>=3.12`, conforme `.python-version` e `pyproject.toml`).
- **Servidor PostgreSQL 14+**: local, na nuvem ou via Docker / Docker Compose (`postgres:16` no `compose.yaml`).

## Instalação
````bash
- git clone https://github.com/pedrov-lima/museu.git   # clona o repositório do projeto
- cd museu              # entra na pasta do projeto
- uv sync --locked      # cria o ambiente virtual e instala as dependências exatas do uv.lock
- cp .env.example .env  # cria o arquivo .env local a partir do modelo

````
Edite o `.env` com os dados do seu servidor e troque a senha. O arquivo `.env` está no `.gitignore` e não deve ser versionado; o `.env.example` serve como modelo.

## Onde fica o banco

A aplicação usa o servidor indicado pelas variáveis do `.env` (`PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD`, `PGSSLMODE`, `POOL_MAX`), então o código é o mesmo em qualquer modo:

| Modo | Banco | Aplicação | Como subir o banco |
| :--- | :--- | :--- | :--- |
| **Local** | PostgreSQL na máquina | `uv run` | Já está no ar |
| **Nuvem** | PostgreSQL gerenciado | `uv run` | Já está no ar (use `PGSSLMODE=require` se necessário) |
| **Docker (só banco)** | Contêiner `db` | `uv run` | `docker compose up -d db` |
| **Docker (completo)** | Contêiner `db` | Contêiner `app` | `docker compose up -d` |

## Criação do esquema e povoamento

Com o servidor no ar, crie o esquema e, se quiser, carregue os dados iniciais:

```bash
- uv run museu banco criar    # cria o banco (se não existir) e aplica o esquema SQL
- uv run museu banco povoar   # carrega os dados iniciais no banco
```

Cada comando roda numa única transação: ou tudo é aplicado, ou nada muda. O `banco criar` só cria o banco se ele não existir, fora da transação (pois `CREATE DATABASE` não pode rodar dentro de uma), e aplica os scripts SQL em `src/museu/sql/`. Opções disponíveis:

```bash
- museu banco criar --recriar # recria as estruturas no banco.
- museu banco povoar --limpar # limpa os dados antes de carregar os dados iniciais.
```

Antes de criar o esquema, a CLI e a API indicam que o banco/esquema não está disponível (na API, com status `503`). As consultas ficam em `src/museu/consultas/`.

## Tudo no Docker

O `compose.yaml` compõe dois serviços:

- **`db`**: PostgreSQL (`postgres:16`) com volume `pgdata`, verificação de saúde (`healthcheck` com `pg_isready`) e porta `5433:5432` publicada na máquina para evitar conflito com PostgreSQL local.
- **`app`**: aplicação construída pelo `Dockerfile` com `uv sync --locked`, sobe a API na porta `8000` (`8000:8000`), aguarda o `db` ficar saudável (`depends_on` com `condition: service_healthy`) e sobrescreve `PGHOST: db` dentro da rede do Compose.

```bash
docker compose up -d                       # sobe os serviços db e app em segundo plano
docker compose exec app museu banco criar  # cria o esquema dentro do contêiner app
docker compose exec app museu banco povoar # popula os dados iniciais dentro do contêiner app
```

A documentação interativa da API fica em `http://localhost:8000/docs`. Após alterar o código, reconstrua com `docker compose up -d --build`. Para remover contêineres e o volume de dados, use `docker compose down -v`.

## Execução pela linha de comando

A aplicação carrega o `.env` da pasta atual (`load_dotenv(override=False)`, variáveis do ambiente têm prioridade).

```bash
- uv run museu --help  # exibe a ajuda e os comandos disponíveis na CLI
```

### Categorias, artefatos e exposições (CRUD, filtros e paginação)

```bash
uv run museu categoria listar --nome ceramica --limite 20 --pagina 1  # lista categorias filtrando por nome com paginação
uv run museu categoria criar --nome Escultura                              # cria uma nova categoria
uv run museu categoria obter 1                                          # busca os dados da categoria de ID 1
uv run museu categoria atualizar 1 --nome "Cerâmica Antiga"             # atualiza o nome da categoria de ID 1
uv run museu categoria remover 1                                        # remove a categoria de ID 1

uv run museu artefato listar --limite 20 --pagina 1                                                          # lista artefatos com paginação
uv run museu artefato criar --nome "Vaso" --local 1 --periodo 1 --civilizacao 1 --data-aquisicao 2024-05-10  # cadastra um novo artefato
uv run museu artefato obter 1                                                                                # busca os dados do artefato de ID 1
uv run museu artefato atualizar 1 --descricao "Peça restaurada"                                              # atualiza campos do artefato de ID 1
uv run museu artefato remover 1                                                                              # remove o artefato e seus vínculos de categoria em transação

uv run museu exposicao listar --em 2026-06-01 --limite 20 --pagina 1                        # lista exposições ativas na data informada com paginação
uv run museu exposicao criar --nome "Origens" --inicio 2026-05-01 --fim 2026-08-31         # cria uma nova exposição com período de datas
uv run museu exposicao obter 1                                                              # busca os dados da exposição de ID 1
uv run museu exposicao atualizar 1 --fim 2026-09-15                                         # atualiza dados da exposição de ID 1
uv run museu exposicao remover 1                                                            # remove a exposição e seus vínculos em transação
```

### Operação transacional

```bash
uv run museu exposicao adicionar-artefatos 1 --artefatos 2 3 4  # vincula os artefatos 2, 3 e 4 à exposição 1 em transação única
```

Na vinculação de artefatos a uma exposição (`exposicao.adicionar_artefatos`), tudo ocorre em uma única transação: a exposição e os artefatos são bloqueados (`FOR UPDATE`), verifica-se a existência dos artefatos, checa-se conflito de sobreposição de datas com outras exposições e só então os vínculos são criados. Se houver qualquer falha ou conflito, ocorre `rollback` e nada fica gravado. A remoção de artefato e de exposição também ocorre em transação única.

### Relatórios

```bash
uv run museu relatorio artefatos --ano 2024               # consulta relatório de artefatos filtrando por ano
uv run museu relatorio civilizacoes --nome egipcia        # consulta relatório de civilizações filtrando por nome
uv run museu relatorio categorias --min 1                 # lista categorias com ao menos o mínimo de artefatos
uv run museu relatorio exposicoes --em 2026-06-01         # consulta exposições ativas na data informada
uv run museu relatorio exposicoes-pequenas --max-artefatos 2 # lista exposições até o limite máximo de artefatos
uv run museu relatorio ranking-civilizacoes --min 0       # exibe o ranking de civilizações com filtro mínimo
```


A opção global `--json` troca a saída tabular por JSON (ex.: `museu --json categoria listar`).

Códigos de saída da CLI: `0` sucesso, `1` erro de domínio/validação, `2` uso incorreto de argumentos, `3` banco de dados indisponível.

## Execução pela web

```bash
uv run fastapi dev src/museu/api.py  # inicia o servidor de desenvolvimento da API FastAPI
```


No Docker, a API já sobe com o serviço `app`. A documentação interativa fica em `http://127.0.0.1:8000/docs`.

Principais rotas:

| Método e rota | Operação |
| :--- | :--- |
| `POST /categorias`, `GET /categorias` | criar, listar com filtro e paginação |
| `GET, PATCH, DELETE /categorias/{id_}` | obter, atualizar parcialmente, remover |
| `POST /artefatos`, `GET /artefatos` | criar, listar com filtros e paginação |
| `GET, PATCH, DELETE /artefatos/{id_}` | obter, atualizar parcialmente, remover |
| `POST /exposicoes`, `GET /exposicoes` | criar, listar com filtros e paginação |
| `GET, PATCH, DELETE /exposicoes/{id_}` | obter, atualizar parcialmente, remover |
| `POST /exposicoes/{id_}/artefatos` | vincular artefatos à exposição (transação) |
| `GET /relatorios/artefatos`, `/civilizacoes`, `/categorias` | relatórios de artefatos, civilizações e categorias |
| `GET /relatorios/exposicoes`, `/exposicoes-pequenas`, `/ranking-civilizacoes` | relatórios de exposições e ranking |

Erros de domínio e de banco são traduzidos para status HTTP adequados (`404` não encontrado, `409` conflito ou esquema já existente, `422` dados/requisição inválidos, `503` banco indisponível ou esquema inexistente), sempre no formato `{"erros": [...]}` em português.

## Testes

```bash
uv run pytest     # executa a suíte de testes automatizados contra o PostgreSQL
uv run ruff check . # verifica problemas de estilo e lint no código Python
```


Os testes rodam contra um PostgreSQL real usando as variáveis do ambiente/`.env`, cobrindo validações, repositórios, serviços (incluindo transações e `rollback`), banco, API e CLI.

## Estrutura

```
museu/
├── pyproject.toml           # dependências, metadados e comando museu
├── uv.lock                  # versões exatas, versionado
├── .python-version          # versão do Python usada pelo uv
├── compose.yaml             # serviços db e app (Docker)
├── Dockerfile               # imagem da aplicação com uv
├── .dockerignore
├── .env.example             # modelo de variáveis de ambiente
├── .gitignore
├── README.md
├── src/museu/
│   ├── cli.py               # interface de linha de comando (argparse)
│   ├── api.py               # interface web (FastAPI)
│   ├── config.py            # leitura do .env e montagem da conninfo
│   ├── db.py                # pool de conexões Psycopg 3 e encerramento
│   ├── dto.py               # validação de entradas com Pydantic
│   ├── erros.py             # exceções de domínio e tradução de erros do banco
│   ├── banco.py             # criação do banco/esquema e carga de dados
│   ├── sql/                 # scripts SQL de criação e carga
│   ├── consultas/           # consultas .sql e carregador sql_de()
│   ├── repositorios/        # acesso a dados e execução de consultas SQL
│   └── servicos/            # regras de negócio e controle de transações
└── tests/
```

## Decisões de projeto

- **SQL explícito, sem ORM:** consultas em arquivos `.sql` sob `src/museu/consultas/` executadas via Psycopg 3 com parâmetros nomeados.
- **Três camadas:** apresentação (`cli.py` e `api.py`) chama `servicos/`, que controlam conexões/transações e regras de domínio; `repositorios/` executam SQL.
- **Validação na entrada e tradução de erros:** Pydantic valida dados antes do banco, e violações de restrições do PostgreSQL são traduzidas em exceções de domínio em `erros.py`.
- **Relatórios e junções:** consultas analíticas combinam filtros, agregações e junções (`LEFT JOIN`, `GROUP BY`, `HAVING`) conforme a necessidade de cada relatório.

## Limitações conhecidas

- **Sem autenticação na API:** os endpoints da FastAPI não exigem login ou token de acesso.
- **Paginação por `LIMIT`/`OFFSET`:** simples para CLI e API, mas menos indicada para volumes muito grandes em relação à paginação por chave (keyset).
