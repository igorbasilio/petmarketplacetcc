from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.banco_dados import Base
from app.modelos.comum import agora_utc


class SolicitacaoUrgencia(Base):
    __tablename__ = "solicitacoes_urgencia"
    __table_args__ = (
        UniqueConstraint("tutor_id", "chave_operacao", name="uq_urgencia_operacao"),
        CheckConstraint("status IN ('ABERTA', 'ENCERRADA')", name="ck_urgencia_status"),
        CheckConstraint(
            "latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180",
            name="ck_urgencia_coordenadas",
        ),
        CheckConstraint("raio_km > 0 AND raio_km <= 100", name="ck_urgencia_raio"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    tutor_id: Mapped[int] = mapped_column(ForeignKey("tutores.usuario_id"), index=True)
    pet_id: Mapped[int] = mapped_column(ForeignKey("pets.id"), index=True)
    descricao: Mapped[str] = mapped_column(Text)
    telefone_contato: Mapped[str] = mapped_column(String(20))
    latitude: Mapped[Decimal] = mapped_column(Numeric(9, 6))
    longitude: Mapped[Decimal] = mapped_column(Numeric(9, 6))
    raio_km: Mapped[int] = mapped_column()
    status: Mapped[str] = mapped_column(String(20), default="ABERTA")
    chave_operacao: Mapped[str] = mapped_column(String(64))
    criada_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora_utc)
    expira_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    encerrada_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
