from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.banco_dados import obter_banco
from app.esquemas.servico import AtualizarServico, CriarServico, RespostaServico
from app.modelos import TipoUsuario
from app.nucleo.dependencias import exigir_tipo
from app.servicos import catalogo

roteador = APIRouter(prefix="/servicos", tags=["Catálogo"])
prestador = exigir_tipo(TipoUsuario.PRESTADOR)


@roteador.get("", response_model=list[RespostaServico])
def buscar(
    busca: str | None = Query(None, max_length=120),
    categoria: str | None = Query(None, max_length=80),
    preco_minimo: Decimal | None = Query(None, ge=0),
    preco_maximo: Decimal | None = Query(None, ge=0),
    nota_minima: float | None = Query(None, ge=1, le=5),
    latitude: float | None = Query(None, ge=-90, le=90),
    longitude: float | None = Query(None, ge=-180, le=180),
    raio_km: float = Query(20, gt=0, le=500),
    dia: date | None = None,
    banco: Session = Depends(obter_banco),
):
    return catalogo.buscar(
        banco,
        busca,
        categoria,
        preco_minimo,
        preco_maximo,
        nota_minima,
        latitude,
        longitude,
        raio_km,
        dia,
    )


@roteador.get("/categorias", response_model=list[str])
def categorias(banco: Session = Depends(obter_banco)):
    return catalogo.listar_categorias(banco)


@roteador.get("/meus", response_model=list[RespostaServico])
def meus(
    estabelecimento_id: int | None = None,
    banco: Session = Depends(obter_banco),
    usuario=Depends(prestador),
):
    return catalogo.listar_meus(banco, usuario, estabelecimento_id)


@roteador.post("", response_model=RespostaServico, status_code=201)
def criar(dados: CriarServico, banco: Session = Depends(obter_banco), usuario=Depends(prestador)):
    return catalogo.salvar(banco, usuario, dados)


@roteador.put("/{identificador}", response_model=RespostaServico)
def atualizar(
    identificador: int,
    dados: AtualizarServico,
    banco: Session = Depends(obter_banco),
    usuario=Depends(prestador),
):
    return catalogo.salvar(banco, usuario, dados, identificador)


@roteador.delete("/{identificador}")
def remover(identificador: int, banco: Session = Depends(obter_banco), usuario=Depends(prestador)):
    return catalogo.remover(banco, usuario, identificador)
