import os

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ["SECRET_KEY"] = "chave-de-testes-isolados-com-mais-de-32-caracteres"

from datetime import time

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.banco_dados import Base, obter_banco
from app.main import app
from app.modelos import (
    AgendaDisponibilidade,
    Estabelecimento,
    Pet,
    PrestadorServico,
    Servico,
    TipoUsuario,
    Tutor,
    Usuario,
)
from app.nucleo.seguranca import criar_token_acesso, gerar_hash_senha


@pytest.fixture
def ambiente():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )

    @event.listens_for(engine, "connect")
    def chaves_estrangeiras(conexao, registro):
        conexao.execute("PRAGMA foreign_keys=ON")

    Base.metadata.create_all(engine)
    sessoes = sessionmaker(engine, expire_on_commit=False)
    with sessoes() as banco:
        tutor = Usuario(
            nome="Tutor",
            email="tutor@teste.com",
            documento="52998224725",
            tipo=TipoUsuario.TUTOR,
            senha_hash=gerar_hash_senha("12345678"),
        )
        outro = Usuario(
            nome="Outro tutor",
            email="outro@teste.com",
            documento="11144477735",
            tipo=TipoUsuario.TUTOR,
            senha_hash=gerar_hash_senha("12345678"),
        )
        prestador = Usuario(
            nome="Prestador",
            email="prestador@teste.com",
            documento="11222333000181",
            tipo=TipoUsuario.PRESTADOR,
            senha_hash=gerar_hash_senha("12345678"),
        )
        banco.add_all([tutor, outro, prestador])
        banco.flush()
        banco.add_all(
            [
                Tutor(usuario_id=tutor.id, cpf=tutor.documento),
                Tutor(usuario_id=outro.id, cpf=outro.documento),
                PrestadorServico(
                    usuario_id=prestador.id,
                    tipo_documento="CNPJ",
                    numero_documento=prestador.documento,
                ),
            ]
        )
        estabelecimento = Estabelecimento(prestador_id=prestador.id, nome_fantasia="Pet Teste")
        banco.add(estabelecimento)
        banco.flush()
        banco.add_all(
            [
                AgendaDisponibilidade(
                    estabelecimento_id=estabelecimento.id,
                    dia_semana=dia,
                    hora_inicio=time(8),
                    hora_fim=time(18),
                )
                for dia in range(7)
            ]
        )
        pet = Pet(tutor_id=tutor.id, nome="Thor", especie="Cachorro")
        servico = Servico(
            estabelecimento_id=estabelecimento.id, nome="Banho", preco=65, duracao_minutos=60
        )
        banco.add_all([pet, servico])
        banco.commit()
        ids = {
            "tutor": tutor.id,
            "outro": outro.id,
            "prestador": prestador.id,
            "pet": pet.id,
            "servico": servico.id,
            "estabelecimento": estabelecimento.id,
        }

    def obter_teste():
        with sessoes() as banco:
            yield banco

    app.dependency_overrides[obter_banco] = obter_teste
    with TestClient(app) as cliente:
        yield cliente, sessoes, ids
    app.dependency_overrides.clear()
    engine.dispose()


def cabecalho(identificador, versao=1):
    return {"Authorization": "Bearer " + criar_token_acesso(identificador, versao)}


@pytest.fixture(autouse=True)
def limpar_limitador():
    from app.nucleo.limitador import _lock, _registros

    with _lock:
        _registros.clear()
    yield
