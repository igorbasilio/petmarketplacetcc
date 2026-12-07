from datetime import datetime, time
from decimal import Decimal

from pydantic import EmailStr, Field, model_validator

from app.esquemas.comum import Esquema


class DadosEndereco(Esquema):
    cep: str | None = Field(default=None, pattern=r"^\d{8}$")
    logradouro: str | None = Field(default=None, max_length=180)
    numero: str | None = Field(default=None, max_length=20)
    complemento: str | None = Field(default=None, max_length=100)
    bairro: str | None = Field(default=None, max_length=100)
    cidade: str | None = Field(default=None, max_length=100)
    uf: str | None = Field(default=None, pattern=r"^[A-Z]{2}$")
    latitude: Decimal | None = Field(default=None, ge=-90, le=90)
    longitude: Decimal | None = Field(default=None, ge=-180, le=180)

    @model_validator(mode="after")
    def par_coordenadas(self):
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("Informe latitude e longitude juntas.")
        return self


class SalvarEstabelecimento(Esquema):
    nome_fantasia: str = Field(min_length=2, max_length=150)
    descricao: str | None = Field(default=None, max_length=5000)
    razao_social: str | None = Field(default=None, max_length=180)
    tipo_estabelecimento: str = Field(default="Pet shop", min_length=2, max_length=80)
    telefone: str | None = Field(default=None, max_length=20)
    email_comercial: EmailStr | None = Field(default=None, max_length=180)
    ativo: bool = True
    endereco_detalhado: DadosEndereco | None = None
    # Contrato legado ainda aceito; novos formulários utilizam endereco_detalhado.
    cep: str | None = Field(default=None, max_length=9)
    endereco: str | None = Field(default=None, max_length=220)
    cidade: str | None = Field(default=None, max_length=100)
    estado: str | None = Field(default=None, pattern=r"^[A-Z]{2}$")
    latitude: Decimal | None = Field(default=None, ge=-90, le=90)
    longitude: Decimal | None = Field(default=None, ge=-180, le=180)


class RespostaEstabelecimento(SalvarEstabelecimento):
    id: int
    prestador_id: int


class Horario(Esquema):
    dia_semana: int = Field(ge=0, le=6)
    hora_inicio: time
    hora_fim: time
    ativo: bool = True

    @model_validator(mode="after")
    def intervalo(self):
        if self.hora_inicio >= self.hora_fim or self.hora_inicio.tzinfo or self.hora_fim.tzinfo:
            raise ValueError("Informe um intervalo válido, sem fuso nos horários.")
        return self


class SalvarHorarios(Esquema):
    horarios: list[Horario] = Field(max_length=28)


class CriarBloqueio(Esquema):
    inicio_em: datetime
    fim_em: datetime
    motivo: str | None = Field(default=None, max_length=500)


class RespostaBloqueio(CriarBloqueio):
    id: int
    estabelecimento_id: int
