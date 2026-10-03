"""Dados demonstrativos locais; execução explícita: python -m app.seed."""

from datetime import time

from sqlalchemy import select

from app.banco_dados import SessaoLocal
from app.modelos import (
    AgendaDisponibilidade,
    Endereco,
    Estabelecimento,
    Pet,
    PrestadorServico,
    Servico,
    TipoUsuario,
    Tutor,
    Usuario,
)
from app.nucleo.seguranca import gerar_hash_senha


def executar_seed():
    with SessaoLocal() as banco:
        tutor = banco.scalar(select(Usuario).where(Usuario.email == "tutor@demo.com"))
        prestador = banco.scalar(select(Usuario).where(Usuario.email == "prestador@demo.com"))
        if not tutor:
            tutor = Usuario(
                nome="Tutor Demo",
                email="tutor@demo.com",
                senha_hash=gerar_hash_senha("12345678"),
                tipo=TipoUsuario.TUTOR,
                documento="52998224725",
            )
            banco.add(tutor)
            banco.flush()
            banco.add(Tutor(usuario_id=tutor.id, cpf=tutor.documento))
        if not prestador:
            prestador = Usuario(
                nome="Prestador Demo",
                email="prestador@demo.com",
                senha_hash=gerar_hash_senha("12345678"),
                tipo=TipoUsuario.PRESTADOR,
                documento="11222333000181",
            )
            banco.add(prestador)
            banco.flush()
            banco.add(
                PrestadorServico(
                    usuario_id=prestador.id,
                    tipo_documento="CNPJ",
                    numero_documento=prestador.documento,
                )
            )
        loja = banco.scalar(
            select(Estabelecimento).where(Estabelecimento.prestador_id == prestador.id)
        )
        if not loja:
            loja = Estabelecimento(
                prestador_id=prestador.id,
                nome_fantasia="Pet Feliz",
                telefone="61999999999",
                descricao="Estabelecimento demonstrativo.",
                tipo_estabelecimento="Pet shop",
                cep="72000000",
                endereco="Rua demonstrativa",
                cidade="Brasília",
                estado="DF",
                latitude="-15.83",
                longitude="-48.05",
            )
            loja.endereco_detalhado = Endereco(
                cep="72000000",
                logradouro="Rua demonstrativa",
                numero="100",
                bairro="Taguatinga",
                cidade="Brasília",
                uf="DF",
                latitude=-15.83,
                longitude=-48.05,
            )
            banco.add(loja)
            banco.flush()
        if not loja.horarios:
            loja.horarios = [
                AgendaDisponibilidade(
                    dia_semana=dia, hora_inicio=time(8), hora_fim=time(18), ativo=True
                )
                for dia in range(7)
            ]
        if not banco.scalar(select(Pet.id).where(Pet.tutor_id == tutor.id)):
            banco.add(
                Pet(
                    tutor_id=tutor.id,
                    nome="Thor",
                    especie="Cachorro",
                    raca="Golden Retriever",
                    peso=28.5,
                )
            )
        if not loja.servicos:
            loja.servicos = [
                Servico(
                    nome="Banho",
                    categoria="Banho e tosa",
                    descricao="Banho completo.",
                    preco=65,
                    duracao_minutos=60,
                ),
                Servico(
                    nome="Tosa",
                    categoria="Banho e tosa",
                    descricao="Tosa higiênica e acabamento.",
                    preco=85,
                    duracao_minutos=90,
                ),
            ]
        banco.commit()
    print(
        "Dados demonstrativos preparados. Contas novas usam a senha 12345678; senhas de contas existentes são preservadas."
    )


if __name__ == "__main__":
    executar_seed()
