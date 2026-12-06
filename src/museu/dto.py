"""Validação dos dados de entrada com Pydantic.

Os dados são validados ANTES de chegar ao SQL, com mensagens em português.
É a primeira barreira; as restrições nomeadas do banco são a última, e o
erros.traduzir converte as violações em mensagens do domínio.
"""

from datetime import date

from pydantic import BaseModel, ValidationError, field_validator, model_validator

from .erros import DadosInvalidos


def _limpar_nome(v: str) -> str:
    v = v.strip()
    if not v:
        raise ValueError("O nome é obrigatório.")
    if len(v) > 255:
        raise ValueError("O nome deve ter no máximo 255 caracteres.")
    return v


class CategoriaNova(BaseModel):
    nome: str

    @field_validator("nome")
    @classmethod
    def nome_ok(cls, v):
        return _limpar_nome(v)


class CategoriaAtualizacao(BaseModel):
    nome: str | None = None

    @field_validator("nome")
    @classmethod
    def nome_ok(cls, v):
        return None if v is None else _limpar_nome(v)


class ArtefatoNovo(BaseModel):
    id_local: int
    id_periodo: int
    id_civilizacao: int
    nome: str
    descricao: str | None = None
    data_aquisicao: date

    @field_validator("nome")
    @classmethod
    def nome_ok(cls, v):
        return _limpar_nome(v)


class ArtefatoAtualizacao(BaseModel):
    id_local: int | None = None
    id_periodo: int | None = None
    id_civilizacao: int | None = None
    nome: str | None = None
    descricao: str | None = None
    data_aquisicao: date | None = None

    @field_validator("nome")
    @classmethod
    def nome_ok(cls, v):
        return None if v is None else _limpar_nome(v)


class ExposicaoNova(BaseModel):
    nome: str
    data_inicio: date
    data_fim: date

    @field_validator("nome")
    @classmethod
    def nome_ok(cls, v):
        return _limpar_nome(v)

    @model_validator(mode="after")
    def datas_ok(self):
        if self.data_inicio > self.data_fim:
            raise ValueError(
                "A data de início não pode ser posterior à data de término."
            )
        return self


class ExposicaoAtualizacao(BaseModel):
    nome: str | None = None
    data_inicio: date | None = None
    data_fim: date | None = None

    @field_validator("nome")
    @classmethod
    def nome_ok(cls, v):
        return None if v is None else _limpar_nome(v)

    @model_validator(mode="after")
    def datas_ok(self):
        if self.data_inicio and self.data_fim and self.data_inicio > self.data_fim:
            raise ValueError(
                "A data de início não pode ser posterior à data de término."
            )
        return self


class ArtefatosNaExposicao(BaseModel):
    artefatos: list[int]

    @field_validator("artefatos")
    @classmethod
    def lista_ok(cls, v):
        if not v:
            raise ValueError("Informe ao menos um artefato.")
        if any(i < 1 for i in v):
            raise ValueError("Os ids dos artefatos devem ser positivos.")
        return v


def validar(modelo, **dados):
    try:
        return modelo(**dados)
    except ValidationError as e:
        msgs = []
        for err in e.errors():
            campo = ".".join(str(x) for x in err["loc"])
            if err["type"] == "missing":
                msgs.append(f"{campo}: campo obrigatório.")
            elif err["type"] == "value_error":
                msgs.append(err["msg"].removeprefix("Value error, "))
            else:
                msgs.append(f"{campo}: valor inválido.")
        raise DadosInvalidos(msgs) from e
