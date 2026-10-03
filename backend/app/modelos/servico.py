from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.modelos.agendamento import Agendamento
    from app.modelos.estabelecimento import Estabelecimento

from decimal import Decimal

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.banco_dados import Base


class Servico(Base):
    __tablename__ = "catalogo_servicos"
    __table_args__ = (
        CheckConstraint("preco > 0", name="ck_servico_preco"),
        CheckConstraint("duracao_minutos > 0", name="ck_servico_duracao"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    estabelecimento_id: Mapped[int] = mapped_column(
        ForeignKey("estabelecimentos.id", ondelete="CASCADE"), index=True
    )
    nome: Mapped[str] = mapped_column(String(120))
    descricao: Mapped[str | None] = mapped_column(Text)
    categoria: Mapped[str] = mapped_column(String(80), default="Outros")
    preco: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    duracao_minutos: Mapped[int] = mapped_column()
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    estabelecimento: Mapped["Estabelecimento"] = relationship(back_populates="servicos")
    agendamentos: Mapped[list["Agendamento"]] = relationship(back_populates="servico")
