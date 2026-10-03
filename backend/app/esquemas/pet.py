from datetime import datetime
from decimal import Decimal

from pydantic import Field

from app.esquemas.comum import Esquema


class PetBase(Esquema):
    nome: str = Field(min_length=1, max_length=100)
    especie: str = Field(min_length=1, max_length=60)
    raca: str | None = Field(default=None, max_length=100)
    data_nascimento: datetime | None = None
    peso: Decimal | None = Field(default=None, gt=0, le=99999)
    sexo: str | None = Field(default=None, max_length=20)
    ativo: bool = True
    alergias: str | None = Field(default=None, max_length=5000)
    observacoes_medicas: str | None = Field(default=None, max_length=5000)


class CriarPet(PetBase):
    pass


class AtualizarPet(PetBase):
    pass


class RespostaPet(PetBase):
    id: int
    tutor_id: int
