"""Amplia o escopo sem apagar registros da primeira entrega.

Revision ID: 0002_escopo_completo
Revises: 0001_banco_em_portugues
"""

from alembic import op
import sqlalchemy as sa

revision = "0002_escopo_completo"
down_revision = "0001_banco_em_portugues"
branch_labels = None
depends_on = None


def upgrade():
    for restricao in sa.inspect(op.get_bind()).get_unique_constraints("estabelecimentos"):
        if restricao["column_names"] == ["prestador_id"]:
            op.drop_constraint(restricao["name"], "estabelecimentos", type_="unique")
    op.rename_table("servicos", "catalogo_servicos")
    op.add_column("usuarios", sa.Column("telefone", sa.String(20)))
    op.add_column(
        "usuarios", sa.Column("versao_sessao", sa.Integer(), nullable=False, server_default="1")
    )
    op.add_column(
        "usuarios",
        sa.Column(
            "atualizado_em",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.add_column("estabelecimentos", sa.Column("razao_social", sa.String(180)))
    op.add_column("estabelecimentos", sa.Column("email_comercial", sa.String(180)))
    op.add_column(
        "estabelecimentos",
        sa.Column("tipo_estabelecimento", sa.String(80), nullable=False, server_default="Pet shop"),
    )
    op.add_column(
        "estabelecimentos",
        sa.Column("ativo", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.add_column(
        "estabelecimentos",
        sa.Column(
            "criado_em", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
    )
    op.add_column("pets", sa.Column("sexo", sa.String(20)))
    op.add_column(
        "pets", sa.Column("ativo", sa.Boolean(), nullable=False, server_default=sa.true())
    )
    op.add_column(
        "catalogo_servicos",
        sa.Column("categoria", sa.String(80), nullable=False, server_default="Outros"),
    )
    op.add_column(
        "agendamentos",
        sa.Column("estabelecimento_id", sa.Integer(), sa.ForeignKey("estabelecimentos.id")),
    )
    op.add_column("agendamentos", sa.Column("valor_contratado", sa.Numeric(10, 2)))
    op.add_column("agendamentos", sa.Column("chave_operacao", sa.String(64)))
    op.execute("""
        UPDATE agendamentos a SET estabelecimento_id=s.estabelecimento_id, valor_contratado=s.preco
        FROM catalogo_servicos s WHERE s.id=a.servico_id
    """)
    op.alter_column("agendamentos", "estabelecimento_id", nullable=False)
    op.alter_column("agendamentos", "valor_contratado", nullable=False)
    op.create_unique_constraint(
        "uq_agendamento_operacao", "agendamentos", ["tutor_id", "chave_operacao"]
    )
    # NOT VALID preserva dados históricos inconsistentes, mas protege novas gravações.
    for tabela, nome, condicao in (
        ("catalogo_servicos", "ck_servico_preco", "preco > 0"),
        ("catalogo_servicos", "ck_servico_duracao", "duracao_minutos > 0"),
        ("agendamentos", "ck_agendamento_intervalo", "fim_em > inicio_em"),
        ("agendamentos", "ck_agendamento_valor", "valor_contratado > 0"),
    ):
        op.execute(f"ALTER TABLE {tabela} ADD CONSTRAINT {nome} CHECK ({condicao}) NOT VALID")

    op.execute("""
        CREATE TABLE tutores (
            usuario_id INTEGER PRIMARY KEY REFERENCES usuarios(id),
            cpf VARCHAR(11) NOT NULL UNIQUE
        );
        CREATE TABLE prestadores_servico (
            usuario_id INTEGER PRIMARY KEY REFERENCES usuarios(id),
            tipo_documento VARCHAR(4) NOT NULL,
            numero_documento VARCHAR(14) NOT NULL UNIQUE
        );
        INSERT INTO tutores SELECT id, documento FROM usuarios WHERE tipo='TUTOR';
        INSERT INTO prestadores_servico SELECT id,
            CASE WHEN length(documento)=11 THEN 'CPF' ELSE 'CNPJ' END, documento
            FROM usuarios WHERE tipo='PRESTADOR';

        CREATE TABLE enderecos (
            id SERIAL PRIMARY KEY,
            estabelecimento_id INTEGER NOT NULL UNIQUE REFERENCES estabelecimentos(id) ON DELETE CASCADE,
            cep VARCHAR(8), logradouro VARCHAR(180), numero VARCHAR(20),
            complemento VARCHAR(100), bairro VARCHAR(100), cidade VARCHAR(100), uf VARCHAR(2),
            latitude NUMERIC(9,6), longitude NUMERIC(9,6)
        );
        INSERT INTO enderecos (estabelecimento_id, cep, logradouro, cidade, uf, latitude, longitude)
            SELECT id, replace(cep, '-', ''), left(endereco,180), cidade, estado,
            CASE WHEN latitude ~ '^-?[0-9]+(\\.[0-9]+)?$' AND length(latitude)<12
                THEN latitude::numeric ELSE NULL END,
            CASE WHEN longitude ~ '^-?[0-9]+(\\.[0-9]+)?$' AND length(longitude)<12
                THEN longitude::numeric ELSE NULL END
            FROM estabelecimentos;

        CREATE TABLE alergias_pet (
            id SERIAL PRIMARY KEY,
            pet_id INTEGER NOT NULL REFERENCES pets(id) ON DELETE CASCADE,
            descricao TEXT NOT NULL
        );
        INSERT INTO alergias_pet (pet_id, descricao)
            SELECT id, alergias FROM pets WHERE alergias IS NOT NULL AND trim(alergias)<>'';

        CREATE TABLE agenda_disponibilidade (
            id SERIAL PRIMARY KEY,
            estabelecimento_id INTEGER NOT NULL REFERENCES estabelecimentos(id) ON DELETE CASCADE,
            dia_semana INTEGER NOT NULL CHECK (dia_semana BETWEEN 0 AND 6),
            hora_inicio TIME NOT NULL, hora_fim TIME NOT NULL,
            ativo BOOLEAN NOT NULL DEFAULT true,
            CONSTRAINT ck_agenda_intervalo CHECK (hora_fim > hora_inicio)
        );
        CREATE TABLE bloqueios_agenda (
            id SERIAL PRIMARY KEY,
            estabelecimento_id INTEGER NOT NULL REFERENCES estabelecimentos(id) ON DELETE CASCADE,
            inicio_em TIMESTAMPTZ NOT NULL, fim_em TIMESTAMPTZ NOT NULL, motivo TEXT,
            CONSTRAINT ck_bloqueio_intervalo CHECK (fim_em > inicio_em)
        );
        CREATE TABLE pagamentos (
            id SERIAL PRIMARY KEY,
            agendamento_id INTEGER NOT NULL UNIQUE REFERENCES agendamentos(id),
            valor NUMERIC(10,2) NOT NULL, metodo VARCHAR(20) NOT NULL,
            status VARCHAR(30) NOT NULL DEFAULT 'PENDENTE',
            transacao_externa VARCHAR(150) UNIQUE, pago_em TIMESTAMPTZ,
            preferencia_id VARCHAR(150) UNIQUE, checkout_url VARCHAR(2000),
            tentativa_iniciada_em TIMESTAMPTZ
        );
        CREATE TABLE avaliacoes (
            id SERIAL PRIMARY KEY,
            agendamento_id INTEGER NOT NULL UNIQUE REFERENCES agendamentos(id),
            tutor_id INTEGER NOT NULL REFERENCES usuarios(id),
            estabelecimento_id INTEGER NOT NULL REFERENCES estabelecimentos(id),
            nota INTEGER NOT NULL CONSTRAINT ck_avaliacao_nota CHECK (nota BETWEEN 1 AND 5),
            comentario TEXT, criado_em TIMESTAMPTZ NOT NULL DEFAULT now()
        );
        CREATE TABLE notificacoes (
            id SERIAL PRIMARY KEY,
            usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
            tipo VARCHAR(40) NOT NULL, titulo VARCHAR(150) NOT NULL, mensagem TEXT NOT NULL,
            status VARCHAR(30) NOT NULL DEFAULT 'ENVIADA', chave_evento VARCHAR(100),
            criada_em TIMESTAMPTZ NOT NULL DEFAULT now(), enviada_em TIMESTAMPTZ, lida_em TIMESTAMPTZ,
            CONSTRAINT uq_notificacao_evento UNIQUE(usuario_id, chave_evento)
        );
        CREATE TABLE recuperacoes_senha (
            id SERIAL PRIMARY KEY,
            usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
            token_hash VARCHAR(255) NOT NULL UNIQUE, expira_em TIMESTAMPTZ NOT NULL,
            utilizada_em TIMESTAMPTZ, criada_em TIMESTAMPTZ NOT NULL DEFAULT now()
        );
    """)
    for tabela, colunas in {
        "estabelecimentos": ["prestador_id"],
        "pets": ["tutor_id"],
        "catalogo_servicos": ["estabelecimento_id"],
        "agendamentos": ["tutor_id", "pet_id", "servico_id", "estabelecimento_id", "inicio_em"],
        "agenda_disponibilidade": ["estabelecimento_id"],
        "bloqueios_agenda": ["estabelecimento_id"],
        "alergias_pet": ["pet_id"],
        "avaliacoes": ["estabelecimento_id"],
        "notificacoes": ["usuario_id"],
        "recuperacoes_senha": ["usuario_id"],
    }.items():
        indices = {indice["name"] for indice in sa.inspect(op.get_bind()).get_indexes(tabela)}
        for coluna in colunas:
            nome = f"ix_{tabela}_{coluna}"
            if nome not in indices:
                op.create_index(nome, tabela, [coluna])


def downgrade():
    raise RuntimeError(
        "Reversão destrutiva desabilitada. Restaure um backup para retornar à versão anterior."
    )
