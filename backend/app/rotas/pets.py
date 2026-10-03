from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.banco_dados import obter_banco
from app.esquemas.pet import AtualizarPet, CriarPet, RespostaPet
from app.modelos import TipoUsuario
from app.nucleo.dependencias import exigir_tipo
from app.repositorios.acesso import pet_do_tutor
from app.servicos import pets

roteador = APIRouter(prefix="/pets", tags=["Pets"])
tutor = exigir_tipo(TipoUsuario.TUTOR)


@roteador.get("", response_model=list[RespostaPet])
def listar(banco: Session = Depends(obter_banco), usuario=Depends(tutor)):
    return pets.listar(banco, usuario)


@roteador.post("", response_model=RespostaPet, status_code=201)
def criar(dados: CriarPet, banco: Session = Depends(obter_banco), usuario=Depends(tutor)):
    return pets.salvar(banco, usuario, dados)


@roteador.get("/{identificador}", response_model=RespostaPet)
def obter(identificador: int, banco: Session = Depends(obter_banco), usuario=Depends(tutor)):
    return pet_do_tutor(banco, identificador, usuario.id)


@roteador.put("/{identificador}", response_model=RespostaPet)
def atualizar(
    identificador: int,
    dados: AtualizarPet,
    banco: Session = Depends(obter_banco),
    usuario=Depends(tutor),
):
    return pets.salvar(banco, usuario, dados, identificador)


@roteador.delete("/{identificador}", status_code=204)
def remover(identificador: int, banco: Session = Depends(obter_banco), usuario=Depends(tutor)):
    pets.excluir(banco, usuario, identificador)
