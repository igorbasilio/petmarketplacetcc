from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.banco_dados import obter_banco
from app.esquemas.agendamento import (
    AtualizarStatusAgendamento,
    CriarAgendamento,
    Reagendar,
    RespostaAgendamento,
)
from app.modelos import TipoUsuario
from app.nucleo.dependencias import exigir_tipo, obter_usuario_atual
from app.servicos import agendamentos

roteador = APIRouter(prefix="/agendamentos", tags=["Agendamentos"])


@roteador.get("/meus", response_model=list[RespostaAgendamento])
def listar(
    estabelecimento_id: int | None = None,
    banco: Session = Depends(obter_banco),
    usuario=Depends(obter_usuario_atual),
):
    return agendamentos.listar(banco, usuario, estabelecimento_id)


@roteador.get("/disponibilidade")
def horarios(
    servico_id: int,
    pet_id: int,
    dia: date,
    banco: Session = Depends(obter_banco),
    usuario=Depends(exigir_tipo(TipoUsuario.TUTOR)),
):
    return agendamentos.disponibilidade(banco, usuario, servico_id, pet_id, dia)


@roteador.post("", response_model=RespostaAgendamento, status_code=201)
def criar(
    dados: CriarAgendamento,
    banco: Session = Depends(obter_banco),
    usuario=Depends(exigir_tipo(TipoUsuario.TUTOR)),
):
    return agendamentos.criar(banco, usuario, dados)


@roteador.patch("/{identificador}/status", response_model=RespostaAgendamento)
def status(
    identificador: int,
    dados: AtualizarStatusAgendamento,
    banco: Session = Depends(obter_banco),
    usuario=Depends(obter_usuario_atual),
):
    return agendamentos.alterar_status(banco, usuario, identificador, dados.status)


@roteador.patch("/{identificador}/horario", response_model=RespostaAgendamento)
def horario(
    identificador: int,
    dados: Reagendar,
    banco: Session = Depends(obter_banco),
    usuario=Depends(obter_usuario_atual),
):
    return agendamentos.reagendar(banco, usuario, identificador, dados)
