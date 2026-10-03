from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.banco_dados import Base
from app.modelos.comum import agora_utc


class Notificacao(Base):
    __tablename__ = "notificacoes"
    __table_args__ = (UniqueConstraint("usuario_id", "chave_evento", name="uq_notificacao_evento"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    tipo: Mapped[str] = mapped_column(String(40))
    titulo: Mapped[str] = mapped_column(String(150))
    mensagem: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30), default="ENVIADA")
    chave_evento: Mapped[str | None] = mapped_column(String(100))
    criada_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora_utc)
    enviada_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=agora_utc)
    lida_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
