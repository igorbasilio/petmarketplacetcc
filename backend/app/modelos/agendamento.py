from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.modelos.avaliacao import Avaliacao
    from app.modelos.pagamento import Pagamento
    from app.modelos.pet import Pet
    from app.modelos.servico import Servico
    from app.modelos.usuario import Tutor

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.banco_dados import Base
from app.modelos.comum import StatusAgendamento, agora_utc


class Agendamento(Base):
    __tablename__ = "agendamentos"
    __table_args__ = (
        UniqueConstraint("tutor_id", "chave_operacao", name="uq_agendamento_operacao"),
        CheckConstraint("fim_em > inicio_em", name="ck_agendamento_intervalo"),
        CheckConstraint("valor_contratado > 0", name="ck_agendamento_valor"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    tutor_id: Mapped[int] = mapped_column(ForeignKey("tutores.usuario_id"), index=True)
    pet_id: Mapped[int] = mapped_column(ForeignKey("pets.id"), index=True)
    estabelecimento_id: Mapped[int] = mapped_column(ForeignKey("estabelecimentos.id"), index=True)
    servico_id: Mapped[int] = mapped_column(ForeignKey("catalogo_servicos.id"), index=True)
    inicio_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    fim_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    valor_contratado: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    status: Mapped[StatusAgendamento] = mapped_column(
        Enum(StatusAgendamento, name="status_agendamento"), default=StatusAgendamento.PENDENTE
    )
    observacoes: Mapped[str | None] = mapped_column(Text)
    chave_operacao: Mapped[str | None] = mapped_column(String(64))
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora_utc)
    tutor: Mapped["Tutor"] = relationship(back_populates="agendamentos", foreign_keys=[tutor_id])
    pet: Mapped["Pet"] = relationship(back_populates="agendamentos")
    servico: Mapped["Servico"] = relationship(back_populates="agendamentos")
    avaliacao: Mapped["Avaliacao | None"] = relationship(uselist=False)
    pagamento: Mapped["Pagamento | None"] = relationship(uselist=False)
