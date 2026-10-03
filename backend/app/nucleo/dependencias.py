from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.banco_dados import obter_banco
from app.modelos import TipoUsuario, Usuario
from app.nucleo.seguranca import decodificar_token_acesso

esquema_bearer = HTTPBearer(auto_error=False)


def obter_usuario_atual(
    credenciais: HTTPAuthorizationCredentials | None = Depends(esquema_bearer),
    banco: Session = Depends(obter_banco),
) -> Usuario:
    if credenciais is None:
        raise HTTPException(401, "Entre na sua conta para continuar.")
    identificador, versao = decodificar_token_acesso(credenciais.credentials)
    usuario = banco.get(Usuario, identificador)
    if not usuario or not usuario.ativo or usuario.versao_sessao != versao:
        raise HTTPException(401, "Sessão inválida ou expirada.")
    return usuario


def exigir_tipo(tipo: TipoUsuario):
    def dependencia(usuario: Usuario = Depends(obter_usuario_atual)):
        if usuario.tipo != tipo:
            raise HTTPException(403, "Você não possui permissão para esta operação.")
        return usuario

    return dependencia
