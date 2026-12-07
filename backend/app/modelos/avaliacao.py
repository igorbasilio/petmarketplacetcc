from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.banco_dados import Base
from app.modelos.comum import agora_utc


class Avaliacao(Base):
    __tablename__ = "avaliacoes"
    __table_args__ = (CheckConstraint("nota BETWEEN 1 AND 5", name="ck_avaliacao_nota"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    agendamento_id: Mapped[int] = mapped_column(ForeignKey("agendamentos.id"), unique=True)
    tutor_id: Mapped[int] = mapped_column(ForeignKey("tutores.usuario_id"))
    estabelecimento_id: Mapped[int] = mapped_column(ForeignKey("estabelecimentos.id"), index=True)
    nota: Mapped[int] = mapped_column()
    comentario: Mapped[str | None] = mapped_column(Text)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora_utc)
