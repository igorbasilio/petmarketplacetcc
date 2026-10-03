"""Execute periodicamente: python -m app.tarefas.lembretes."""

from datetime import timedelta

from sqlalchemy import select

from app.banco_dados import SessaoLocal
from app.modelos import Agendamento, Estabelecimento, StatusAgendamento, agora_utc
from app.servicos.notificacoes import registrar


def executar(banco):
    agora = agora_utc()
    # Um único executor por vez, inclusive em múltiplos processos.
    estabelecimentos = list(
        banco.scalars(select(Estabelecimento).order_by(Estabelecimento.id).with_for_update())
    )
    for estabelecimento in estabelecimentos:
        itens = banco.scalars(
            select(Agendamento).where(
                Agendamento.estabelecimento_id == estabelecimento.id,
                Agendamento.status.in_([StatusAgendamento.PENDENTE, StatusAgendamento.CONFIRMADO]),
                Agendamento.inicio_em > agora,
                Agendamento.inicio_em <= agora + timedelta(hours=24),
            )
        )
        for item in itens:
            chave = f"lembrete:{item.id}:{item.inicio_em.isoformat()}"
            registrar(
                banco,
                item.tutor_id,
                "LEMBRETE",
                "Seu atendimento está chegando",
                f"O atendimento de {item.pet.nome} ocorrerá nas próximas 24 horas.",
                chave,
            )
    banco.commit()


if __name__ == "__main__":
    with SessaoLocal() as banco:
        executar(banco)
