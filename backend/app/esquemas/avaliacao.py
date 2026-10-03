from datetime import datetime

from pydantic import Field

from app.esquemas.comum import Esquema


class CriarAvaliacao(Esquema):
    agendamento_id: int
    nota: int = Field(ge=1, le=5, strict=True)
    comentario: str | None = Field(default=None, max_length=2000)


class RespostaAvaliacao(Esquema):
    id: int
    agendamento_id: int
    estabelecimento_id: int
    nota: int
    comentario: str | None = None
    criado_em: datetime
