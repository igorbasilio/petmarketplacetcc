import re
from datetime import datetime
from decimal import Decimal

from pydantic import Field, field_validator

from app.esquemas.comum import Esquema


class CriarUrgencia(Esquema):
    pet_id: int = Field(gt=0)
    descricao: str = Field(min_length=10, max_length=2000)
    telefone_contato: str = Field(pattern=r"^\+?[0-9 ()-]{8,20}$")
    latitude: Decimal = Field(ge=-90, le=90, decimal_places=6)
    longitude: Decimal = Field(ge=-180, le=180, decimal_places=6)
    raio_km: int = Field(default=20, ge=1, le=100)
    chave_operacao: str = Field(min_length=8, max_length=64)

    @field_validator("telefone_contato")
    @classmethod
    def validar_telefone(cls, valor):
        digitos = re.sub(r"\D", "", valor)
        if not 10 <= len(digitos) <= 13:
            raise ValueError("Informe um telefone com DDD.")
        return digitos


class RespostaUrgencia(Esquema):
    id: int
    pet_id: int
    nome_pet: str
    descricao: str
    telefone_contato: str
    status: str
    criada_em: datetime
    expira_em: datetime
    encerrada_em: datetime | None
    prestadores_notificados: int
