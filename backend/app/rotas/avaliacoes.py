from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.banco_dados import obter_banco
from app.esquemas.avaliacao import CriarAvaliacao, RespostaAvaliacao
from app.modelos import TipoUsuario
from app.nucleo.dependencias import exigir_tipo, obter_usuario_atual
from app.servicos import avaliacoes

roteador = APIRouter(prefix="/avaliacoes", tags=["Avaliações"])


@roteador.get("/minhas", response_model=list[RespostaAvaliacao])
def listar(
    estabelecimento_id: int | None = None,
    banco: Session = Depends(obter_banco),
    usuario=Depends(obter_usuario_atual),
):
    return avaliacoes.listar(banco, usuario, estabelecimento_id)


@roteador.post("", response_model=RespostaAvaliacao, status_code=201)
def criar(
    dados: CriarAvaliacao,
    banco: Session = Depends(obter_banco),
    usuario=Depends(exigir_tipo(TipoUsuario.TUTOR)),
):
    return avaliacoes.criar(banco, usuario, dados)
