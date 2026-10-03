from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.modelos.servico import Servico
    from app.modelos.usuario import Usuario

from datetime import datetime, time
from decimal import Decimal

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Numeric, String, Text, Time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.banco_dados import Base
from app.modelos.comum import agora_utc


class Estabelecimento(Base):
    __tablename__ = "estabelecimentos"
    id: Mapped[int] = mapped_column(primary_key=True)
    prestador_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"), index=True
    )
    nome_fantasia: Mapped[str] = mapped_column(String(150))
    razao_social: Mapped[str | None] = mapped_column(String(180))
    tipo_estabelecimento: Mapped[str] = mapped_column(String(80), default="Pet shop")
    descricao: Mapped[str | None] = mapped_column(Text)
    telefone: Mapped[str | None] = mapped_column(String(20))
    email_comercial: Mapped[str | None] = mapped_column(String(180))
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=agora_utc)
    # Colunas legadas preservadas para compatibilidade com a primeira entrega.
    cep: Mapped[str | None] = mapped_column(String(9))
    endereco: Mapped[str | None] = mapped_column(String(220))
    cidade: Mapped[str | None] = mapped_column(String(100))
    estado: Mapped[str | None] = mapped_column(String(2))
    latitude: Mapped[str | None] = mapped_column(String(30))
    longitude: Mapped[str | None] = mapped_column(String(30))
    prestador: Mapped["Usuario"] = relationship(back_populates="estabelecimentos")
    servicos: Mapped[list["Servico"]] = relationship(back_populates="estabelecimento")
    endereco_detalhado: Mapped["Endereco | None"] = relationship(
        cascade="all, delete-orphan", uselist=False
    )
    horarios: Mapped[list["AgendaDisponibilidade"]] = relationship(cascade="all, delete-orphan")
    bloqueios: Mapped[list["BloqueioAgenda"]] = relationship(cascade="all, delete-orphan")


class Endereco(Base):
    __tablename__ = "enderecos"
    id: Mapped[int] = mapped_column(primary_key=True)
    estabelecimento_id: Mapped[int] = mapped_column(
        ForeignKey("estabelecimentos.id", ondelete="CASCADE"), unique=True
    )
    cep: Mapped[str | None] = mapped_column(String(8))
    logradouro: Mapped[str | None] = mapped_column(String(180))
    numero: Mapped[str | None] = mapped_column(String(20))
    complemento: Mapped[str | None] = mapped_column(String(100))
    bairro: Mapped[str | None] = mapped_column(String(100))
    cidade: Mapped[str | None] = mapped_column(String(100))
    uf: Mapped[str | None] = mapped_column(String(2))
    latitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))
    longitude: Mapped[Decimal | None] = mapped_column(Numeric(9, 6))


class AgendaDisponibilidade(Base):
    __tablename__ = "agenda_disponibilidade"
    __table_args__ = (
        CheckConstraint("dia_semana BETWEEN 0 AND 6", name="ck_agenda_dia"),
        CheckConstraint("hora_fim > hora_inicio", name="ck_agenda_intervalo"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    estabelecimento_id: Mapped[int] = mapped_column(
        ForeignKey("estabelecimentos.id", ondelete="CASCADE"), index=True
    )
    dia_semana: Mapped[int] = mapped_column()
    hora_inicio: Mapped[time] = mapped_column(Time)
    hora_fim: Mapped[time] = mapped_column(Time)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)


class BloqueioAgenda(Base):
    __tablename__ = "bloqueios_agenda"
    __table_args__ = (CheckConstraint("fim_em > inicio_em", name="ck_bloqueio_intervalo"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    estabelecimento_id: Mapped[int] = mapped_column(
        ForeignKey("estabelecimentos.id", ondelete="CASCADE"), index=True
    )
    inicio_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    fim_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    motivo: Mapped[str | None] = mapped_column(Text)
