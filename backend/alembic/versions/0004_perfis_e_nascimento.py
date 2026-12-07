"""Vincula os registros ao perfil correto e armazena o nascimento como data."""

import sqlalchemy as sa

from alembic import op

revision = "0004_perfis_e_nascimento"
down_revision = "0003_urgencias"
branch_labels = None
depends_on = None

VINCULOS = (
    ("pets", "tutor_id", "tutores", "CASCADE"),
    ("agendamentos", "tutor_id", "tutores", None),
    ("avaliacoes", "tutor_id", "tutores", None),
    ("solicitacoes_urgencia", "tutor_id", "tutores", None),
    ("estabelecimentos", "prestador_id", "prestadores_servico", "CASCADE"),
)


def _substituir_fk(tabela, coluna, destino, referencia, exclusao):
    anterior, = (
        fk for fk in sa.inspect(op.get_bind()).get_foreign_keys(tabela)
        if fk["constrained_columns"] == [coluna] and fk["referred_table"] == "usuarios"
    )
    op.drop_constraint(anterior["name"], tabela, type_="foreignkey")
    op.create_foreign_key(
        f"fk_{tabela}_{coluna}_{destino}", tabela, destino, [coluna], [referencia],
        ondelete=exclusao,
    )


def upgrade():
    op.execute("""
        INSERT INTO tutores (usuario_id, cpf)
        SELECT id, documento FROM usuarios WHERE tipo = 'TUTOR'
        ON CONFLICT (usuario_id) DO NOTHING
    """)
    op.execute("""
        INSERT INTO prestadores_servico (usuario_id, tipo_documento, numero_documento)
        SELECT id, CASE WHEN char_length(documento) = 11 THEN 'CPF' ELSE 'CNPJ' END, documento
        FROM usuarios WHERE tipo = 'PRESTADOR'
        ON CONFLICT (usuario_id) DO NOTHING
    """)
    for tabela, coluna, destino, exclusao in VINCULOS:
        _substituir_fk(tabela, coluna, destino, "usuario_id", exclusao)
    for perfil in ("tutores", "prestadores_servico"):
        _substituir_fk(perfil, "usuario_id", "usuarios", "id", "CASCADE")
    op.alter_column(
        "pets",
        "data_nascimento",
        existing_type=sa.DateTime(timezone=True),
        type_=sa.Date(),
        postgresql_using="(data_nascimento AT TIME ZONE 'America/Sao_Paulo')::date",
    )


def downgrade():
    raise RuntimeError("Restaure a cópia anterior para recuperar o componente de horário.")
