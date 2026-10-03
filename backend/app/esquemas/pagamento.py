from datetime import datetime
from decimal import Decimal

from app.esquemas.comum import Esquema


class CriarCheckout(Esquema):
    agendamento_id: int


class RespostaPagamento(Esquema):
    id: int
    agendamento_id: int
    valor: Decimal
    metodo: str
    status: str
    checkout_url: str | None = None
    pago_em: datetime | None = None
