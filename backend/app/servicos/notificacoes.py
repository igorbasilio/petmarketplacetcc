from sqlalchemy import func, select, update

from app.modelos import Notificacao, agora_utc


def registrar(banco, usuario_id, tipo, titulo, mensagem, chave=None):
    if chave and banco.scalar(
        select(Notificacao.id).where(
            Notificacao.usuario_id == usuario_id, Notificacao.chave_evento == chave
        )
    ):
        return
    banco.add(
        Notificacao(
            usuario_id=usuario_id, tipo=tipo, titulo=titulo, mensagem=mensagem, chave_evento=chave
        )
    )


def avisar_agendamento(banco, agendamento, titulo, mensagem):
    for usuario_id in (agendamento.tutor_id, agendamento.servico.estabelecimento.prestador_id):
        registrar(banco, usuario_id, "AGENDAMENTO", titulo, mensagem)


def listar(banco, usuario):
    return list(
        banco.scalars(
            select(Notificacao)
            .where(Notificacao.usuario_id == usuario.id)
            .order_by(Notificacao.criada_em.desc())
            .limit(200)
        )
    )


def marcar_lida(banco, usuario, identificador):
    from fastapi import HTTPException

    item = banco.scalar(
        select(Notificacao).where(
            Notificacao.id == identificador, Notificacao.usuario_id == usuario.id
        )
    )
    if not item:
        raise HTTPException(404, "Notificação não localizada.")
    item.lida_em = item.lida_em or agora_utc()
    banco.commit()
    return {"mensagem": "Notificação marcada como lida."}


def resumo(banco, usuario):
    nao_lidas = banco.scalar(
        select(func.count())
        .select_from(Notificacao)
        .where(Notificacao.usuario_id == usuario.id, Notificacao.lida_em.is_(None))
    )
    ultima = banco.scalar(
        select(Notificacao)
        .where(Notificacao.usuario_id == usuario.id)
        .order_by(Notificacao.id.desc())
        .limit(1)
    )
    return {
        "nao_lidas": nao_lidas,
        "ultima_id": ultima.id if ultima else 0,
        "ultima_titulo": ultima.titulo if ultima else None,
    }


def marcar_todas_lidas(banco, usuario):
    resultado = banco.execute(
        update(Notificacao)
        .where(Notificacao.usuario_id == usuario.id, Notificacao.lida_em.is_(None))
        .values(lida_em=agora_utc())
    )
    banco.commit()
    return {"mensagem": "Notificações marcadas como lidas.", "quantidade": resultado.rowcount}
