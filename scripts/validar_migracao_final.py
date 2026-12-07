"""Executar com DATABASE_URL de validação já migrado até 0002 e contendo somente seed."""

import hashlib
import os
import subprocess
import sys

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url

url = os.environ["DATABASE_URL"]
assert "validacao" in (make_url(url).database or ""), "Use apenas um banco isolado de validação."
e = create_engine(url)
tabelas = sorted(t for t in inspect(e).get_table_names() if t != "alembic_version")


def assinatura():
    saida = {}
    with e.connect() as c:
        for tabela in tabelas:
            linhas = (
                c.execute(text(f'SELECT row_to_json(t)::text FROM "{tabela}" t ORDER BY 1'))
                .scalars()
                .all()
            )
            saida[tabela] = (len(linhas), hashlib.sha256("\n".join(linhas).encode()).hexdigest())
    return saida


antes = assinatura()
subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], check=True)
assert antes == assinatura(), "A atualização alterou os dados anteriores."
assert "solicitacoes_urgencia" in inspect(e).get_table_names()
print(
    f"Migração preservou integralmente as {len(tabelas)} tabelas anteriores do banco demonstrativo."
)
