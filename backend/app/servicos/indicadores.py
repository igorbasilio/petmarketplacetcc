from datetime import datetime, time, timedelta
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func, select

from app.modelos import Agendamento, Avaliacao, Estabelecimento, StatusAgendamento
from app.nucleo.tempo import FUSO_LOCAL
from app.repositorios.acesso import estabelecimento_do_prestador


def consultar(banco, usuario, inicio, fim, estabelecimento_id=None):
    if fim < inicio or (fim - inicio).days > 366:
        raise HTTPException(422, "Informe um período válido de até 366 dias.")
    if estabelecimento_id:
        estabelecimento_do_prestador(banco, estabelecimento_id, usuario.id)
    de = datetime.combine(inicio, time.min, FUSO_LOCAL)
    ate = datetime.combine(fim + timedelta(days=1), time.min, FUSO_LOCAL)
    consulta = (
        select(Agendamento)
        .join(Estabelecimento, Estabelecimento.id == Agendamento.estabelecimento_id)
        .where(
            Estabelecimento.prestador_id == usuario.id,
            Agendamento.inicio_em >= de,
            Agendamento.inicio_em < ate,
        )
    )
    if estabelecimento_id:
        consulta = consulta.where(Agendamento.estabelecimento_id == estabelecimento_id)
    itens = list(banco.scalars(consulta))
    concluidos = [item for item in itens if item.status == StatusAgendamento.CONCLUIDO]
    ids = [item.id for item in concluidos]
    media, total_avaliacoes = banco.execute(
        select(func.avg(Avaliacao.nota), func.count(Avaliacao.id)).where(
            Avaliacao.agendamento_id.in_(ids)
        )
    ).one()
    return {
        "total_agendamentos": len(itens),
        "concluidos": len(concluidos),
        "cancelados": sum(item.status == StatusAgendamento.CANCELADO for item in itens),
        "valor_servicos_concluidos": sum(
            (item.valor_contratado for item in concluidos), Decimal("0")
        ),
        "nota_media": float(media) if media is not None else None,
        "total_avaliacoes": total_avaliacoes,
        "por_status": {
            status.value: sum(item.status == status for item in itens)
            for status in StatusAgendamento
        },
    }
