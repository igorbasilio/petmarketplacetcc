from datetime import timedelta
from decimal import Decimal

import pytest
from conftest import cabecalho
from fastapi import HTTPException
from test_fluxos import criar

from app.config import configuracoes
from app.integracoes.mercado_pago import MercadoPago, url_checkout, validar_assinatura
from app.modelos import Agendamento, Endereco, Estabelecimento, Notificacao, Pagamento, agora_utc
from app.servicos import pagamentos
from app.tarefas.lembretes import executar as lembretes


def test_lembrete_nao_duplica(ambiente):
    cliente, sessoes, ids = ambiente
    ag = criar(cliente, ids)
    with sessoes() as banco:
        item = banco.get(Agendamento, ag["id"])
        item.inicio_em = agora_utc() + timedelta(hours=12)
        item.fim_em = item.inicio_em + timedelta(hours=1)
        banco.commit()
        lembretes(banco)
        lembretes(banco)
        assert banco.query(Notificacao).filter(Notificacao.tipo == "LEMBRETE").count() == 1


def test_estorno_so_conclui_apos_confirmacao(ambiente, monkeypatch):
    cliente, sessoes, ids = ambiente
    ag = criar(cliente, ids)
    with sessoes() as banco:
        banco.add(
            Pagamento(
                agendamento_id=ag["id"],
                valor=65,
                metodo="PIX",
                status="APROVADO",
                transacao_externa="123",
            )
        )
        banco.commit()
    cliente.patch(
        f"/agendamentos/{ag['id']}/status",
        json={"status": "CANCELADO"},
        headers=cabecalho(ids["tutor"]),
    )
    monkeypatch.setattr(
        pagamentos.gateway, "estornar", lambda item: {"status": "pending", "amount": 65}
    )
    with sessoes() as banco:
        pagamentos.processar_estornos(banco)
        assert banco.get(Agendamento, ag["id"]).pagamento.status == "ESTORNO_PENDENTE"
    monkeypatch.setattr(
        pagamentos.gateway, "estornar", lambda item: {"status": "approved", "amount": 65}
    )
    with sessoes() as banco:
        pagamentos.processar_estornos(banco)
        pagamentos.processar_estornos(banco)
        assert banco.get(Agendamento, ag["id"]).pagamento.status == "ESTORNADO"
        assert (
            banco.query(Notificacao).filter(Notificacao.chave_evento.like("estorno:%")).count() == 1
        )


def test_checkout_indeterminado_nao_cria_outra_cobranca(ambiente, monkeypatch):
    cliente, sessoes, ids = ambiente
    ag = criar(cliente, ids)
    chamadas = []
    monkeypatch.setattr(pagamentos.gateway, "exigir_configuracao", lambda: None)

    def falhar(pagamento, agendamento):
        chamadas.append(pagamento.id)
        raise HTTPException(503, "Resultado desconhecido")

    monkeypatch.setattr(pagamentos.gateway, "criar_checkout", falhar)
    monkeypatch.setattr(pagamentos.gateway, "recuperar_checkout", lambda item: None)
    dados = {"agendamento_id": ag["id"]}
    assert (
        cliente.post(
            "/pagamentos/checkout", json=dados, headers=cabecalho(ids["tutor"])
        ).status_code
        == 503
    )
    assert (
        cliente.post(
            "/pagamentos/checkout", json=dados, headers=cabecalho(ids["tutor"])
        ).status_code
        == 409
    )
    assert len(chamadas) == 1
    with sessoes() as banco:
        assert banco.query(Pagamento).count() == 1
        assert banco.query(Pagamento).one().status == "INDETERMINADO"
    monkeypatch.setattr(
        pagamentos.gateway,
        "recuperar_checkout",
        lambda item: {
            "id": "recuperada",
            "init_point": "https://www.mercadopago.com.br/checkout/teste",
        },
    )
    assert (
        cliente.post("/pagamentos/checkout", json=dados, headers=cabecalho(ids["tutor"])).json()[
            "status"
        ]
        == "PENDENTE"
    )
    assert len(chamadas) == 1


def test_proximidade_e_coordenadas_obrigatorias_em_par(ambiente):
    cliente, sessoes, ids = ambiente
    with sessoes() as banco:
        loja = banco.get(Estabelecimento, ids["estabelecimento"])
        loja.endereco_detalhado = Endereco(latitude=Decimal("-15.83"), longitude=Decimal("-48.05"))
        banco.commit()
    retorno = cliente.get("/servicos?latitude=-15.83&longitude=-48.05&raio_km=1")
    assert retorno.status_code == 200, retorno.text
    assert retorno.json()[0]["distancia_km"] == 0
    assert cliente.get("/servicos?latitude=0&longitude=0&raio_km=1").json() == []
    assert cliente.get("/servicos?latitude=-15.83").status_code == 422


def test_senha_preserva_espacos_e_assinatura_invalida(ambiente, monkeypatch):
    cliente, sessoes, ids = ambiente
    dados = {
        "nome": "Usuário Espaços",
        "email": "espacos@teste.com",
        "senha": " senha1234 ",
        "tipo": "TUTOR",
        "documento": "12345678909",
    }
    assert cliente.post("/autenticacao/cadastro", json=dados).status_code == 201
    assert (
        cliente.post(
            "/autenticacao/login", json={"email": dados["email"], "senha": dados["senha"]}
        ).status_code
        == 200
    )
    assert (
        cliente.post(
            "/autenticacao/login", json={"email": dados["email"], "senha": dados["senha"].strip()}
        ).status_code
        == 401
    )
    monkeypatch.setattr(configuracoes, "mercado_pago_webhook_segredo", "segredo")
    import time

    import pytest

    with pytest.raises(HTTPException) as falha:
        validar_assinatura("123", "id", f"ts={int(time.time())},v1=é")
    assert falha.value.status_code == 401


@pytest.mark.parametrize("sandbox", [True, False])
def test_checkout_usa_init_point_em_ambos_ambientes(monkeypatch, sandbox):
    monkeypatch.setattr(configuracoes, "pagamento_sandbox", sandbox)
    dados = {
        "init_point": "https://www.mercadopago.com.br/checkout/teste",
        "sandbox_init_point": "https://sandbox.mercadopago.com.br/checkout/teste",
    }
    assert url_checkout(dados) == dados["init_point"]
    with pytest.raises(HTTPException):
        url_checkout({"sandbox_init_point": dados["sandbox_init_point"]})
    with pytest.raises(HTTPException):
        url_checkout({"init_point": "https://mercadopago.com.br.exemplo.com/checkout"})


def test_checkout_legado_reutiliza_preferencia_sem_nova_cobranca(ambiente, monkeypatch):
    cliente, sessoes, ids = ambiente
    ag = criar(cliente, ids)
    monkeypatch.setattr(pagamentos.gateway, "exigir_configuracao", lambda: None)
    with sessoes() as banco:
        item = Pagamento(
            agendamento_id=ag["id"],
            valor=65,
            metodo="CHECKOUT",
            status="RECUSADO",
            preferencia_id="preferencia-existente",
            checkout_url="https://sandbox.mercadopago.com.br/checkout/teste",
        )
        banco.add(item)
        banco.commit()
        pagamento_id = item.id
    chamadas = []

    def consultar_preferencia(metodo, caminho):
        chamadas.append((metodo, caminho))
        return {
            "id": "preferencia-existente",
            "init_point": "https://www.mercadopago.com.br/checkout/teste",
        }

    def proibir_nova_cobranca(*args):
        pytest.fail("O checkout existente nao deve criar outra preferencia.")

    monkeypatch.setattr(pagamentos.gateway, "requisitar", consultar_preferencia)
    monkeypatch.setattr(pagamentos.gateway, "criar_checkout", proibir_nova_cobranca)
    for _ in range(2):
        retorno = cliente.post(
            "/pagamentos/checkout",
            json={"agendamento_id": ag["id"]},
            headers=cabecalho(ids["tutor"]),
        )
        assert retorno.status_code == 200, retorno.text
        assert retorno.json()["id"] == pagamento_id
        assert retorno.json()["status"] == "RECUSADO"
        assert retorno.json()["checkout_url"] == "https://www.mercadopago.com.br/checkout/teste"
    assert chamadas == [("GET", "/checkout/preferences/preferencia-existente")]
    with sessoes() as banco:
        assert banco.query(Pagamento).count() == 1
        assert banco.get(Pagamento, pagamento_id).preferencia_id == "preferencia-existente"


@pytest.mark.parametrize(
    "sandbox,conta_teste,live_mode,aceito",
    [
        (True, True, True, True),
        (True, True, False, True),
        (True, False, True, False),
        (True, False, False, False),
        (False, False, True, True),
        (False, False, False, False),
        (False, True, True, False),
        (False, True, False, False),
        (False, False, None, False),
    ],
)
def test_validacao_nao_confunde_contas_de_teste_e_producao(
    monkeypatch, sandbox, conta_teste, live_mode, aceito
):
    api = MercadoPago()
    monkeypatch.setattr(configuracoes, "pagamento_sandbox", sandbox)
    chamadas = []

    def consultar_conta(metodo, caminho):
        chamadas.append((metodo, caminho))
        return {"id": 42, "tags": ["test_user"] if conta_teste else []}

    monkeypatch.setattr(api, "requisitar", consultar_conta)
    dados = {"collector_id": 42, "live_mode": live_mode}
    if aceito:
        api.validar_ambiente(dados)
    else:
        with pytest.raises(HTTPException) as falha:
            api.validar_ambiente(dados)
        assert falha.value.status_code == 409
    assert chamadas == [("GET", "/users/me")]
    dados["collector_id"] = 99
    with pytest.raises(HTTPException) as falha:
        api.validar_ambiente(dados)
    assert falha.value.status_code == 409


def test_pagamento_conta_teste_live_mode_true_confirma_uma_vez(ambiente, monkeypatch):
    cliente, sessoes, ids = ambiente
    ag = criar(cliente, ids)
    with sessoes() as banco:
        item = Pagamento(agendamento_id=ag["id"], valor=65, metodo="CHECKOUT", status="PENDENTE")
        banco.add(item)
        banco.commit()
        pagamento_id = item.id
    dados = {
        "id": 123,
        "external_reference": f"pet-pagamento-{pagamento_id}",
        "transaction_amount": 65,
        "currency_id": "BRL",
        "live_mode": True,
        "collector_id": 42,
        "status": "approved",
        "payment_type_id": "credit_card",
    }
    monkeypatch.setattr(configuracoes, "pagamento_sandbox", True)
    monkeypatch.setattr(pagamentos.gateway, "consultar_pagamentos", lambda item: [dados])
    monkeypatch.setattr(
        pagamentos.gateway, "requisitar", lambda *args, **kwargs: {"id": 42, "tags": ["test_user"]}
    )
    for _ in range(2):
        retorno = cliente.post(
            f"/pagamentos/{pagamento_id}/consultar", headers=cabecalho(ids["tutor"])
        )
        assert retorno.status_code == 200, retorno.text
        assert retorno.json()["status"] == "APROVADO"
    with sessoes() as banco:
        assert banco.get(Pagamento, pagamento_id).transacao_externa == "123"
        assert (
            banco.query(Notificacao)
            .filter(Notificacao.chave_evento == f"pagamento:{pagamento_id}")
            .count()
            == 1
        )
