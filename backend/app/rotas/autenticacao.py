from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.banco_dados import obter_banco
from app.esquemas.autenticacao import (
    RedefinirSenha,
    RespostaToken,
    RespostaUsuario,
    SolicitacaoCadastro,
    SolicitacaoLogin,
    SolicitarRecuperacao,
)
from app.nucleo.dependencias import obter_usuario_atual
from app.nucleo.limitador import limitar
from app.nucleo.seguranca import criar_token_acesso
from app.servicos import autenticacao

roteador = APIRouter(prefix="/autenticacao", tags=["Autenticação"])


@roteador.post("/cadastro", response_model=RespostaUsuario, status_code=201)
def cadastrar(dados: SolicitacaoCadastro, banco: Session = Depends(obter_banco)):
    return autenticacao.cadastrar(banco, dados)


@roteador.post("/login", response_model=RespostaToken)
def entrar(requisicao: Request, dados: SolicitacaoLogin, banco: Session = Depends(obter_banco)):
    limitar("login:" + requisicao.client.host, 40)
    usuario = autenticacao.autenticar(banco, dados)
    return RespostaToken(
        token_acesso=criar_token_acesso(usuario.id, usuario.versao_sessao), usuario=usuario
    )


@roteador.get("/eu", response_model=RespostaUsuario)
def consultar(usuario=Depends(obter_usuario_atual)):
    return usuario


@roteador.post("/recuperar-senha")
def solicitar(
    requisicao: Request, dados: SolicitarRecuperacao, banco: Session = Depends(obter_banco)
):
    limitar("recuperacao:" + requisicao.client.host, 5)
    return autenticacao.solicitar_recuperacao(banco, dados.email)


@roteador.post("/redefinir-senha")
def redefinir(dados: RedefinirSenha, banco: Session = Depends(obter_banco)):
    return autenticacao.redefinir_senha(banco, dados)
