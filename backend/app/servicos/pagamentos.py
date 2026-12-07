from decimal import Decimal
from urllib.parse import urlparse

from fastapi import HTTPException
from sqlalchemy import select

from app.integracoes.mercado_pago import MercadoPago, url_checkout
from app.modelos import Agendamento, Pagamento, StatusAgendamento, agora_utc
from app.nucleo.tempo import utc
from app.repositorios.acesso import agendamento_do_usuario
from app.servicos.disponibilidade import bloquear_recursos
from app.servicos.notificacoes import registrar

gateway = MercadoPago()


def listar(banco, usuario):
    return list(
        banco.scalars(
            select(Pagamento)
            .join(Agendamento)
            .where(Agendamento.tutor_id == usuario.id)
            .order_by(Pagamento.id.desc())
        )
    )


def criar_checkout(banco, usuario, agendamento_id):
    gateway.exigir_configuracao()
    agendamento = agendamento_do_usuario(banco, agendamento_id, usuario)
    bloquear_recursos(banco, agendamento.estabelecimento_id, agendamento.pet_id)
    banco.refresh(agendamento)
    if (
        agendamento.status not in (StatusAgendamento.PENDENTE, StatusAgendamento.CONFIRMADO)
        or utc(agendamento.inicio_em) <= agora_utc()
    ):
        raise HTTPException(
            409, "O pagamento online só está disponível antes do início do atendimento."
        )
    pagamento = banco.scalar(select(Pagamento).where(Pagamento.agendamento_id == agendamento.id))
    if pagamento:
        if pagamento.status in ("APROVADO", "ESTORNADO", "ESTORNO_PENDENTE", "CANCELADO"):
            raise HTTPException(409, "Não é possível iniciar outra cobrança para esse atendimento.")
        if pagamento.checkout_url:
            # Atualiza links legados consultando a mesma preferência, sem nova cobrança.
            if (urlparse(pagamento.checkout_url).hostname or "").startswith("sandbox."):
                if not pagamento.preferencia_id:
                    raise HTTPException(409, "A preferência do pagamento precisa ser verificada.")
                dados = gateway.requisitar(
                    "GET", f"/checkout/preferences/{pagamento.preferencia_id}"
                )
                pagamento.checkout_url = url_checkout(dados)
                banco.commit()
            return pagamento
        # Resultado desconhecido: reconciliar a mesma operação, jamais criar uma segunda.
        dados = gateway.recuperar_checkout(pagamento)
        if not dados:
            raise HTTPException(
                409, "A criação do checkout aguarda confirmação. Consulte novamente em instantes."
            )
    else:
        pagamento = Pagamento(
            agendamento_id=agendamento.id,
            valor=agendamento.valor_contratado,
            metodo="CHECKOUT",
            status="CRIANDO",
            tentativa_iniciada_em=agora_utc(),
        )
        banco.add(pagamento)
        banco.commit()  # Persiste a tentativa antes da chamada externa.
        try:
            dados = gateway.criar_checkout(pagamento, agendamento)
        except HTTPException:
            pagamento.status = "INDETERMINADO"
            banco.commit()
            raise
    pagamento.preferencia_id = str(dados["id"])
    pagamento.checkout_url = url_checkout(dados)
    pagamento.status = "PENDENTE"
    banco.commit()
    return pagamento


def aplicar_resultado(banco, pagamento, dados):
    if str(dados.get("external_reference")) != f"pet-pagamento-{pagamento.id}":
        raise HTTPException(409, "O pagamento não corresponde ao atendimento.")
    if (
        dados.get("currency_id") != "BRL"
        or Decimal(str(dados.get("transaction_amount", 0))) != pagamento.valor
    ):
        raise HTTPException(409, "Valor ou moeda incompatível com o atendimento.")
    gateway.validar_ambiente(dados)
    agendamento = banco.get(Agendamento, pagamento.agendamento_id)
    bloquear_recursos(banco, agendamento.estabelecimento_id, agendamento.pet_id)
    banco.refresh(agendamento)
    banco.refresh(pagamento)
    identificador = str(dados["id"])
    if pagamento.transacao_externa and pagamento.transacao_externa != identificador:
        raise HTTPException(
            409, "Há outra transação vinculada ao atendimento. Verificação manual necessária."
        )
    status = dados.get("status")
    if pagamento.status == "ESTORNADO":
        return pagamento
    if status == "approved":
        primeira = pagamento.status not in ("APROVADO", "ESTORNO_PENDENTE")
        pagamento.transacao_externa = identificador
        pagamento.metodo = (
            "PIX"
            if dados.get("payment_method_id") == "pix"
            else dados.get("payment_type_id", "CHECKOUT").upper()[:20]
        )
        pagamento.status = (
            "ESTORNO_PENDENTE" if agendamento.status == StatusAgendamento.CANCELADO else "APROVADO"
        )
        pagamento.pago_em = pagamento.pago_em or agora_utc()
        if primeira:
            registrar(
                banco,
                agendamento.tutor_id,
                "PAGAMENTO",
                "Pagamento confirmado",
                "O pagamento do atendimento foi confirmado pelo Mercado Pago.",
                f"pagamento:{pagamento.id}",
            )
    elif status == "refunded":
        pagamento.status = "ESTORNADO"
        pagamento.transacao_externa = identificador
    elif pagamento.status not in ("APROVADO", "ESTORNO_PENDENTE"):
        pagamento.status = {
            "rejected": "RECUSADO",
            "cancelled": "CANCELADO",
            "charged_back": "CONTESTADO",
        }.get(status, "PENDENTE")
    banco.commit()
    return pagamento


def consultar(banco, usuario, identificador):
    pagamento = banco.get(Pagamento, identificador)
    if pagamento is None:
        raise HTTPException(404, "Pagamento não localizado.")
    agendamento_do_usuario(banco, pagamento.agendamento_id, usuario)
    resultados = gateway.consultar_pagamentos(pagamento)
    # Prioriza aprovação/estorno; tentativas rejeitadas posteriores não apagam aprovação.
    resultados.sort(key=lambda item: item.get("status") not in ("approved", "refunded"))
    if resultados:
        aplicar_resultado(banco, pagamento, resultados[0])
    return pagamento


def receber_webhook(banco, identificador):
    dados = gateway.consultar_pagamento(identificador)
    referencia = str(dados.get("external_reference", ""))
    if not referencia.startswith("pet-pagamento-"):
        return {"recebido": True}
    try:
        local_id = int(referencia.removeprefix("pet-pagamento-"))
    except ValueError:
        raise HTTPException(422, "Referência inválida.")
    pagamento = banco.get(Pagamento, local_id)
    if pagamento:
        aplicar_resultado(banco, pagamento, dados)
    return {"recebido": True}


def processar_estornos(banco):
    itens = list(
        banco.scalars(
            select(Pagamento).where(Pagamento.status == "ESTORNO_PENDENTE").order_by(Pagamento.id)
        )
    )
    for item in itens:
        agendamento = banco.get(Agendamento, item.agendamento_id)
        bloquear_recursos(banco, agendamento.estabelecimento_id, agendamento.pet_id)
        banco.refresh(item)
        if item.status != "ESTORNO_PENDENTE":
            banco.commit()
            continue
        try:
            resultado = gateway.estornar(item)
            if (
                resultado.get("status") == "approved"
                and Decimal(str(resultado.get("amount", 0))) == item.valor
            ):
                item.status = "ESTORNADO"
                registrar(
                    banco,
                    agendamento.tutor_id,
                    "PAGAMENTO",
                    "Pagamento estornado",
                    "O Mercado Pago confirmou o estorno integral.",
                    f"estorno:{item.id}",
                )
            banco.commit()
        except HTTPException:
            banco.rollback()  # Mantém a solicitação para o próximo processamento.
