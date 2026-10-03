from decimal import Decimal

from pydantic import Field

from app.esquemas.comum import Esquema


class ServicoBase(Esquema):
    nome: str = Field(min_length=2, max_length=120)
    descricao: str | None = Field(default=None, max_length=5000)
    categoria: str = Field(default="Outros", min_length=2, max_length=80)
    preco: Decimal = Field(gt=0, le=99999999, decimal_places=2)
    duracao_minutos: int = Field(gt=0, le=1440)
    ativo: bool = True


class CriarServico(ServicoBase):
    estabelecimento_id: int


class AtualizarServico(ServicoBase):
    pass


class RespostaServico(ServicoBase):
    id: int
    estabelecimento_id: int
    nome_estabelecimento: str | None = None
    cidade: str | None = None
    nota_media: float | None = None
    total_avaliacoes: int = 0
    distancia_km: float | None = None
