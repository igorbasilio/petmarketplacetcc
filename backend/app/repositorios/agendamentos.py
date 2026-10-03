from sqlalchemy import or_, select
from sqlalchemy.orm import joinedload

from app.modelos import Agendamento, Estabelecimento, Servico, StatusAgendamento, TipoUsuario

STATUS_ATIVOS = [
    StatusAgendamento.PENDENTE,
    StatusAgendamento.CONFIRMADO,
    StatusAgendamento.EM_ANDAMENTO,
    StatusAgendamento.AGUARDANDO_RETIRADA,
]


def consultar_do_usuario(banco, usuario, estabelecimento_id=None):
    consulta = select(Agendamento).options(
        joinedload(Agendamento.pet),
        joinedload(Agendamento.servico).joinedload(Servico.estabelecimento),
        joinedload(Agendamento.avaliacao),
        joinedload(Agendamento.pagamento),
    )
    if usuario.tipo == TipoUsuario.TUTOR:
        consulta = consulta.where(Agendamento.tutor_id == usuario.id)
    else:
        consulta = consulta.join(
            Estabelecimento, Estabelecimento.id == Agendamento.estabelecimento_id
        ).where(Estabelecimento.prestador_id == usuario.id)
    if estabelecimento_id is not None:
        consulta = consulta.where(Agendamento.estabelecimento_id == estabelecimento_id)
    return consulta.order_by(Agendamento.inicio_em.desc())


def existe_conflito(banco, estabelecimento_id, pet_id, inicio, fim, ignorar_id=None):
    consulta = select(Agendamento.id).where(
        Agendamento.status.in_(STATUS_ATIVOS),
        or_(Agendamento.estabelecimento_id == estabelecimento_id, Agendamento.pet_id == pet_id),
        Agendamento.inicio_em < fim,
        Agendamento.fim_em > inicio,
    )
    if ignorar_id is not None:
        consulta = consulta.where(Agendamento.id != ignorar_id)
    return banco.scalar(consulta.limit(1)) is not None


def operacao_anterior(banco, tutor_id, chave):
    return banco.scalar(
        select(Agendamento).where(
            Agendamento.tutor_id == tutor_id, Agendamento.chave_operacao == chave
        )
    )
