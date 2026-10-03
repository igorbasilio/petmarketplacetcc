import os

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url

url = os.environ["DATABASE_URL"]
assert "validacao" in (make_url(url).database or "")
engine = create_engine(url)
with engine.connect() as banco:
    for tabela in (
        "usuarios",
        "pets",
        "estabelecimentos",
        "catalogo_servicos",
        "agendamentos",
        "tutores",
        "prestadores_servico",
        "enderecos",
        "alergias_pet",
    ):
        assert banco.scalar(text(f"SELECT count(*) FROM {tabela}")) > 0, tabela
    registro = banco.execute(
        text("SELECT valor_contratado, estabelecimento_id FROM agendamentos LIMIT 1")
    ).one()
    assert float(registro.valor_contratado) == 65
    assert registro.estabelecimento_id is not None
    assert "servicos" not in inspect(banco).get_table_names()
print("Migração preservou registros, vínculos e valor de referência.")
