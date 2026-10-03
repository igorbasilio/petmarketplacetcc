from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.banco_dados import Base
from app.modelos.comum import agora_utc


class RecuperacaoSenha(Base):
    __tablename__ = "recuperacoes_senha"
    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    token_hash: Mapped[str] = mapped_column(String(255), unique=True)
    expira_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    utilizada_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    criada_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora_utc)
