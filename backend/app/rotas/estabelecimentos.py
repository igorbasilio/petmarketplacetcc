from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.banco_dados import obter_banco
from app.esquemas.estabelecimento import (
    CriarBloqueio,
    Horario,
    RespostaBloqueio,
    RespostaEstabelecimento,
    SalvarEstabelecimento,
    SalvarHorarios,
)
from app.modelos import TipoUsuario
from app.nucleo.dependencias import exigir_tipo
from app.repositorios.acesso import estabelecimento_do_prestador
from app.servicos import estabelecimentos

roteador = APIRouter(prefix="/estabelecimentos", tags=["Estabelecimentos"])
prestador = exigir_tipo(TipoUsuario.PRESTADOR)


@roteador.get("/meus", response_model=list[RespostaEstabelecimento])
def listar(banco: Session = Depends(obter_banco), usuario=Depends(prestador)):
    return estabelecimentos.listar(banco, usuario)


@roteador.post("", response_model=RespostaEstabelecimento, status_code=201)
def criar(
    dados: SalvarEstabelecimento, banco: Session = Depends(obter_banco), usuario=Depends(prestador)
):
    return estabelecimentos.salvar(banco, usuario, dados)


@roteador.put("/{identificador}", response_model=RespostaEstabelecimento)
def salvar(
    identificador: int,
    dados: SalvarEstabelecimento,
    banco: Session = Depends(obter_banco),
    usuario=Depends(prestador),
):
    return estabelecimentos.salvar(banco, usuario, dados, identificador)


@roteador.get("/{identificador}/horarios", response_model=list[Horario])
def horarios(identificador: int, banco: Session = Depends(obter_banco), usuario=Depends(prestador)):
    return estabelecimento_do_prestador(banco, identificador, usuario.id).horarios


@roteador.put("/{identificador}/horarios", response_model=list[Horario])
def salvar_horarios(
    identificador: int,
    dados: SalvarHorarios,
    banco: Session = Depends(obter_banco),
    usuario=Depends(prestador),
):
    return estabelecimentos.salvar_horarios(banco, usuario, identificador, dados)


@roteador.get("/{identificador}/bloqueios", response_model=list[RespostaBloqueio])
def bloqueios(
    identificador: int, banco: Session = Depends(obter_banco), usuario=Depends(prestador)
):
    return estabelecimento_do_prestador(banco, identificador, usuario.id).bloqueios


@roteador.post("/{identificador}/bloqueios", response_model=RespostaBloqueio, status_code=201)
def criar_bloqueio(
    identificador: int,
    dados: CriarBloqueio,
    banco: Session = Depends(obter_banco),
    usuario=Depends(prestador),
):
    return estabelecimentos.criar_bloqueio(banco, usuario, identificador, dados)


@roteador.delete("/{identificador}/bloqueios/{bloqueio_id}", status_code=204)
def remover(
    identificador: int,
    bloqueio_id: int,
    banco: Session = Depends(obter_banco),
    usuario=Depends(prestador),
):
    estabelecimentos.remover_bloqueio(banco, usuario, identificador, bloqueio_id)
