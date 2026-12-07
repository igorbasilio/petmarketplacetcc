from typing import Annotated

from pydantic import EmailStr, Field, StringConstraints

from app.esquemas.comum import Esquema
from app.modelos import TipoUsuario


class SolicitacaoCadastro(Esquema):
    nome: str = Field(min_length=3, max_length=120)
    email: EmailStr = Field(max_length=180)
    senha: Annotated[str, StringConstraints(strip_whitespace=False)] = Field(min_length=8)
    tipo: TipoUsuario
    documento: str = Field(min_length=11, max_length=18)
    telefone: str | None = Field(default=None, max_length=20)


class SolicitacaoLogin(Esquema):
    email: EmailStr = Field(max_length=180)
    senha: Annotated[str, StringConstraints(strip_whitespace=False)] = Field(min_length=1)


class RespostaUsuario(Esquema):
    id: int
    nome: str
    email: EmailStr = Field(max_length=180)
    tipo: TipoUsuario
    documento: str
    ativo: bool
    telefone: str | None = None


class RespostaToken(Esquema):
    token_acesso: str
    tipo_token: str = "bearer"
    usuario: RespostaUsuario


class SolicitarRecuperacao(Esquema):
    email: EmailStr = Field(max_length=180)


class RedefinirSenha(Esquema):
    token: str = Field(min_length=32, max_length=200)
    senha: Annotated[str, StringConstraints(strip_whitespace=False)] = Field(min_length=8)
