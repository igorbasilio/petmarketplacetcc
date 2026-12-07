from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.banco_dados import obter_banco
from app.esquemas.notificacao import RespostaNotificacao
from app.nucleo.dependencias import obter_usuario_atual
from app.servicos import notificacoes

roteador = APIRouter(prefix="/notificacoes", tags=["Notificações"])


@roteador.get("", response_model=list[RespostaNotificacao])
def listar(banco: Session = Depends(obter_banco), usuario=Depends(obter_usuario_atual)):
    return notificacoes.listar(banco, usuario)


@roteador.get("/resumo")
def resumo(banco: Session = Depends(obter_banco), usuario=Depends(obter_usuario_atual)):
    return notificacoes.resumo(banco, usuario)


@roteador.patch("/{identificador}/lida")
def lida(
    identificador: int, banco: Session = Depends(obter_banco), usuario=Depends(obter_usuario_atual)
):
    return notificacoes.marcar_lida(banco, usuario, identificador)


@roteador.patch("/lidas")
def todas_lidas(banco: Session = Depends(obter_banco), usuario=Depends(obter_usuario_atual)):
    return notificacoes.marcar_todas_lidas(banco, usuario)
