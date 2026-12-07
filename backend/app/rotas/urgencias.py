from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.banco_dados import obter_banco
from app.esquemas.urgencia import CriarUrgencia, RespostaUrgencia
from app.modelos import TipoUsuario
from app.nucleo.dependencias import exigir_tipo, obter_usuario_atual
from app.servicos import urgencias

roteador = APIRouter(prefix="/urgencias", tags=["Urgências"])
tutor = exigir_tipo(TipoUsuario.TUTOR)


@roteador.get("", response_model=list[RespostaUrgencia])
def listar(banco: Session = Depends(obter_banco), usuario=Depends(obter_usuario_atual)):
    return urgencias.listar(banco, usuario)


@roteador.post("", response_model=RespostaUrgencia, status_code=201)
def criar(dados: CriarUrgencia, banco: Session = Depends(obter_banco), usuario=Depends(tutor)):
    return urgencias.criar(banco, usuario, dados)


@roteador.patch("/{identificador}/encerrar", response_model=RespostaUrgencia)
def encerrar(identificador: int, banco: Session = Depends(obter_banco), usuario=Depends(tutor)):
    return urgencias.encerrar(banco, usuario, identificador)
