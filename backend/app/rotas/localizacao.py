from fastapi import APIRouter, Depends, Query

from app.integracoes import geocodificacao
from app.nucleo.dependencias import obter_usuario_atual
from app.nucleo.limitador import limitar

roteador = APIRouter(prefix="/localizacao", tags=["Localização"])


@roteador.get("")
def consultar(
    consulta: str = Query(min_length=3, max_length=220), usuario=Depends(obter_usuario_atual)
):
    limitar(f"localizacao:{usuario.id}", 30, 60)
    return geocodificacao.consultar(consulta)
