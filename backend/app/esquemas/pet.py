from datetime import date, datetime
from decimal import Decimal

from pydantic import Field, field_validator

from app.esquemas.comum import Esquema
from app.nucleo.tempo import FUSO_LOCAL


class PetBase(Esquema):
    nome: str = Field(min_length=1, max_length=100)
    especie: str = Field(min_length=1, max_length=60)
    raca: str | None = Field(default=None, max_length=100)
    data_nascimento: date | None = None
    peso: Decimal | None = Field(default=None, gt=0, le=99999)
    sexo: str | None = Field(default=None, max_length=20)
    ativo: bool = True
    alergias: str | None = Field(default=None, max_length=5000)
    observacoes_medicas: str | None = Field(default=None, max_length=5000)


    @field_validator("data_nascimento", mode="before")
    @classmethod
    def aceitar_data_historica(cls, valor):
        if isinstance(valor, str) and len(valor) > 10:
            try:
                valor = datetime.fromisoformat(valor)
            except ValueError:
                return valor
        if isinstance(valor, datetime):
            if valor.tzinfo is not None:
                valor = valor.astimezone(FUSO_LOCAL)
            return valor.date()
        return valor


class CriarPet(PetBase):
    pass


class AtualizarPet(PetBase):
    pass


class RespostaPet(PetBase):
    id: int
    tutor_id: int
