import hashlib
import hmac
import time
from datetime import timedelta
from decimal import Decimal

from conftest import cabecalho
from fastapi import HTTPException
from test_fluxos import criar

from app.config import configuracoes
from app.integracoes import geocodificacao
from app.modelos import (
    Endereco,
    Estabelecimento,
    Notificacao,
    PrestadorServico,
    RecuperacaoSenha,
    Servico,
    SolicitacaoUrgencia,
    TipoUsuario,
    Usuario,
    agora_utc,
)
from app.servicos import autenticacao, pagamentos


def dados_urgencia(ids, chave="operacao-urgencia-001"):
    return dict(
        pet_id=ids["pet"],
        descricao="Preciso de um atendimento para meu pet.",
        telefone_contato="61999999999",
        latitude=-15.83,
        longitude=-48.05,
        raio_km=20,
        chave_operacao=chave,
    )


def preparar_regiao(sessoes, ids):
    with sessoes() as b:
        loja = b.get(Estabelecimento, ids["estabelecimento"])
        loja.endereco_detalhado = Endereco(latitude=Decimal("-15.83"), longitude=Decimal("-48.05"))
        segunda = Estabelecimento(prestador_id=ids["prestador"], nome_fantasia="Outra unidade")
        segunda.endereco_detalhado = Endereco(
            latitude=Decimal("-15.84"), longitude=Decimal("-48.05")
        )
        distante = Usuario(
            nome="Prestador distante",
            email="distante@teste.com",
            documento="12345678909",
            tipo=TipoUsuario.PRESTADOR,
            senha_hash="hash",
        )
        b.add_all([segunda, distante])
        b.flush()
        b.add(PrestadorServico(usuario_id=distante.id))
        b.flush()
        longe = Estabelecimento(prestador_id=distante.id, nome_fantasia="Loja distante")
        longe.endereco_detalhado = Endereco(latitude=0, longitude=0)
        b.add(longe)
        b.commit()
        return distante.id


def test_urgencia_regional_idempotente_privada_e_encerramento(ambiente):
    c, s, ids = ambiente
    distante = preparar_regiao(s, ids)
    dados = dados_urgencia(ids)
    for _ in range(2):
        r = c.post("/urgencias", json=dados, headers=cabecalho(ids["tutor"]))
        assert r.status_code == 201, r.text
        assert r.json()["prestadores_notificados"] == 1
    identificador = r.json()["id"]
    assert len(c.get("/urgencias", headers=cabecalho(ids["prestador"])).json()) == 1
    assert c.get("/urgencias", headers=cabecalho(distante)).json() == []
    assert c.get("/urgencias", headers=cabecalho(ids["outro"])).json() == []
    with s() as b:
        assert b.query(SolicitacaoUrgencia).count() == 1
        assert b.query(Notificacao).filter(Notificacao.tipo == "URGENCIA").count() == 1
    assert (
        c.post(
            "/urgencias",
            json={**dados, "descricao": "Outra descrição da ocorrência."},
            headers=cabecalho(ids["tutor"]),
        ).status_code
        == 409
    )
    assert (
        c.post(
            "/urgencias",
            json={**dados, "chave_operacao": "operacao-diferente"},
            headers=cabecalho(ids["tutor"]),
        ).status_code
        == 409
    )
    assert (
        c.patch(f"/urgencias/{identificador}/encerrar", headers=cabecalho(ids["outro"])).status_code
        == 404
    )
    assert (
        c.patch(f"/urgencias/{identificador}/encerrar", headers=cabecalho(ids["tutor"])).json()[
            "status"
        ]
        == "ENCERRADA"
    )
    assert c.get("/urgencias", headers=cabecalho(ids["prestador"])).json() == []
    assert (
        c.post(
            "/urgencias",
            json={**dados, "chave_operacao": "nova-solicitacao"},
            headers=cabecalho(ids["tutor"]),
        ).status_code
        == 201
    )


def test_urgencia_rejeita_pet_alheio_perfil_e_expiracao(ambiente):
    c, s, ids = ambiente
    preparar_regiao(s, ids)
    dados = dados_urgencia(ids)
    assert c.post("/urgencias", json=dados, headers=cabecalho(ids["outro"])).status_code == 404
    assert c.post("/urgencias", json=dados, headers=cabecalho(ids["prestador"])).status_code == 403
    assert (
        c.post(
            "/urgencias", json={**dados, "latitude": 91}, headers=cabecalho(ids["tutor"])
        ).status_code
        == 422
    )
    r = c.post("/urgencias", json=dados, headers=cabecalho(ids["tutor"]))
    assert r.status_code == 201, r.text
    with s() as b:
        item = b.get(SolicitacaoUrgencia, r.json()["id"])
        item.expira_em = agora_utc() - timedelta(minutes=1)
        b.commit()
    assert c.get("/urgencias", headers=cabecalho(ids["tutor"])).json()[0]["status"] == "EXPIRADA"
    assert c.get("/urgencias", headers=cabecalho(ids["prestador"])).json() == []
    assert c.delete(f"/pets/{ids['pet']}", headers=cabecalho(ids["tutor"])).status_code == 409


def test_notificacoes_resumo_conta_todas_e_apenas_do_usuario(ambiente):
    c, s, ids = ambiente
    with s() as b:
        b.add_all(
            [
                Notificacao(
                    usuario_id=ids["tutor"], tipo="TESTE", titulo="Evento", mensagem="Mensagem"
                )
                for _ in range(205)
            ]
        )
        b.add(
            Notificacao(
                usuario_id=ids["outro"], tipo="TESTE", titulo="Outra conta", mensagem="Privada"
            )
        )
        b.commit()
    h = cabecalho(ids["tutor"])
    resumo = c.get("/notificacoes/resumo", headers=h)
    assert resumo.status_code == 200, resumo.text
    assert resumo.json()["nao_lidas"] == 205
    assert c.patch(f"/notificacoes/{resumo.json()['ultima_id']}/lida", headers=h).status_code == 200
    assert c.get("/notificacoes/resumo", headers=h).json()["nao_lidas"] == 204
    assert (
        c.get("/notificacoes/resumo", headers=cabecalho(ids["prestador"])).json()["nao_lidas"] == 0
    )


def test_geocodificacao_cep_cache_e_endereco(ambiente, monkeypatch):
    c, _, ids = ambiente
    geocodificacao._cache.clear()
    chamadas = []

    def consultar(url, parametros=None):
        chamadas.append(url)
        if "brasilapi" in url:
            return {
                "street": "Praça da Sé",
                "city": "São Paulo",
                "state": "SP",
                "location": {"coordinates": {"latitude": "-23.55", "longitude": "-46.63"}},
            }
        return {
            "features": [
                {
                    "properties": {"countrycode": "BR", "name": "Rua de teste", "city": "Brasília"},
                    "geometry": {"coordinates": [-48.05, -15.83]},
                }
            ]
        }

    monkeypatch.setattr(geocodificacao, "requisitar", consultar)
    h = cabecalho(ids["tutor"])
    for _ in range(2):
        r = c.get("/localizacao", params={"consulta": "01001-000"}, headers=h)
        assert r.status_code == 200, r.text
        assert r.json()[0]["latitude"] == -23.55
    assert len(chamadas) == 1
    r = c.get("/localizacao", params={"consulta": "Rua de teste Brasília"}, headers=h)
    assert r.json()[0]["longitude"] == -48.05
    assert c.get("/localizacao", params={"consulta": "Brasília"}).status_code == 401
    geocodificacao._cache.clear()


def test_falha_geocodificacao_nao_inventa_coordenadas(ambiente, monkeypatch):
    c, _, ids = ambiente
    geocodificacao._cache.clear()
    monkeypatch.setattr(geocodificacao, "requisitar", lambda *args: {"features": []})
    assert (
        c.get(
            "/localizacao",
            params={"consulta": "Endereço inexistente"},
            headers=cabecalho(ids["tutor"]),
        ).status_code
        == 404
    )
    assert c.get("/servicos", params={"preco_minimo": 80, "preco_maximo": 10}).status_code == 422


def test_recuperacao_falha_smtp_nao_revela_conta_ou_invalida_token(ambiente, monkeypatch):
    c, s, ids = ambiente
    monkeypatch.setattr(configuracoes, "smtp_host", "smtp-teste")

    def falhar(*args):
        raise HTTPException(503, "Falha no envio")

    monkeypatch.setattr(autenticacao, "enviar_recuperacao", falhar)
    existente = c.post("/autenticacao/recuperar-senha", json={"email": "tutor@teste.com"})
    inexistente = c.post("/autenticacao/recuperar-senha", json={"email": "naoexiste@teste.com"})
    assert existente.status_code == inexistente.status_code == 200
    assert existente.json() == inexistente.json()
    with s() as b:
        assert b.query(RecuperacaoSenha).count() == 0


def test_webhook_assinado_confirma_pagamento_sem_confiar_no_navegador(ambiente, monkeypatch):
    c, s, ids = ambiente
    ag = criar(c, ids)
    from app.modelos import Pagamento

    with s() as b:
        p = Pagamento(agendamento_id=ag["id"], valor=65, metodo="CHECKOUT", status="PENDENTE")
        b.add(p)
        b.commit()
        pid = p.id
    monkeypatch.setattr(configuracoes, "mercado_pago_webhook_segredo", "segredo-teste")
    monkeypatch.setattr(pagamentos.gateway, "validar_ambiente", lambda dados: None)
    monkeypatch.setattr(
        pagamentos.gateway,
        "consultar_pagamento",
        lambda id: {
            "id": 123,
            "status": "approved",
            "external_reference": f"pet-pagamento-{pid}",
            "transaction_amount": 65,
            "currency_id": "BRL",
        },
    )
    ts = str(int(time.time()))
    manifesto = f"id:123;request-id:req-teste;ts:{ts};"
    assinatura = hmac.new(b"segredo-teste", manifesto.encode(), hashlib.sha256).hexdigest()
    r = c.post(
        "/pagamentos/webhook?data.id=123&type=payment",
        headers={"x-request-id": "req-teste", "x-signature": f"ts={ts},v1={assinatura}"},
    )
    assert r.status_code == 200, r.text
    with s() as b:
        assert b.get(Pagamento, pid).status == "APROVADO"


def test_marcar_todas_notificacoes_preserva_outras_contas(ambiente):
    c, sessoes, ids = ambiente
    with sessoes() as b:
        b.add_all(
            [
                Notificacao(usuario_id=uid, tipo="TESTE", titulo="Evento", mensagem="Mensagem")
                for uid in (ids["tutor"], ids["outro"])
            ]
        )
        b.commit()
    h = cabecalho(ids["tutor"])
    assert c.patch("/notificacoes/lidas", headers=h).json()["quantidade"] == 1
    assert c.patch("/notificacoes/lidas", headers=h).json()["quantidade"] == 0
    assert c.get("/notificacoes/resumo", headers=h).json()["nao_lidas"] == 0
    assert c.get("/notificacoes/resumo", headers=cabecalho(ids["outro"])).json()["nao_lidas"] == 1


def test_categorias_listadas_sem_repeticao_somente_catalogo_ativo(ambiente):
    c, sessoes, ids = ambiente
    assert c.get("/servicos/categorias").json() == ["Outros"]
    with sessoes() as b:
        b.get(Servico, ids["servico"]).categoria = "Banho e tosa"
        loja_inativa = Estabelecimento(
            prestador_id=ids["prestador"], nome_fantasia="Unidade inativa", ativo=False
        )
        b.add(loja_inativa)
        b.flush()
        for categoria, ativo, estabelecimento in [
            ("Banho e tosa", True, ids["estabelecimento"]),
            ("Adestramento", True, ids["estabelecimento"]),
            ("Serviço inativo", False, ids["estabelecimento"]),
            ("Loja inativa", True, loja_inativa.id),
            ("   ", True, ids["estabelecimento"]),
        ]:
            b.add(
                Servico(
                    estabelecimento_id=estabelecimento,
                    nome="Serviço de teste",
                    categoria=categoria,
                    preco=50,
                    duracao_minutos=30,
                    ativo=ativo,
                )
            )
        b.commit()
    resposta = c.get("/servicos/categorias")
    assert resposta.status_code == 200
    assert resposta.json() == ["Adestramento", "Banho e tosa"]
    filtrados = c.get("/servicos", params={"categoria": "Adestramento"}).json()
    assert len(filtrados) == 1
    assert filtrados[0]["categoria"] == "Adestramento"
    with sessoes() as b:
        b.query(Servico).update({Servico.ativo: False})
        b.commit()
    assert c.get("/servicos/categorias").json() == []
