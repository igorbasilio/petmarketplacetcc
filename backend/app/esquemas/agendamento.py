from datetime import datetime
from decimal import Decimal

from pydantic import Field

from app.esquemas.comum import Esquema
from app.modelos import StatusAgendamento


class CriarAgendamento(Esquema):
    pet_id: int
    servico_id: int
    inicio_em: datetime
    observacoes: str | None = Field(default=None, max_length=3000)
    chave_operacao: str = Field(min_length=16, max_length=64)


class Reagendar(Esquema):
    inicio_em: datetime


class AtualizarStatusAgendamento(Esquema):
    status: StatusAgendamento


class RespostaAgendamento(Esquema):
    id: int
    tutor_id: int
    pet_id: int
    servico_id: int
    estabelecimento_id: int
    inicio_em: datetime
    fim_em: datetime
    valor_contratado: Decimal
    status: StatusAgendamento
    observacoes: str | None = None
    nome_pet: str | None = None
    nome_servico: str | None = None
    nome_estabelecimento: str | None = None
    avaliacao_id: int | None = None
    pagamento_status: str | None = None
