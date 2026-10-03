import hashlib
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import HTTPException
from pwdlib import PasswordHash

from app.config import configuracoes

gerenciador_senhas = PasswordHash.recommended()


def gerar_hash_senha(senha):
    return gerenciador_senhas.hash(senha)


def verificar_senha(senha, senha_hash):
    return gerenciador_senhas.verify(senha, senha_hash)


def criar_token_acesso(usuario_id, versao_sessao=1):
    agora = datetime.now(timezone.utc)
    return jwt.encode(
        {
            "sub": str(usuario_id),
            "ver": versao_sessao,
            "iat": agora,
            "exp": agora + timedelta(minutes=configuracoes.expiracao_token_minutos),
        },
        configuracoes.chave_secreta,
        algorithm="HS256",
    )


def decodificar_token_acesso(token):
    try:
        dados = jwt.decode(
            token,
            configuracoes.chave_secreta,
            algorithms=["HS256"],
            options={"require": ["sub", "exp", "ver"]},
        )
        return int(dados["sub"]), int(dados["ver"])
    except (jwt.InvalidTokenError, KeyError, ValueError, TypeError):
        raise HTTPException(
            401, "Sessão inválida ou expirada.", headers={"WWW-Authenticate": "Bearer"}
        )


def criar_token_recuperacao():
    return secrets.token_urlsafe(32)


def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()
