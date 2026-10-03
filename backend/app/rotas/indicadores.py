from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.banco_dados import obter_banco
from app.modelos import TipoUsuario
from app.nucleo.dependencias import exigir_tipo
from app.servicos.indicadores import consultar

roteador = APIRouter(prefix="/indicadores", tags=["Indicadores"])


@roteador.get("")
def indicadores(
    inicio: date,
    fim: date,
    estabelecimento_id: int | None = None,
    banco: Session = Depends(obter_banco),
    usuario=Depends(exigir_tipo(TipoUsuario.PRESTADOR)),
):
    return consultar(banco, usuario, inicio, fim, estabelecimento_id)
