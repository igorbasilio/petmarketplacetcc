from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.banco_dados import obter_banco
from app.esquemas.pagamento import CriarCheckout, RespostaPagamento
from app.integracoes.mercado_pago import validar_assinatura
from app.modelos import TipoUsuario
from app.nucleo.dependencias import exigir_tipo
from app.servicos import pagamentos

roteador = APIRouter(prefix="/pagamentos", tags=["Pagamentos"])
tutor = exigir_tipo(TipoUsuario.TUTOR)


@roteador.get("", response_model=list[RespostaPagamento])
def listar(banco: Session = Depends(obter_banco), usuario=Depends(tutor)):
    return pagamentos.listar(banco, usuario)


@roteador.post("/checkout", response_model=RespostaPagamento)
def checkout(dados: CriarCheckout, banco: Session = Depends(obter_banco), usuario=Depends(tutor)):
    return pagamentos.criar_checkout(banco, usuario, dados.agendamento_id)


@roteador.post("/{identificador}/consultar", response_model=RespostaPagamento)
def consultar(identificador: int, banco: Session = Depends(obter_banco), usuario=Depends(tutor)):
    return pagamentos.consultar(banco, usuario, identificador)


@roteador.post("/webhook")
def webhook(requisicao: Request, banco: Session = Depends(obter_banco)):
    identificador = requisicao.query_params.get("data.id", "")
    validar_assinatura(
        identificador, requisicao.headers.get("x-request-id"), requisicao.headers.get("x-signature")
    )
    if requisicao.query_params.get("type") != "payment":
        return {"recebido": True}
    return pagamentos.receber_webhook(banco, identificador)
