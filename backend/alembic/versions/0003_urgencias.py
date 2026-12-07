"""Solicitações regionais de urgência sem alterar registros existentes."""

from alembic import op
import sqlalchemy as sa

revision = "0003_urgencias"
down_revision = "0002_escopo_completo"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "solicitacoes_urgencia",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("tutor_id", sa.Integer(), sa.ForeignKey("usuarios.id"), nullable=False),
        sa.Column("pet_id", sa.Integer(), sa.ForeignKey("pets.id"), nullable=False),
        sa.Column("descricao", sa.Text(), nullable=False),
        sa.Column("telefone_contato", sa.String(20), nullable=False),
        sa.Column("latitude", sa.Numeric(9, 6), nullable=False),
        sa.Column("longitude", sa.Numeric(9, 6), nullable=False),
        sa.Column("raio_km", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("chave_operacao", sa.String(64), nullable=False),
        sa.Column("criada_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expira_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("encerrada_em", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("tutor_id", "chave_operacao", name="uq_urgencia_operacao"),
        sa.CheckConstraint("status IN ('ABERTA', 'ENCERRADA')", name="ck_urgencia_status"),
        sa.CheckConstraint(
            "latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180",
            name="ck_urgencia_coordenadas",
        ),
        sa.CheckConstraint("raio_km > 0 AND raio_km <= 100", name="ck_urgencia_raio"),
    )
    op.create_index("ix_solicitacoes_urgencia_tutor_id", "solicitacoes_urgencia", ["tutor_id"])
    op.create_index("ix_solicitacoes_urgencia_pet_id", "solicitacoes_urgencia", ["pet_id"])


def downgrade():
    raise RuntimeError("Reversão destrutiva desabilitada; preserve o histórico de solicitações.")
