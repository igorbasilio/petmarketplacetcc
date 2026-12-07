"""Teste opcional em banco isolado: TEST_DATABASE_URL=... pytest tests/test_concorrencia_postgresql.py"""

import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time, timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.banco_dados import Base
from app.esquemas.agendamento import CriarAgendamento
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
from app.nucleo.tempo import FUSO_LOCAL
from app.servicos.agendamentos import criar


@pytest.fixture
def postgres():
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("Banco PostgreSQL de testes não configurado.")
    assert "validacao" in (make_url(url).database or ""), (
        "Use exclusivamente um banco de validação."
    )
    schema = "teste_" + uuid4().hex
    administrativo = create_engine(url)
    with administrativo.begin() as conexao:
        conexao.execute(text(f"CREATE SCHEMA {schema}"))
    engine = create_engine(url, connect_args={"options": f"-csearch_path={schema}"})
    Base.metadata.create_all(engine)
    sessoes = sessionmaker(engine, expire_on_commit=False)
    with sessoes() as banco:
        tutor = Usuario(
            nome="Tutor",
            email="tutor@teste.com",
            documento="52998224725",
            tipo=TipoUsuario.TUTOR,
            senha_hash="hash",
        )
        prestador = Usuario(
            nome="Prestador",
            email="prestador@teste.com",
            documento="11222333000181",
            tipo=TipoUsuario.PRESTADOR,
            senha_hash="hash",
        )
        banco.add_all([tutor, prestador])
        banco.flush()
        banco.add(Tutor(usuario_id=tutor.id))
        banco.add(PrestadorServico(usuario_id=prestador.id))
        banco.flush()
        loja = Estabelecimento(prestador_id=prestador.id, nome_fantasia="Teste concorrente")
        banco.add(loja)
        banco.flush()
        banco.add_all(
            [
                AgendaDisponibilidade(
                    estabelecimento_id=loja.id,
                    dia_semana=dia,
                    hora_inicio=time(8),
                    hora_fim=time(18),
                )
                for dia in range(7)
            ]
        )
        pet = Pet(tutor_id=tutor.id, nome="Thor", especie="Cachorro")
        servico = Servico(estabelecimento_id=loja.id, nome="Banho", preco=65, duracao_minutos=60)
        banco.add_all([pet, servico])
        banco.commit()
        ids = tutor.id, pet.id, servico.id
    try:
        yield sessoes, ids
    finally:
        engine.dispose()
        with administrativo.begin() as conexao:
            conexao.execute(text(f"DROP SCHEMA {schema} CASCADE"))
        administrativo.dispose()


@pytest.mark.parametrize("mesma_chave", [False, True])
def test_reservas_simultaneas_serializadas(postgres, mesma_chave):
    sessoes, (tutor_id, pet_id, servico_id) = postgres
    barreira = Barrier(2)
    inicio = datetime.now(FUSO_LOCAL).replace(
        hour=10, minute=0, second=0, microsecond=0
    ) + timedelta(days=2)
    chave = str(uuid4())

    def solicitar(indice):
        with sessoes() as banco:
            usuario = banco.get(Usuario, tutor_id)
            dados = CriarAgendamento(
                pet_id=pet_id,
                servico_id=servico_id,
                inicio_em=inicio,
                chave_operacao=chave if mesma_chave else str(uuid4()),
            )
            barreira.wait(timeout=5)
            try:
                return 201, criar(banco, usuario, dados)["id"]
            except HTTPException as erro:
                banco.rollback()
                return erro.status_code, None

    with ThreadPoolExecutor(max_workers=2) as executor:
        resultados = list(executor.map(solicitar, (0, 1)))
    if mesma_chave:
        assert [status for status, _ in resultados] == [201, 201]
        assert resultados[0][1] == resultados[1][1]
    else:
        assert sorted(status for status, _ in resultados) == [201, 409]


@pytest.mark.parametrize("mesma_chave", [False, True])
def test_urgencias_simultaneas_nao_duplicam_pedido(postgres, mesma_chave):
    from app.esquemas.urgencia import CriarUrgencia
    from app.servicos.urgencias import criar as criar_urgencia

    sessoes, (tutor_id, pet_id, _) = postgres
    barreira = Barrier(2)
    chave = str(uuid4())

    def solicitar(indice):
        with sessoes() as banco:
            usuario = banco.get(Usuario, tutor_id)
            dados = CriarUrgencia(
                pet_id=pet_id,
                descricao="Solicitação concorrente de atendimento.",
                telefone_contato="61999999999",
                latitude=-15.83,
                longitude=-48.05,
                raio_km=20,
                chave_operacao=chave if mesma_chave else str(uuid4()),
            )
            barreira.wait(timeout=5)
            try:
                return 201, criar_urgencia(banco, usuario, dados)["id"]
            except HTTPException as erro:
                banco.rollback()
                return erro.status_code, None

    with ThreadPoolExecutor(max_workers=2) as executor:
        resultados = list(executor.map(solicitar, (0, 1)))
    if mesma_chave:
        assert [status for status, _ in resultados] == [201, 201]
        assert resultados[0][1] == resultados[1][1]
    else:
        assert sorted(status for status, _ in resultados) == [201, 409]
