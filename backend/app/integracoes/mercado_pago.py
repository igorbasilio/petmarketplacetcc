"""Checkout Pro via Preferences API; nunca recebe dados de cartão."""

import hashlib
import hmac
import time
from urllib.parse import urlparse

import httpx
from fastapi import HTTPException

from app.config import configuracoes


class MercadoPago:
    def exigir_configuracao(self):
        if not configuracoes.mercado_pago_token:
            raise HTTPException(
                503, "Configure as credenciais de teste do Mercado Pago para habilitar o pagamento."
            )

    def requisitar(self, metodo, caminho, *, dados=None, parametros=None, chave=None):
        self.exigir_configuracao()
        cabecalhos = {"Authorization": f"Bearer {configuracoes.mercado_pago_token}"}
        if chave:
            cabecalhos["X-Idempotency-Key"] = chave
        try:
            with httpx.Client(base_url="https://api.mercadopago.com", timeout=15) as cliente:
                resposta = cliente.request(
                    metodo, caminho, json=dados, params=parametros, headers=cabecalhos
                )
                resposta.raise_for_status()
                return resposta.json()
        except (httpx.HTTPError, ValueError):
            # Não expor credenciais, dados da requisição ou respostas do provedor.
            raise HTTPException(
                503,
                "Não foi possível confirmar a operação no Mercado Pago. Consulte o status antes de tentar novamente.",
            )

    def validar_ambiente(self, dados):
        # Checkout Pro de contas de teste pode retornar live_mode=true.
        # Identifica o recebedor pela conta autenticada, sem confiar no navegador.
        conta = self.requisitar("GET", "/users/me")
        if not conta.get("id") or str(dados.get("collector_id")) != str(conta["id"]):
            raise HTTPException(409, "O pagamento pertence a outra conta recebedora.")
        conta_teste = "test_user" in (conta.get("tags") or [])
        if configuracoes.pagamento_sandbox:
            if not conta_teste:
                raise HTTPException(409, "O ambiente de teste exige uma conta recebedora de teste.")
        elif conta_teste or dados.get("live_mode") is not True:
            raise HTTPException(409, "O pagamento pertence a outro ambiente.")

    def criar_checkout(self, pagamento, agendamento):
        retorno = configuracoes.url_frontend.rstrip("/") + "/tutor/pagamentos"
        dados = {
            "external_reference": f"pet-pagamento-{pagamento.id}",
            "items": [
                {
                    "id": str(agendamento.id),
                    "title": agendamento.servico.nome,
                    "quantity": 1,
                    "currency_id": "BRL",
                    "unit_price": float(pagamento.valor),
                }
            ],
            "back_urls": {"success": retorno, "failure": retorno, "pending": retorno},
            "expires": True,
            "expiration_date_to": agendamento.inicio_em.isoformat(),
        }
        if retorno.startswith("https://"):
            dados["auto_return"] = "approved"
        if configuracoes.url_api_publica:
            if not configuracoes.url_api_publica.startswith("https://"):
                raise HTTPException(503, "A URL pública do webhook precisa utilizar HTTPS.")
            dados["notification_url"] = (
                configuracoes.url_api_publica.rstrip("/") + "/pagamentos/webhook"
            )
        return self.requisitar(
            "POST", "/checkout/preferences", dados=dados, chave=f"checkout-{pagamento.id}"
        )

    def recuperar_checkout(self, pagamento):
        dados = self.requisitar(
            "GET",
            "/checkout/preferences/search",
            parametros={"external_reference": f"pet-pagamento-{pagamento.id}"},
        )
        elementos = dados.get("elements", [])
        if len(elementos) != 1:
            return None
        return self.requisitar("GET", f"/checkout/preferences/{elementos[0]['id']}")

    def consultar_pagamentos(self, pagamento):
        return self.requisitar(
            "GET",
            "/v1/payments/search",
            parametros={
                "external_reference": f"pet-pagamento-{pagamento.id}",
                "sort": "date_created",
                "criteria": "desc",
            },
        ).get("results", [])

    def consultar_pagamento(self, identificador):
        if not str(identificador).isdigit():
            raise HTTPException(422, "Identificador de pagamento inválido.")
        return self.requisitar("GET", f"/v1/payments/{identificador}")

    def estornar(self, pagamento):
        return self.requisitar(
            "POST",
            f"/v1/payments/{pagamento.transacao_externa}/refunds",
            dados={},
            chave=f"estorno-{pagamento.id}",
        )


def validar_assinatura(identificador, request_id, assinatura):
    segredo = configuracoes.mercado_pago_webhook_segredo
    if not segredo:
        raise HTTPException(503, "Webhook ainda não configurado.")
    try:
        partes = dict(parte.strip().split("=", 1) for parte in assinatura.split(","))
        ts, assinatura_recebida = partes["ts"], partes["v1"]
        timestamp = int(ts)
        segundos = timestamp / 1000 if timestamp > 10**12 else timestamp
        if abs(time.time() - segundos) > 300:
            raise ValueError
        if not request_id or not identificador:
            raise ValueError
        manifesto = f"id:{identificador};request-id:{request_id};ts:{ts};"
        esperado = hmac.new(segredo.encode(), manifesto.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(esperado, assinatura_recebida):
            raise ValueError
    except (ValueError, KeyError, AttributeError, TypeError):
        raise HTTPException(401, "Assinatura de notificação inválida.")


def url_checkout(dados):
    # Contas de teste usam init_point; sandbox_init_point não é funcional.
    # PAYMENT_SANDBOX continua validando a conta recebedora na confirmação.
    url = dados.get("init_point")
    # URL fornecida pelo provedor deve apontar para um domínio dele.
    host = (urlparse(url or "").hostname or "").lower()
    if (
        not url
        or not url.startswith("https://")
        or not (
            host == "mercadopago.com.br"
            or host.endswith(".mercadopago.com.br")
            or host == "mercadopago.com"
            or host.endswith(".mercadopago.com")
        )
    ):
        raise HTTPException(
            503, "O provedor não retornou um checkout válido para o ambiente configurado."
        )
    return url
