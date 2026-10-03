from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.modelos.agendamento import Agendamento
    from app.modelos.estabelecimento import Estabelecimento
    from app.modelos.pet import Pet

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.banco_dados import Base
from app.modelos.comum import TipoUsuario, agora_utc


class Usuario(Base):
    __tablename__ = "usuarios"
    __table_args__ = (
        UniqueConstraint("email", name="uq_usuarios_email"),
        UniqueConstraint("documento", name="uq_usuarios_documento"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(180), index=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    tipo: Mapped[TipoUsuario] = mapped_column(Enum(TipoUsuario, name="tipo_usuario"))
    documento: Mapped[str] = mapped_column(String(18), index=True)
    telefone: Mapped[str | None] = mapped_column(String(20))
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    versao_sessao: Mapped[int] = mapped_column(Integer, default=1)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora_utc)
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=agora_utc, onupdate=agora_utc
    )
    pets: Mapped[list["Pet"]] = relationship(back_populates="tutor")
    estabelecimentos: Mapped[list["Estabelecimento"]] = relationship(back_populates="prestador")
    agendamentos: Mapped[list["Agendamento"]] = relationship(
        back_populates="tutor", foreign_keys="Agendamento.tutor_id"
    )


class Tutor(Base):
    __tablename__ = "tutores"
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), primary_key=True)
    cpf: Mapped[str] = mapped_column(String(11), unique=True)


class PrestadorServico(Base):
    __tablename__ = "prestadores_servico"
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), primary_key=True)
    tipo_documento: Mapped[str] = mapped_column(String(4))
    numero_documento: Mapped[str] = mapped_column(String(14), unique=True)
