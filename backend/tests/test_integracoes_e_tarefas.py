from datetime import timedelta
from decimal import Decimal

from conftest import cabecalho
from fastapi import HTTPException
from test_fluxos import criar

from app.config import configuracoes
from app.integracoes.mercado_pago import validar_assinatura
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
            "sandbox_init_point": "https://sandbox.mercadopago.com.br/checkout/teste",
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
