import psycopg


class ErroDominio(Exception):
    codigo_saida = 1


class EsquemaJaExiste(ErroDominio):
    pass


class DadosInvalidos(ErroDominio):
    def __init__(self, mensagens):
        self.mensagens = list(mensagens)
        super().__init__("; ".join(self.mensagens))


class NaoEncontrado(ErroDominio):
    pass


class Conflito(ErroDominio):
    pass


MENSAGENS = {
    "uq_categoria_nome": "Já existe uma categoria com esse nome.",
    "fk_artefato_categoria_categoria": (
        "A categoria está associada a artefatos e não pode ser removida."
    ),
    "fk_artefato_local": "O local de origem informado não existe.",
    "fk_artefato_periodo": "O período histórico informado não existe.",
    "fk_artefato_civilizacao": "A civilização informada não existe.",
    "fk_exposicao_artefato_artefato": (
        "O artefato está em exposições e não pode ser removido."
    ),
    "uq_exposicao_nome_inicio": "Já existe uma exposição com esse nome e data de início.",
    "ck_exposicao_datas": "A data de início não pode ser posterior à data de término.",
    "pk_exposicao_artefato": "Um dos artefatos já está nessa exposição.",
}


def traduzir(e: psycopg.errors.IntegrityError) -> ErroDominio:
    """Converte uma violação de restrição em erro do domínio.

        O PostgreSQL informa o NOME da restrição violada (e.diag.constraint_name).
        Por isso as restrições do esquema têm nomes fixos (uq_, fk_, ck_, pk_):
        cada nome mapeia para uma mensagem em português em MENSAGENS.
        CHECK vira DadosInvalidos (422 na API); unicidade e chave estrangeira
        viram Conflito (409).
        """    
        msg = MENSAGENS.get(
        e.diag.constraint_name, "A operação viola uma restrição do banco de dados."
    )
    if isinstance(e, psycopg.errors.CheckViolation):
        return DadosInvalidos([msg])
    return Conflito(msg)