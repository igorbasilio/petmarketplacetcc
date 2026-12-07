"""Prepara exclusivamente o banco demonstrativo; não copia dados do banco principal."""

import psycopg
from sqlalchemy.engine import make_url

from app.config import configuracoes


def executar():
    url = make_url(configuracoes.url_banco)
    if url.database != "pet_marketplace_demonstracao":
        raise RuntimeError("Este preparador aceita apenas pet_marketplace_demonstracao.")
    administrativo = url.set(drivername="postgresql", database="postgres").render_as_string(
        hide_password=False
    )
    with psycopg.connect(administrativo, autocommit=True) as conexao:
        existe = conexao.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (url.database,)
        ).fetchone()
        if not existe:
            conexao.execute("CREATE DATABASE pet_marketplace_demonstracao")
    print("Banco de demonstração separado preparado.")


if __name__ == "__main__":
    executar()
