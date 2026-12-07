from datetime import datetime, timedelta
from uuid import uuid4

from conftest import cabecalho

from app.config import configuracoes
from app.modelos import (
    Agendamento,
    Pagamento,
    RecuperacaoSenha,
    Servico,
    Usuario,
)
from app.nucleo.seguranca import hash_token
from app.nucleo.tempo import FUSO_LOCAL
from app.servicos import autenticacao, pagamentos


def reserva(ids, hora=10):
    inicio = datetime.now(FUSO_LOCAL).replace(
        hour=hora, minute=0, second=0, microsecond=0
    ) + timedelta(days=2)
    return {
        "pet_id": ids["pet"],
        "servico_id": ids["servico"],
        "inicio_em": inicio.isoformat(),
        "chave_operacao": str(uuid4()),
    }


def criar(cliente, ids, dados=None):
    resposta = cliente.post(
        "/agendamentos", json=dados or reserva(ids), headers=cabecalho(ids["tutor"])
    )
    assert resposta.status_code == 201, resposta.text
    return resposta.json()


def test_cadastro_documentos_e_login(ambiente):
    cliente, _, ids = ambiente
    dados = {
        "nome": "Nova tutora",
        "email": "nova@teste.com",
        "senha": "senha1234" * 12,
        "tipo": "TUTOR",
        "documento": "12345678900",
    }
    assert cliente.post("/autenticacao/cadastro", json=dados).status_code == 422
    dados["documento"] = "123.456.789-09"
    cadastro = cliente.post("/autenticacao/cadastro", json=dados)
    assert cadastro.status_code == 201, cadastro.text
    assert "senha_hash" not in cadastro.json()
    assert "token_acesso" not in cadastro.json()
    assert cliente.post("/autenticacao/cadastro", json=dados).status_code == 409
    login = cliente.post(
        "/autenticacao/login", json={"email": dados["email"], "senha": dados["senha"]}
    )
    assert login.status_code == 200, login.text
    assert (
        cliente.get(
            "/autenticacao/eu", headers={"Authorization": "Bearer " + login.json()["token_acesso"]}
        ).status_code
        == 200
    )
    assert cliente.get("/autenticacao/eu").status_code == 401


def test_inativo_nao_autentica(ambiente):
    cliente, sessoes, ids = ambiente
    with sessoes() as banco:
        banco.get(Usuario, ids["tutor"]).ativo = False
        banco.commit()
    assert (
        cliente.post(
            "/autenticacao/login", json={"email": "tutor@teste.com", "senha": "12345678"}
        ).status_code
        == 401
    )


def test_isolamento_entre_tutores(ambiente):
    cliente, _, ids = ambiente
    agendamento = criar(cliente, ids)
    assert (
        cliente.put(
            f"/pets/{ids['pet']}",
            json={"nome": "Invadido", "especie": "Cachorro"},
            headers=cabecalho(ids["outro"]),
        ).status_code
        == 404
    )
    assert (
        cliente.patch(
            f"/agendamentos/{agendamento['id']}/status",
            json={"status": "CANCELADO"},
            headers=cabecalho(ids["outro"]),
        ).status_code
        == 404
    )
    assert cliente.get("/agendamentos/meus", headers=cabecalho(ids["outro"])).json() == []
    assert (
        cliente.get(
            "/indicadores?inicio=2026-01-01&fim=2026-01-02", headers=cabecalho(ids["tutor"])
        ).status_code
        == 403
    )


def test_idempotencia_conflito_e_intervalos_adjacentes(ambiente):
    cliente, _, ids = ambiente
    dados = reserva(ids)
    primeiro = criar(cliente, ids, dados)
    segundo = criar(cliente, ids, dados)
    assert primeiro["id"] == segundo["id"]
    assert (
        cliente.post(
            "/agendamentos", json=reserva(ids), headers=cabecalho(ids["tutor"])
        ).status_code
        == 409
    )
    assert criar(cliente, ids, reserva(ids, 11))["id"] != primeiro["id"]
    dados["inicio_em"] = reserva(ids, 12)["inicio_em"]
    assert (
        cliente.post("/agendamentos", json=dados, headers=cabecalho(ids["tutor"])).status_code
        == 409
    )


def test_sem_expediente_passado_e_fuso(ambiente):
    cliente, _, ids = ambiente
    assert (
        cliente.post(
            "/agendamentos", json=reserva(ids, 7), headers=cabecalho(ids["tutor"])
        ).status_code
        == 409
    )
    dados = reserva(ids)
    dados["inicio_em"] = "2000-01-01T10:00:00-03:00"
    assert (
        cliente.post("/agendamentos", json=dados, headers=cabecalho(ids["tutor"])).status_code
        == 422
    )
    dados["inicio_em"] = "2090-01-01T10:00:00"
    assert (
        cliente.post("/agendamentos", json=dados, headers=cabecalho(ids["tutor"])).status_code
        == 422
    )


def test_status_historico_avaliacao_indicadores(ambiente):
    cliente, sessoes, ids = ambiente
    ag = criar(cliente, ids)
    caminho = f"/agendamentos/{ag['id']}/status"
    assert (
        cliente.patch(
            caminho, json={"status": "CONCLUIDO"}, headers=cabecalho(ids["prestador"])
        ).status_code
        == 409
    )
    assert (
        cliente.patch(
            caminho, json={"status": "CONFIRMADO"}, headers=cabecalho(ids["tutor"])
        ).status_code
        == 403
    )
    assert (
        cliente.post(
            "/avaliacoes",
            json={"agendamento_id": ag["id"], "nota": 5},
            headers=cabecalho(ids["tutor"]),
        ).status_code
        == 409
    )
    for status in ("CONFIRMADO", "EM_ANDAMENTO", "AGUARDANDO_RETIRADA", "CONCLUIDO"):
        assert (
            cliente.patch(
                caminho, json={"status": status}, headers=cabecalho(ids["prestador"])
            ).status_code
            == 200
        )
    assert (
        cliente.patch(
            caminho, json={"status": "PENDENTE"}, headers=cabecalho(ids["prestador"])
        ).status_code
        == 409
    )
    avaliacao = {"agendamento_id": ag["id"], "nota": 5, "comentario": "Muito bom."}
    primeiro = cliente.post("/avaliacoes", json=avaliacao, headers=cabecalho(ids["tutor"]))
    assert primeiro.status_code == 201, primeiro.text
    assert (
        cliente.post("/avaliacoes", json=avaliacao, headers=cabecalho(ids["tutor"])).json()["id"]
        == primeiro.json()["id"]
    )
    assert (
        cliente.post(
            "/avaliacoes", json={**avaliacao, "nota": 0}, headers=cabecalho(ids["tutor"])
        ).status_code
        == 422
    )
    with sessoes() as banco:
        banco.get(Servico, ids["servico"]).preco = 999
        banco.commit()
    dia = datetime.fromisoformat(reserva(ids)["inicio_em"]).date()
    metricas = cliente.get(
        f"/indicadores?inicio={dia}&fim={dia}", headers=cabecalho(ids["prestador"])
    )
    assert metricas.status_code == 200, metricas.text
    assert float(metricas.json()["valor_servicos_concluidos"]) == 65
    assert metricas.json()["nota_media"] == 5
    assert cliente.get("/notificacoes", headers=cabecalho(ids["tutor"])).json()


def test_cancelamento_estorno_e_remarcacao(ambiente):
    cliente, sessoes, ids = ambiente
    ag = criar(cliente, ids)
    assert (
        cliente.patch(
            f"/agendamentos/{ag['id']}/horario",
            json={"inicio_em": reserva(ids, 12)["inicio_em"]},
            headers=cabecalho(ids["tutor"]),
        ).status_code
        == 200
    )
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
    assert (
        cliente.patch(
            f"/agendamentos/{ag['id']}/status",
            json={"status": "CANCELADO"},
            headers=cabecalho(ids["tutor"]),
        ).status_code
        == 200
    )
    with sessoes() as banco:
        assert banco.get(Agendamento, ag["id"]).pagamento.status == "ESTORNO_PENDENTE"
    assert criar(cliente, ids, reserva(ids, 12))["status"] == "PENDENTE"


def test_bloqueio_disponibilidade_e_multiplos_estabelecimentos(ambiente):
    cliente, _, ids = ambiente
    prestador = cabecalho(ids["prestador"])
    segundo = cliente.post(
        "/estabelecimentos", json={"nome_fantasia": "Segunda unidade"}, headers=prestador
    )
    assert segundo.status_code == 422
    segundo = cliente.post(
        "/estabelecimentos",
        json={
            "nome_fantasia": "Segunda unidade",
            "telefone": "61990000000",
            "endereco_detalhado": {
                "cep": "72000000", "logradouro": "Rua de Teste", "numero": "1",
                "bairro": "Centro", "cidade": "Brasília", "uf": "DF",
            },
        },
        headers=prestador,
    )
    assert segundo.status_code == 201, segundo.text
    assert segundo.json()["cep"] == "72000000"
    assert segundo.json()["cidade"] == "Brasília"
    assert len(cliente.get("/estabelecimentos/meus", headers=prestador).json()) == 2
    assert (
        cliente.put(
            f"/estabelecimentos/{ids['estabelecimento']}/horarios",
            json={
                "horarios": [
                    {"dia_semana": 1, "hora_inicio": "08:00", "hora_fim": "12:00"},
                    {"dia_semana": 1, "hora_inicio": "11:00", "hora_fim": "14:00"},
                ]
            },
            headers=prestador,
        ).status_code
        == 422
    )
    criar(cliente, ids)
    inicio = reserva(ids)["inicio_em"]
    fim = reserva(ids, 11)["inicio_em"]
    assert (
        cliente.post(
            f"/estabelecimentos/{ids['estabelecimento']}/bloqueios",
            json={"inicio_em": inicio, "fim_em": fim},
            headers=prestador,
        ).status_code
        == 409
    )
    assert (
        cliente.put(
            f"/estabelecimentos/{ids['estabelecimento']}/horarios",
            json={"horarios": []},
            headers=prestador,
        ).status_code
        == 409
    )
    dia = datetime.fromisoformat(inicio).date()
    livres = cliente.get(
        f"/agendamentos/disponibilidade?servico_id={ids['servico']}&pet_id={ids['pet']}&dia={dia}",
        headers=cabecalho(ids["tutor"]),
    )
    assert livres.status_code == 200, livres.text
    assert all(
        datetime.fromisoformat(item["inicio_em"]).astimezone(FUSO_LOCAL).hour != 10
        for item in livres.json()
    )


def test_recuperacao_token_unico_revoga_sessao(ambiente, monkeypatch):
    cliente, sessoes, ids = ambiente
    enviados = []
    monkeypatch.setattr(configuracoes, "smtp_host", "smtp-teste")
    monkeypatch.setattr(
        autenticacao, "enviar_recuperacao", lambda email, token: enviados.append(token)
    )
    assert (
        cliente.post("/autenticacao/recuperar-senha", json={"email": "tutor@teste.com"}).status_code
        == 200
    )
    assert len(enviados) == 1
    with sessoes() as banco:
        registro = banco.query(RecuperacaoSenha).one()
        assert registro.token_hash == hash_token(enviados[0])
        assert registro.token_hash != enviados[0]
    dados = {"token": enviados[0], "senha": "novaSenha123" * 12}
    assert cliente.post("/autenticacao/redefinir-senha", json=dados).status_code == 200
    assert cliente.post("/autenticacao/redefinir-senha", json=dados).status_code == 422
    assert cliente.get("/autenticacao/eu", headers=cabecalho(ids["tutor"])).status_code == 401
    assert (
        cliente.post(
            "/autenticacao/login", json={"email": "tutor@teste.com", "senha": dados["senha"]}
        ).status_code
        == 200
    )


def test_pagamento_valida_valor_assinatura_e_idempotencia(ambiente, monkeypatch):
    cliente, sessoes, ids = ambiente
    ag = criar(cliente, ids)
    chamadas = []
    monkeypatch.setattr(pagamentos.gateway, "exigir_configuracao", lambda: None)

    def checkout(pagamento, agendamento):
        chamadas.append(pagamento.id)
        return {
            "id": "pref-teste",
            "init_point": "https://www.mercadopago.com.br/checkout/teste",
        }

    monkeypatch.setattr(pagamentos.gateway, "criar_checkout", checkout)
    retorno = cliente.post(
        "/pagamentos/checkout", json={"agendamento_id": ag["id"]}, headers=cabecalho(ids["tutor"])
    )
    assert retorno.status_code == 200, retorno.text
    assert (
        cliente.post(
            "/pagamentos/checkout",
            json={"agendamento_id": ag["id"]},
            headers=cabecalho(ids["tutor"]),
        ).json()["id"]
        == retorno.json()["id"]
    )
    assert len(chamadas) == 1
    dados = {
        "id": 123,
        "external_reference": f"pet-pagamento-{retorno.json()['id']}",
        "transaction_amount": 1,
        "currency_id": "BRL",
        "live_mode": False,
        "collector_id": 42,
        "status": "approved",
        "payment_method_id": "pix",
    }
    monkeypatch.setattr(
        pagamentos.gateway, "requisitar", lambda *args, **kwargs: {"id": 42, "tags": ["test_user"]}
    )
    monkeypatch.setattr(pagamentos.gateway, "consultar_pagamentos", lambda pagamento: [dados])
    caminho = f"/pagamentos/{retorno.json()['id']}/consultar"
    assert cliente.post(caminho, headers=cabecalho(ids["tutor"])).status_code == 409
    dados["transaction_amount"] = 65
    assert cliente.post(caminho, headers=cabecalho(ids["tutor"])).json()["status"] == "APROVADO"
    monkeypatch.setattr(configuracoes, "mercado_pago_webhook_segredo", "segredo")
    assert (
        cliente.post(
            "/pagamentos/webhook?data.id=123&type=payment",
            headers={"x-signature": "ts=1,v1=incorreto", "x-request-id": "teste"},
        ).status_code
        == 401
    )


def test_servico_com_historico_inativa_e_pet_preserva(ambiente):
    cliente, _, ids = ambiente
    criar(cliente, ids)
    assert (
        cliente.delete(
            f"/servicos/{ids['servico']}", headers=cabecalho(ids["prestador"])
        ).status_code
        == 200
    )
    assert cliente.get("/servicos").json() == []
    assert cliente.delete(f"/pets/{ids['pet']}", headers=cabecalho(ids["tutor"])).status_code == 409
