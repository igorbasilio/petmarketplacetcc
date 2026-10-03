from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.modelos.agendamento import Agendamento
    from app.modelos.usuario import Usuario

from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.banco_dados import Base


class Pet(Base):
    __tablename__ = "pets"
    id: Mapped[int] = mapped_column(primary_key=True)
    tutor_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"), index=True)
    nome: Mapped[str] = mapped_column(String(100))
    especie: Mapped[str] = mapped_column(String(60))
    raca: Mapped[str | None] = mapped_column(String(100))
    data_nascimento: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    peso: Mapped[Decimal | None] = mapped_column(Numeric(7, 2))
    sexo: Mapped[str | None] = mapped_column(String(20))
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    alergias: Mapped[str | None] = mapped_column(Text)
    observacoes_medicas: Mapped[str | None] = mapped_column(Text)
    tutor: Mapped["Usuario"] = relationship(back_populates="pets")
    agendamentos: Mapped[list["Agendamento"]] = relationship(back_populates="pet")
    alergias_registradas: Mapped[list["AlergiaPet"]] = relationship(cascade="all, delete-orphan")


class AlergiaPet(Base):
    __tablename__ = "alergias_pet"
    id: Mapped[int] = mapped_column(primary_key=True)
    pet_id: Mapped[int] = mapped_column(ForeignKey("pets.id", ondelete="CASCADE"), index=True)
    descricao: Mapped[str] = mapped_column(Text)
