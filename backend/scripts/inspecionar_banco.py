"""Inspeção somente de estrutura e contagem; nunca exibe dados pessoais."""

from sqlalchemy import inspect, text

from app.banco_dados import motor

with motor.connect() as banco:
    tabelas = inspect(banco).get_table_names()
    for tabela in sorted(tabelas):
        if tabela.isidentifier():
            print(tabela, banco.scalar(text(f'SELECT count(*) FROM "{tabela}"')))
