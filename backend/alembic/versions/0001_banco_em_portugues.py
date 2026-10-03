"""Cria o esquema em português ou migra o esquema legado em inglês sem apagar dados.

Revision ID: 0001_banco_em_portugues
Revises: None
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect
from sqlalchemy.dialects import postgresql

revision: str = "0001_banco_em_portugues"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _tabelas() -> set[str]:
    return set(inspect(op.get_bind()).get_table_names())


def _colunas(tabela: str) -> set[str]:
    return {c["name"] for c in inspect(op.get_bind()).get_columns(tabela)}


def _renomear_coluna(tabela: str, antiga: str, nova: str) -> None:
    if antiga in _colunas(tabela) and nova not in _colunas(tabela):
        op.alter_column(tabela, antiga, new_column_name=nova)


def _migrar_legado() -> None:
    tabelas = _tabelas()

    for antiga, nova in [
        ("users", "usuarios"),
        ("establishments", "estabelecimentos"),
        ("services", "servicos"),
        ("appointments", "agendamentos"),
    ]:
        if antiga in tabelas and nova not in tabelas:
            op.rename_table(antiga, nova)
            tabelas.remove(antiga)
            tabelas.add(nova)

    mapeamentos = {
        "usuarios": {
            "name": "nome",
            "password_hash": "senha_hash",
            "role": "tipo",
            "document": "documento",
            "active": "ativo",
            "created_at": "criado_em",
        },
        "estabelecimentos": {
            "provider_id": "prestador_id",
            "trade_name": "nome_fantasia",
            "description": "descricao",
            "phone": "telefone",
            "address": "endereco",
            "city": "cidade",
            "state": "estado",
        },
        "pets": {
            "name": "nome",
            "species": "especie",
            "breed": "raca",
            "birth_date": "data_nascimento",
            "weight": "peso",
            "allergies": "alergias",
            "medical_notes": "observacoes_medicas",
        },
        "servicos": {
            "establishment_id": "estabelecimento_id",
            "name": "nome",
            "description": "descricao",
            "price": "preco",
            "duration_minutes": "duracao_minutos",
            "active": "ativo",
        },
        "agendamentos": {
            "service_id": "servico_id",
            "starts_at": "inicio_em",
            "ends_at": "fim_em",
            "notes": "observacoes",
            "created_at": "criado_em",
        },
    }

    for tabela, colunas in mapeamentos.items():
        if tabela in _tabelas():
            for antiga, nova in colunas.items():
                _renomear_coluna(tabela, antiga, nova)

    # Renomeia também os tipos ENUM criados pelo PostgreSQL na versão anterior.
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM pg_type WHERE typname = 'userrole')
               AND NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'tipo_usuario') THEN
                ALTER TYPE userrole RENAME TO tipo_usuario;
            END IF;
            IF EXISTS (SELECT 1 FROM pg_type WHERE typname = 'appointmentstatus')
               AND NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'status_agendamento') THEN
                ALTER TYPE appointmentstatus RENAME TO status_agendamento;
            END IF;
        END $$;
        """
    )


def _criar_novo() -> None:
    tipo_usuario = postgresql.ENUM("TUTOR", "PRESTADOR", name="tipo_usuario", create_type=False)
    status_agendamento = postgresql.ENUM(
        "PENDENTE",
        "CONFIRMADO",
        "EM_ANDAMENTO",
        "AGUARDANDO_RETIRADA",
        "CONCLUIDO",
        "CANCELADO",
        name="status_agendamento",
        create_type=False,
    )

    tipo_usuario.create(op.get_bind(), checkfirst=True)
    status_agendamento.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "usuarios",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nome", sa.String(120), nullable=False),
        sa.Column("email", sa.String(180), nullable=False),
        sa.Column("senha_hash", sa.String(255), nullable=False),
        sa.Column("tipo", tipo_usuario, nullable=False),
        sa.Column("documento", sa.String(18), nullable=False),
        sa.Column("ativo", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "criado_em", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.UniqueConstraint("email", name="uq_usuarios_email"),
        sa.UniqueConstraint("documento", name="uq_usuarios_documento"),
    )
    op.create_index("ix_usuarios_email", "usuarios", ["email"], unique=False)
    op.create_index("ix_usuarios_documento", "usuarios", ["documento"], unique=False)

    op.create_table(
        "estabelecimentos",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("prestador_id", sa.Integer(), nullable=False),
        sa.Column("nome_fantasia", sa.String(150), nullable=False),
        sa.Column("descricao", sa.Text()),
        sa.Column("telefone", sa.String(20)),
        sa.Column("cep", sa.String(9)),
        sa.Column("endereco", sa.String(220)),
        sa.Column("cidade", sa.String(100)),
        sa.Column("estado", sa.String(2)),
        sa.Column("latitude", sa.String(30)),
        sa.Column("longitude", sa.String(30)),
        sa.ForeignKeyConstraint(["prestador_id"], ["usuarios.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("prestador_id", name="uq_estabelecimentos_prestador_id"),
    )

    op.create_table(
        "pets",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tutor_id", sa.Integer(), nullable=False),
        sa.Column("nome", sa.String(100), nullable=False),
        sa.Column("especie", sa.String(60), nullable=False),
        sa.Column("raca", sa.String(100)),
        sa.Column("data_nascimento", sa.DateTime(timezone=True)),
        sa.Column("peso", sa.Numeric(7, 2)),
        sa.Column("alergias", sa.Text()),
        sa.Column("observacoes_medicas", sa.Text()),
        sa.ForeignKeyConstraint(["tutor_id"], ["usuarios.id"], ondelete="CASCADE"),
    )

    op.create_table(
        "servicos",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("estabelecimento_id", sa.Integer(), nullable=False),
        sa.Column("nome", sa.String(120), nullable=False),
        sa.Column("descricao", sa.Text()),
        sa.Column("preco", sa.Numeric(10, 2), nullable=False),
        sa.Column("duracao_minutos", sa.Integer(), nullable=False),
        sa.Column("ativo", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.ForeignKeyConstraint(
            ["estabelecimento_id"], ["estabelecimentos.id"], ondelete="CASCADE"
        ),
    )

    op.create_table(
        "agendamentos",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tutor_id", sa.Integer(), nullable=False),
        sa.Column("pet_id", sa.Integer(), nullable=False),
        sa.Column("servico_id", sa.Integer(), nullable=False),
        sa.Column("inicio_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("fim_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", status_agendamento, nullable=False, server_default="PENDENTE"),
        sa.Column("observacoes", sa.Text()),
        sa.Column(
            "criado_em", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.ForeignKeyConstraint(["tutor_id"], ["usuarios.id"]),
        sa.ForeignKeyConstraint(["pet_id"], ["pets.id"]),
        sa.ForeignKeyConstraint(["servico_id"], ["servicos.id"]),
    )


def upgrade() -> None:
    tabelas = _tabelas()
    if {"users", "establishments", "services", "appointments"} & tabelas:
        _migrar_legado()
    elif "usuarios" not in tabelas:
        _criar_novo()


def downgrade() -> None:
    # O downgrade preserva a segurança dos dados: não apaga automaticamente um banco real.
    # Para ambientes descartáveis, recrie o volume do PostgreSQL se quiser voltar ao esquema antigo.
    pass
