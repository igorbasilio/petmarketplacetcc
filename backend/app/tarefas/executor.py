"""Processador local de lembretes e estornos; independente do servidor HTTP."""

import logging
import signal
from threading import Event

from sqlalchemy.exc import SQLAlchemyError

from app.banco_dados import SessaoLocal
from app.config import configuracoes
from app.servicos.pagamentos import processar_estornos
from app.tarefas.lembretes import executar as gerar_lembretes

log = logging.getLogger(__name__)
encerrar = Event()


def executar_ciclo():
    with SessaoLocal() as banco:
        gerar_lembretes(banco)
    if configuracoes.mercado_pago_token:
        with SessaoLocal() as banco:
            processar_estornos(banco)


def executar():
    logging.basicConfig(level=logging.INFO)
    signal.signal(signal.SIGTERM, lambda *_: encerrar.set())
    signal.signal(signal.SIGINT, lambda *_: encerrar.set())
    while not encerrar.is_set():
        try:
            executar_ciclo()
        except SQLAlchemyError:
            log.error("Não foi possível processar as tarefas; haverá nova tentativa.")
        encerrar.wait(60)


if __name__ == "__main__":
    executar()
