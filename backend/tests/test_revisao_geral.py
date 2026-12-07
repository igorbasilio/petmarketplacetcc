from datetime import timedelta

import jwt
from conftest import cabecalho

from app.config import configuracoes
from app.modelos import agora_utc


def test_rotas_exigem_sessao_e_respeitam_perfis(ambiente):
    cliente, _, ids = ambiente
    rotas = [
        ("/pets", "prestador"),
        ("/pagamentos", "prestador"),
        ("/estabelecimentos/meus", "tutor"),
        ("/servicos/meus", "tutor"),
        ("/indicadores?inicio=2026-11-01&fim=2026-11-03", "tutor"),
    ]
    for rota, perfil_proibido in rotas:
        assert cliente.get(rota).status_code == 401, rota
        assert cliente.get(rota, headers=cabecalho(ids[perfil_proibido])).status_code == 403, rota
    for rota in ["/agendamentos/meus", "/avaliacoes/minhas", "/notificacoes", "/urgencias"]:
        assert cliente.get(rota).status_code == 401, rota
    assert cliente.get("/servicos").status_code == 200
    assert cliente.get("/servicos/categorias").status_code == 200


def test_token_expirado_adulterado_e_limite_de_tentativas(ambiente):
    cliente, _, ids = ambiente
    token = jwt.encode(
        {"sub": str(ids["tutor"]), "ver": 1, "exp": agora_utc() - timedelta(seconds=1)},
        configuracoes.chave_secreta,
        algorithm="HS256",
    )
    for valor in [token, "token-adulterado"]:
        assert (
            cliente.get(
                "/autenticacao/eu", headers={"Authorization": "Bearer " + valor}
            ).status_code
            == 401
        )
    for _ in range(40):
        assert (
            cliente.post(
                "/autenticacao/login",
                json={"email": "inexistente@teste.com", "senha": "senha-incorreta"},
            ).status_code
            == 401
        )
    bloqueio = cliente.post(
        "/autenticacao/login",
        json={"email": "inexistente@teste.com", "senha": "senha-incorreta"},
    )
    assert bloqueio.status_code == 429
    assert int(bloqueio.headers["Retry-After"]) > 0


def test_filtros_e_indicadores_rejeitam_intervalos_invalidos(ambiente):
    cliente, _, ids = ambiente
    assert cliente.get("/servicos?preco_minimo=100&preco_maximo=10").status_code == 422
    assert cliente.get("/servicos?preco_minimo=-1").status_code == 422
    assert cliente.get("/servicos?nota_minima=6").status_code == 422
    assert cliente.get("/servicos?dia=data-invalida").status_code == 422
    for inicio, fim in [("2026-11-03", "2026-11-01"), ("2020-01-01", "2026-11-03")]:
        assert (
            cliente.get(
                "/indicadores",
                params={"inicio": inicio, "fim": fim},
                headers=cabecalho(ids["prestador"]),
            ).status_code
            == 422
        )
