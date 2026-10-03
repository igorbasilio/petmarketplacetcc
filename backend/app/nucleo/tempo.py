from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from fastapi import HTTPException

FUSO_LOCAL = ZoneInfo("America/Sao_Paulo")


def utc(valor: datetime) -> datetime:
    # SQLite não preserva o offset; datas persistidas sem offset são UTC.
    return (
        valor.replace(tzinfo=timezone.utc)
        if valor.tzinfo is None
        else valor.astimezone(timezone.utc)
    )


def instante_futuro(valor: datetime) -> datetime:
    if valor.tzinfo is None:
        raise HTTPException(422, "Informe a data com fuso horário.")
    valor = utc(valor)
    if valor <= datetime.now(timezone.utc):
        raise HTTPException(422, "O horário deve estar no futuro.")
    return valor
