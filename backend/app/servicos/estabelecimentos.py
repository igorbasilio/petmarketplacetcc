from fastapi import HTTPException
from sqlalchemy import select

from app.modelos import (
    AgendaDisponibilidade,
    Agendamento,
    BloqueioAgenda,
    Endereco,
    Estabelecimento,
    agora_utc,
)
from app.nucleo.tempo import instante_futuro
from app.repositorios.acesso import estabelecimento_do_prestador
from app.repositorios.agendamentos import STATUS_ATIVOS
from app.servicos.disponibilidade import dentro_expediente


def listar(banco, usuario):
    return list(
        banco.scalars(
            select(Estabelecimento)
            .where(Estabelecimento.prestador_id == usuario.id)
            .order_by(Estabelecimento.nome_fantasia)
        )
    )


def salvar(banco, usuario, dados, identificador=None):
    item = (
        estabelecimento_do_prestador(banco, identificador, usuario.id, True)
        if identificador
        else Estabelecimento(prestador_id=usuario.id)
    )
    if dados.endereco_detalhado is not None:
        endereco = dados.endereco_detalhado
        if not all(
            [
                dados.telefone,
                endereco.cep,
                endereco.logradouro,
                endereco.numero,
                endereco.bairro,
                endereco.cidade,
                endereco.uf,
            ]
        ):
            raise HTTPException(422, "Informe telefone e endereço completo do estabelecimento.")
    valores = dados.model_dump(exclude={"endereco_detalhado"})
    for campo, valor in valores.items():
        setattr(
            item,
            campo,
            str(valor) if campo in ("latitude", "longitude") and valor is not None else valor,
        )
    if dados.endereco_detalhado:
        endereco = item.endereco_detalhado or Endereco()
        for campo, valor in dados.endereco_detalhado.model_dump().items():
            setattr(endereco, campo, valor)
        item.endereco_detalhado = endereco
        item.cep, item.endereco = endereco.cep, endereco.logradouro
        item.cidade, item.estado = endereco.cidade, endereco.uf
        item.latitude = str(endereco.latitude) if endereco.latitude is not None else None
        item.longitude = str(endereco.longitude) if endereco.longitude is not None else None
    banco.add(item)
    banco.commit()
    return item


def salvar_horarios(banco, usuario, identificador, dados):
    item = estabelecimento_do_prestador(banco, identificador, usuario.id, True)
    horarios = dados.horarios
    for indice, horario in enumerate(horarios):
        if any(
            horario.ativo
            and outro.ativo
            and horario.dia_semana == outro.dia_semana
            and horario.hora_inicio < outro.hora_fim
            and horario.hora_fim > outro.hora_inicio
            for outro in horarios[indice + 1 :]
        ):
            raise HTTPException(422, "Os períodos de disponibilidade não podem se sobrepor.")
    item.horarios = [AgendaDisponibilidade(**horario.model_dump()) for horario in horarios]
    banco.flush()
    futuros = banco.scalars(
        select(Agendamento).where(
            Agendamento.estabelecimento_id == identificador,
            Agendamento.status.in_(STATUS_ATIVOS),
            Agendamento.inicio_em > agora_utc(),
        )
    )
    if any(not dentro_expediente(banco, identificador, ag.inicio_em, ag.fim_em) for ag in futuros):
        banco.rollback()
        raise HTTPException(
            409,
            "A alteração deixaria um agendamento confirmado fora do expediente. Remarque ou cancele-o primeiro.",
        )
    banco.commit()
    return item.horarios


def criar_bloqueio(banco, usuario, identificador, dados):
    estabelecimento_do_prestador(banco, identificador, usuario.id, True)
    inicio, fim = instante_futuro(dados.inicio_em), instante_futuro(dados.fim_em)
    if fim <= inicio:
        raise HTTPException(422, "O fim do bloqueio deve ser posterior ao início.")
    ocupado = banco.scalar(
        select(Agendamento.id)
        .where(
            Agendamento.estabelecimento_id == identificador,
            Agendamento.status.in_(STATUS_ATIVOS),
            Agendamento.inicio_em < fim,
            Agendamento.fim_em > inicio,
        )
        .limit(1)
    )
    if ocupado:
        raise HTTPException(
            409, "Remarque ou cancele os agendamentos desse período antes de bloqueá-lo."
        )
    item = BloqueioAgenda(
        estabelecimento_id=identificador, inicio_em=inicio, fim_em=fim, motivo=dados.motivo
    )
    banco.add(item)
    banco.commit()
    return item


def remover_bloqueio(banco, usuario, identificador, bloqueio_id):
    estabelecimento_do_prestador(banco, identificador, usuario.id, True)
    item = banco.scalar(
        select(BloqueioAgenda).where(
            BloqueioAgenda.id == bloqueio_id, BloqueioAgenda.estabelecimento_id == identificador
        )
    )
    if not item:
        raise HTTPException(404, "Bloqueio não localizado.")
    banco.delete(item)
    banco.commit()
