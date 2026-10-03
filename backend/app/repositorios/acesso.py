from fastapi import HTTPException
from sqlalchemy import select

from app.modelos import Agendamento, Estabelecimento, Pet, Servico, TipoUsuario


def estabelecimento_do_prestador(banco, identificador, usuario_id, bloquear=False):
    consulta = select(Estabelecimento).where(
        Estabelecimento.id == identificador, Estabelecimento.prestador_id == usuario_id
    )
    if bloquear:
        consulta = consulta.with_for_update()
    item = banco.scalar(consulta)
    if item is None:
        raise HTTPException(404, "Estabelecimento não localizado.")
    return item


def pet_do_tutor(banco, identificador, usuario_id, bloquear=False):
    consulta = select(Pet).where(Pet.id == identificador, Pet.tutor_id == usuario_id)
    if bloquear:
        consulta = consulta.with_for_update()
    item = banco.scalar(consulta)
    if item is None:
        raise HTTPException(404, "Pet não localizado.")
    return item


def servico_do_prestador(banco, identificador, usuario_id):
    item = banco.scalar(
        select(Servico)
        .join(Estabelecimento)
        .where(Servico.id == identificador, Estabelecimento.prestador_id == usuario_id)
    )
    if item is None:
        raise HTTPException(404, "Serviço não localizado.")
    return item


def agendamento_do_usuario(banco, identificador, usuario):
    item = banco.get(Agendamento, identificador)
    autorizado = item and (
        (usuario.tipo == TipoUsuario.TUTOR and item.tutor_id == usuario.id)
        or (
            usuario.tipo == TipoUsuario.PRESTADOR
            and item.servico.estabelecimento.prestador_id == usuario.id
        )
    )
    if not autorizado:
        raise HTTPException(404, "Agendamento não localizado.")
    return item
