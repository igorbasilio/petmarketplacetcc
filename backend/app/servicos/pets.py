from fastapi import HTTPException
from sqlalchemy import select

from app.modelos import Agendamento, AlergiaPet, Pet, SolicitacaoUrgencia, agora_utc
from app.nucleo.tempo import FUSO_LOCAL
from app.repositorios.acesso import pet_do_tutor
from app.repositorios.agendamentos import STATUS_ATIVOS


def listar(banco, usuario):
    return list(banco.scalars(select(Pet).where(Pet.tutor_id == usuario.id).order_by(Pet.nome)))


def salvar(banco, usuario, dados, identificador=None):
    item = (
        pet_do_tutor(banco, identificador, usuario.id, True)
        if identificador
        else Pet(tutor_id=usuario.id)
    )
    if dados.data_nascimento and dados.data_nascimento > agora_utc().astimezone(FUSO_LOCAL).date():
        raise HTTPException(422, "A data de nascimento não pode estar no futuro.")
    if identificador and not dados.ativo:
        ativo = banco.scalar(
            select(Agendamento.id)
            .where(Agendamento.pet_id == identificador, Agendamento.status.in_(STATUS_ATIVOS))
            .limit(1)
        )
        if ativo:
            raise HTTPException(409, "Cancele ou conclua os atendimentos antes de inativar o pet.")
    for campo, valor in dados.model_dump(exclude={"alergias"}).items():
        setattr(item, campo, valor)
    item.alergias_registradas = [
        AlergiaPet(descricao=texto.strip())
        for texto in (dados.alergias or "").split(";")
        if texto.strip()
    ]
    banco.add(item)
    banco.commit()
    return item


def excluir(banco, usuario, identificador):
    item = pet_do_tutor(banco, identificador, usuario.id, True)
    if item.agendamentos or banco.scalar(
        select(SolicitacaoUrgencia.id).where(SolicitacaoUrgencia.pet_id == item.id).limit(1)
    ):
        raise HTTPException(
            409, "O pet possui histórico de agendamentos. Use a opção de inativação."
        )
    banco.delete(item)
    banco.commit()
