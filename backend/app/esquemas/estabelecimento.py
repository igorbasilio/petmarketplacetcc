from datetime import datetime, time
from decimal import Decimal

from pydantic import EmailStr, Field, computed_field, model_validator

from app.esquemas.comum import Esquema


class DadosEndereco(Esquema):
    cep: str | None = Field(default=None, pattern=r"^\d{8}$")
    logradouro: str | None = Field(default=None, max_length=220)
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


class DadosEstabelecimento(Esquema):
    nome_fantasia: str = Field(min_length=2, max_length=150)
    descricao: str | None = Field(default=None, max_length=5000)
    razao_social: str | None = Field(default=None, max_length=180)
    tipo_estabelecimento: str = Field(default="Pet shop", min_length=2, max_length=80)
    telefone: str | None = Field(default=None, max_length=20)
    email_comercial: EmailStr | None = Field(default=None, max_length=180)
    ativo: bool = True
    endereco_detalhado: DadosEndereco | None = None


class SalvarEstabelecimento(DadosEstabelecimento):
    telefone: str = Field(min_length=1, max_length=20)
    endereco_detalhado: DadosEndereco

    @model_validator(mode="after")
    def validar_endereco_completo(self):
        endereco = self.endereco_detalhado
        if not all((
            endereco.cep, endereco.logradouro, endereco.numero, endereco.bairro,
            endereco.cidade, endereco.uf,
        )):
            raise ValueError("Informe telefone e endereço completo do estabelecimento.")
        return self


class RespostaEstabelecimento(DadosEstabelecimento):
    id: int
    prestador_id: int

    @computed_field
    @property
    def cep(self) -> str | None:
        return self.endereco_detalhado.cep if self.endereco_detalhado else None

    @computed_field
    @property
    def endereco(self) -> str | None:
        return self.endereco_detalhado.logradouro if self.endereco_detalhado else None

    @computed_field
    @property
    def cidade(self) -> str | None:
        return self.endereco_detalhado.cidade if self.endereco_detalhado else None

    @computed_field
    @property
    def estado(self) -> str | None:
        return self.endereco_detalhado.uf if self.endereco_detalhado else None

    @computed_field
    @property
    def latitude(self) -> Decimal | None:
        return self.endereco_detalhado.latitude if self.endereco_detalhado else None

    @computed_field
    @property
    def longitude(self) -> Decimal | None:
        return self.endereco_detalhado.longitude if self.endereco_detalhado else None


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
