from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.banco_dados import obter_banco
from app.config import configuracoes
from app.rotas import (
    agendamentos,
    autenticacao,
    avaliacoes,
    estabelecimentos,
    indicadores,
    localizacao,
    notificacoes,
    pagamentos,
    pets,
    servicos,
    urgencias,
)

app = FastAPI(
    title=configuracoes.nome_aplicacao,
    version="1.0.0",
    description="Marketplace pet: gestão, disponibilidade e atendimento.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[configuracoes.url_frontend],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
for modulo in (
    autenticacao,
    estabelecimentos,
    pets,
    servicos,
    localizacao,
    urgencias,
    agendamentos,
    avaliacoes,
    notificacoes,
    indicadores,
    pagamentos,
):
    app.include_router(modulo.roteador)


@app.exception_handler(IntegrityError)
async def conflito_integridade(requisicao, erro):
    return JSONResponse(
        status_code=409,
        content={
            "detail": "A operação conflita com um registro existente. Atualize a lista antes de tentar novamente."
        },
    )


@app.get("/saude", tags=["Sistema"])
def saude(banco: Session = Depends(obter_banco)):
    try:
        banco.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return JSONResponse(status_code=503, content={"status": "indisponivel"})
    return {"status": "ok", "aplicacao": configuracoes.nome_aplicacao}
