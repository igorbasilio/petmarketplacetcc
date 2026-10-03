from fastapi import HTTPException
from sqlalchemy import select

from app.modelos import Avaliacao, Estabelecimento, StatusAgendamento, TipoUsuario
from app.repositorios.acesso import agendamento_do_usuario
from app.servicos.disponibilidade import bloquear_recursos
from app.servicos.notificacoes import registrar


def criar(banco, usuario, dados):
    item = agendamento_do_usuario(banco, dados.agendamento_id, usuario)
    bloquear_recursos(banco, item.estabelecimento_id, item.pet_id)
    banco.refresh(item)
    if item.status != StatusAgendamento.CONCLUIDO:
        raise HTTPException(409, "Somente atendimentos concluídos podem ser avaliados.")
    existente = banco.scalar(select(Avaliacao).where(Avaliacao.agendamento_id == item.id))
    if existente:
        if existente.nota == dados.nota and existente.comentario == dados.comentario:
            return existente
        raise HTTPException(409, "Esse atendimento já foi avaliado.")
    avaliacao = Avaliacao(
        agendamento_id=item.id,
        tutor_id=usuario.id,
        estabelecimento_id=item.estabelecimento_id,
        nota=dados.nota,
        comentario=dados.comentario,
    )
    banco.add(avaliacao)
    registrar(
        banco,
        item.servico.estabelecimento.prestador_id,
        "AVALIACAO",
        "Nova avaliação",
        f"O serviço {item.servico.nome} recebeu nota {dados.nota}.",
    )
    banco.commit()
    return avaliacao


def listar(banco, usuario, estabelecimento_id=None):
    consulta = select(Avaliacao)
    if usuario.tipo == TipoUsuario.TUTOR:
        consulta = consulta.where(Avaliacao.tutor_id == usuario.id)
    else:
        consulta = consulta.join(Estabelecimento).where(Estabelecimento.prestador_id == usuario.id)
    if estabelecimento_id:
        consulta = consulta.where(Avaliacao.estabelecimento_id == estabelecimento_id)
    return list(banco.scalars(consulta.order_by(Avaliacao.criado_em.desc()).limit(200)))
