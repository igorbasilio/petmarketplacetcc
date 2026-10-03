from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import select

from app.modelos import AgendaDisponibilidade, BloqueioAgenda, Estabelecimento, Pet
from app.nucleo.tempo import FUSO_LOCAL, instante_futuro, utc
from app.repositorios.agendamentos import existe_conflito


def bloquear_recursos(banco, estabelecimento_id, pet_id=None):
    # Sempre a mesma ordem: estabelecimento, pet. Todas as escritas da agenda usam este bloqueio.
    banco.scalar(
        select(Estabelecimento)
        .where(Estabelecimento.id == estabelecimento_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if pet_id is not None:
        banco.scalar(
            select(Pet)
            .where(Pet.id == pet_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )


def dentro_expediente(banco, estabelecimento_id, inicio, fim):
    local_inicio, local_fim = utc(inicio).astimezone(FUSO_LOCAL), utc(fim).astimezone(FUSO_LOCAL)
    if local_inicio.date() != local_fim.date():
        return False
    dia = (local_inicio.weekday() + 1) % 7  # Domingo=0 conforme dicionário.
    horarios = banco.scalars(
        select(AgendaDisponibilidade).where(
            AgendaDisponibilidade.estabelecimento_id == estabelecimento_id,
            AgendaDisponibilidade.ativo.is_(True),
            AgendaDisponibilidade.dia_semana == dia,
        )
    )
    return any(
        h.hora_inicio <= local_inicio.time() and h.hora_fim >= local_fim.time() for h in horarios
    )


def verificar_intervalo(banco, servico, pet, inicio, ignorar_id=None):
    inicio = instante_futuro(inicio)
    fim = inicio + timedelta(minutes=servico.duracao_minutos)
    if (
        (pet is not None and not pet.ativo)
        or not servico.ativo
        or not servico.estabelecimento.ativo
    ):
        raise HTTPException(409, "Pet, serviço e estabelecimento precisam estar ativos.")
    if not dentro_expediente(banco, servico.estabelecimento_id, inicio, fim):
        raise HTTPException(409, "Horário fora da disponibilidade do estabelecimento.")
    bloqueio = banco.scalar(
        select(BloqueioAgenda.id)
        .where(
            BloqueioAgenda.estabelecimento_id == servico.estabelecimento_id,
            BloqueioAgenda.inicio_em < fim,
            BloqueioAgenda.fim_em > inicio,
        )
        .limit(1)
    )
    if bloqueio:
        raise HTTPException(409, "O estabelecimento bloqueou esse horário.")
    if existe_conflito(
        banco,
        servico.estabelecimento_id,
        pet.id if pet is not None else None,
        inicio,
        fim,
        ignorar_id,
    ):
        raise HTTPException(409, "Horário ocupado para o estabelecimento ou para o pet.")
    return inicio, fim


def horarios_livres(banco, servico, pet, dia):
    if dia < datetime.now(FUSO_LOCAL).date() or (dia - datetime.now(FUSO_LOCAL).date()).days > 90:
        raise HTTPException(422, "Escolha uma data entre hoje e os próximos 90 dias.")
    horarios = banco.scalars(
        select(AgendaDisponibilidade).where(
            AgendaDisponibilidade.estabelecimento_id == servico.estabelecimento_id,
            AgendaDisponibilidade.dia_semana == (dia.weekday() + 1) % 7,
            AgendaDisponibilidade.ativo.is_(True),
        )
    )
    livres = []
    for horario in horarios:
        inicio = datetime.combine(dia, horario.hora_inicio, FUSO_LOCAL)
        limite = datetime.combine(dia, horario.hora_fim, FUSO_LOCAL)
        while inicio + timedelta(minutes=servico.duracao_minutos) <= limite:
            try:
                valido, fim = verificar_intervalo(banco, servico, pet, inicio)
                livres.append({"inicio_em": valido, "fim_em": fim})
            except HTTPException as erro:
                if erro.status_code not in (409, 422):
                    raise
            inicio += timedelta(minutes=15)
    return sorted(livres, key=lambda item: item["inicio_em"])
