
"""Consolida documento, endereço e alergias e valida novos endereços."""

import sqlalchemy as sa

from alembic import op

revision = "0005_dados_sem_duplicidade"
down_revision = "0004_perfis_e_nascimento"
branch_labels = None
depends_on = None


def _conferir_legado():
    divergencias = op.get_bind().scalar(sa.text("""
        SELECT EXISTS (
            SELECT 1 FROM tutores t JOIN usuarios u ON u.id = t.usuario_id
            WHERE t.cpf IS DISTINCT FROM u.documento
            UNION ALL
            SELECT 1 FROM prestadores_servico p JOIN usuarios u ON u.id = p.usuario_id
            WHERE p.numero_documento IS DISTINCT FROM u.documento
               OR p.tipo_documento IS DISTINCT FROM
                  CASE WHEN length(u.documento) = 11 THEN 'CPF' ELSE 'CNPJ' END
        )
    """))
    if divergencias:
        raise RuntimeError("Resolva os documentos divergentes antes de consolidar os perfis.")

    divergencias = op.get_bind().scalar(sa.text("""
        SELECT EXISTS (
            SELECT 1
            FROM estabelecimentos e LEFT JOIN enderecos d ON d.estabelecimento_id = e.id
            WHERE (
                e.cep IS NOT NULL AND d.cep IS NOT NULL
                AND replace(e.cep, '-', '') <> replace(d.cep, '-', '')
            ) OR (
                e.endereco IS NOT NULL AND d.logradouro IS NOT NULL
                AND d.logradouro <> e.endereco
                AND NOT (length(d.logradouro) = 180 AND d.logradouro = left(e.endereco, 180))
            ) OR (
                e.cidade IS NOT NULL AND d.cidade IS NOT NULL AND e.cidade <> d.cidade
            ) OR (
                e.estado IS NOT NULL AND d.uf IS NOT NULL AND e.estado <> d.uf
            ) OR (
                nullif(trim(e.latitude), '') IS NOT NULL
                AND CASE WHEN trim(e.latitude) ~ '^-?[0-9]+([.][0-9]+)?$' THEN
                    e.latitude::numeric NOT BETWEEN -90 AND 90
                    OR (d.latitude IS NOT NULL AND round(e.latitude::numeric, 6) <> d.latitude)
                    ELSE true END
            ) OR (
                nullif(trim(e.longitude), '') IS NOT NULL
                AND CASE WHEN trim(e.longitude) ~ '^-?[0-9]+([.][0-9]+)?$' THEN
                    e.longitude::numeric NOT BETWEEN -180 AND 180
                    OR (d.longitude IS NOT NULL AND round(e.longitude::numeric, 6) <> d.longitude)
                    ELSE true END
            )
        )
    """))
    if divergencias:
        raise RuntimeError("Resolva os endereços divergentes antes de remover as colunas legadas.")


def _consolidar_enderecos():
    op.alter_column("enderecos", "logradouro", existing_type=sa.String(180), type_=sa.String(220))
    op.execute("""
        INSERT INTO enderecos (estabelecimento_id, cep, logradouro, cidade, uf, latitude, longitude)
        SELECT id, nullif(replace(cep, '-', ''), ''), endereco, cidade, estado,
               nullif(trim(latitude), '')::numeric, nullif(trim(longitude), '')::numeric
        FROM estabelecimentos
        WHERE coalesce(cep, endereco, cidade, estado, latitude, longitude) IS NOT NULL
        ON CONFLICT (estabelecimento_id) DO UPDATE SET
            cep = coalesce(replace(enderecos.cep, '-', ''), excluded.cep),
            logradouro = CASE
                WHEN enderecos.logradouro IS NULL THEN excluded.logradouro
                WHEN length(enderecos.logradouro) = 180
                     AND enderecos.logradouro = left(excluded.logradouro, 180)
                    THEN excluded.logradouro
                ELSE enderecos.logradouro
            END,
            cidade = coalesce(enderecos.cidade, excluded.cidade),
            uf = coalesce(enderecos.uf, excluded.uf),
            latitude = coalesce(enderecos.latitude, excluded.latitude),
            longitude = coalesce(enderecos.longitude, excluded.longitude)
    """)
    op.execute("UPDATE enderecos SET cep = replace(cep, '-', '') WHERE cep LIKE '%-%'")


def upgrade():
    _conferir_legado()
    _consolidar_enderecos()
    op.execute("""
        INSERT INTO alergias_pet (pet_id, descricao)
        SELECT DISTINCT p.id, trim(legada)
        FROM pets p CROSS JOIN LATERAL regexp_split_to_table(p.alergias, ';') legado(legada)
        WHERE trim(legada) <> '' AND NOT EXISTS (
            SELECT 1 FROM alergias_pet a
            CROSS JOIN LATERAL regexp_split_to_table(a.descricao, ';') atual(alergia)
            WHERE a.pet_id = p.id AND trim(alergia) = trim(legada)
        )
    """)
    op.drop_column("pets", "alergias")
    op.drop_column("tutores", "cpf")
    op.drop_column("prestadores_servico", "tipo_documento")
    op.drop_column("prestadores_servico", "numero_documento")
    for campo in ("cep", "endereco", "cidade", "estado", "latitude", "longitude"):
        op.drop_column("estabelecimentos", campo)

    # Registros históricos incompletos continuam consultáveis e exigem complemento ao editar.
    op.execute("""
        ALTER TABLE estabelecimentos ADD CONSTRAINT ck_estabelecimento_telefone
        CHECK (coalesce(length(trim(telefone)), 0) > 0) NOT VALID
    """)
    op.execute("""
        ALTER TABLE enderecos ADD CONSTRAINT ck_endereco_campos_obrigatorios
        CHECK (
            coalesce(cep ~ '^[0-9]{8}$', false)
            AND coalesce(length(trim(logradouro)), 0) > 0
            AND coalesce(length(trim(numero)), 0) > 0
            AND coalesce(length(trim(bairro)), 0) > 0
            AND coalesce(length(trim(cidade)), 0) > 0
            AND coalesce(uf ~ '^[A-Z]{2}$', false)
        ) NOT VALID
    """)
    op.execute("""
        CREATE FUNCTION validar_endereco_novo_estabelecimento() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            IF EXISTS (SELECT 1 FROM estabelecimentos WHERE id = NEW.id)
            AND NOT EXISTS (SELECT 1 FROM enderecos WHERE estabelecimento_id = NEW.id) THEN
                RAISE EXCEPTION 'Informe o endereço completo do estabelecimento.'
                    USING ERRCODE = '23514';
            END IF;
            RETURN NULL;
        END;
        $$
    """)
    op.execute("""
        CREATE CONSTRAINT TRIGGER endereco_no_cadastro_estabelecimento
        AFTER INSERT ON estabelecimentos
        DEFERRABLE INITIALLY DEFERRED
        FOR EACH ROW EXECUTE FUNCTION validar_endereco_novo_estabelecimento()
    """)


def downgrade():
    raise RuntimeError("Restaure uma cópia anterior para recuperar as colunas legadas.")
