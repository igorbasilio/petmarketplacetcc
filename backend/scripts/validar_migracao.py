"""Verifica preservação de registros em banco descartável da primeira entrega."""

import os

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

url = os.environ["DATABASE_URL"]
assert "validacao" in (make_url(url).database or ""), (
    "Este script é exclusivo para um banco de validação."
)
engine = create_engine(url)
with engine.begin() as banco:
    banco.execute(
        text("""
        INSERT INTO usuarios (nome,email,senha_hash,tipo,documento)
        VALUES ('Histórico Tutor','historico-tutor@teste.com','hash','TUTOR','52998224725'),
               ('Histórico Prestador','historico-prestador@teste.com','hash','PRESTADOR','11222333000181');
        INSERT INTO estabelecimentos (prestador_id,nome_fantasia,cep,endereco,cidade,estado,latitude,longitude)
        SELECT id,'Histórico Loja','72000-000','Rua antiga','Brasília','DF','-15.8','-47.9'
        FROM usuarios WHERE email='historico-prestador@teste.com';
        INSERT INTO pets (tutor_id,nome,especie,alergias)
        SELECT id,'Pet histórico','Cachorro','Alergia histórica' FROM usuarios WHERE email='historico-tutor@teste.com';
        INSERT INTO servicos (estabelecimento_id,nome,preco,duracao_minutos)
        SELECT id,'Serviço histórico',65,60 FROM estabelecimentos WHERE nome_fantasia='Histórico Loja';
        INSERT INTO agendamentos (tutor_id,pet_id,servico_id,inicio_em,fim_em,status)
        SELECT p.tutor_id,p.id,s.id,now()+interval '2 days',now()+interval '2 days 1 hour','PENDENTE'
        FROM pets p CROSS JOIN servicos s;
    """)
    )
print("Registros legados preparados.")
