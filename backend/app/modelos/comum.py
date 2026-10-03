"""Tipos compartilhados pelo domínio."""

import enum
from datetime import datetime, timezone


def agora_utc() -> datetime:
    return datetime.now(timezone.utc)


class TipoUsuario(str, enum.Enum):
    TUTOR = "TUTOR"
    PRESTADOR = "PRESTADOR"


class StatusAgendamento(str, enum.Enum):
    PENDENTE = "PENDENTE"
    CONFIRMADO = "CONFIRMADO"
    EM_ANDAMENTO = "EM_ANDAMENTO"
    AGUARDANDO_RETIRADA = "AGUARDANDO_RETIRADA"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"
