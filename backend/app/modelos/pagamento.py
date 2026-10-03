from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.banco_dados import Base


class Pagamento(Base):
    __tablename__ = "pagamentos"
    id: Mapped[int] = mapped_column(primary_key=True)
    agendamento_id: Mapped[int] = mapped_column(ForeignKey("agendamentos.id"), unique=True)
    valor: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    metodo: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(30), default="PENDENTE")
    transacao_externa: Mapped[str | None] = mapped_column(String(150), unique=True)
    pago_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    preferencia_id: Mapped[str | None] = mapped_column(String(150), unique=True)
    checkout_url: Mapped[str | None] = mapped_column(String(2000))
    tentativa_iniciada_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
