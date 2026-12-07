import logging
from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from app.config import configuracoes
from app.integracoes.email import enviar_recuperacao
from app.modelos import PrestadorServico, RecuperacaoSenha, TipoUsuario, Tutor, Usuario, agora_utc
from app.nucleo.seguranca import (
    criar_token_recuperacao,
    gerar_hash_senha,
    hash_token,
    verificar_senha,
)
from app.nucleo.tempo import utc
from app.servicos.validadores import validar_tamanho_documento


def cadastrar(banco, dados):
    try:
        documento = validar_tamanho_documento(dados.documento, dados.tipo.value)
    except ValueError as erro:
        raise HTTPException(422, str(erro))
    usuario = Usuario(
        nome=dados.nome,
        email=dados.email.lower(),
        documento=documento,
        tipo=dados.tipo,
        telefone=dados.telefone,
        senha_hash=gerar_hash_senha(dados.senha),
    )
    try:
        banco.add(usuario)
        banco.flush()
        perfil = (
            Tutor(usuario_id=usuario.id, cpf=documento)
            if dados.tipo == TipoUsuario.TUTOR
            else PrestadorServico(
                usuario_id=usuario.id,
                tipo_documento="CPF" if len(documento) == 11 else "CNPJ",
                numero_documento=documento,
            )
        )
        banco.add(perfil)
        banco.commit()
    except IntegrityError:
        banco.rollback()
        raise HTTPException(409, "E-mail ou documento já cadastrado.")
    return usuario


def autenticar(banco, dados):
    usuario = banco.scalar(select(Usuario).where(Usuario.email == dados.email.lower()))
    if not usuario or not usuario.ativo or not verificar_senha(dados.senha, usuario.senha_hash):
        raise HTTPException(401, "E-mail ou senha inválidos.")
    return usuario


def solicitar_recuperacao(banco, email):
    # Verificar configuração antes da consulta evita revelar existência da conta.
    if not configuracoes.smtp_host:
        raise HTTPException(
            503, "A recuperação de senha aguarda a configuração do envio de e-mail."
        )
    usuario = banco.scalar(
        select(Usuario).where(Usuario.email == email.lower(), Usuario.ativo.is_(True))
    )
    if usuario:
        # Serializa solicitações e consumo de tokens do mesmo usuário.
        banco.scalar(select(Usuario).where(Usuario.id == usuario.id).with_for_update())
        token = criar_token_recuperacao()
        agora = agora_utc()
        banco.execute(
            update(RecuperacaoSenha)
            .where(
                RecuperacaoSenha.usuario_id == usuario.id, RecuperacaoSenha.utilizada_em.is_(None)
            )
            .values(utilizada_em=agora)
        )
        banco.add(
            RecuperacaoSenha(
                usuario_id=usuario.id,
                token_hash=hash_token(token),
                expira_em=agora + timedelta(minutes=30),
            )
        )
        banco.flush()
        try:
            enviar_recuperacao(usuario.email, token)
            banco.commit()
        except HTTPException:
            banco.rollback()
            logging.getLogger(__name__).warning(
                "Envio de recuperação indisponível; nenhuma senha foi alterada."
            )
    return {"mensagem": "Se houver uma conta ativa para esse e-mail, enviaremos as instruções."}


def redefinir_senha(banco, dados):
    registro = banco.scalar(
        select(RecuperacaoSenha).where(RecuperacaoSenha.token_hash == hash_token(dados.token))
    )
    if registro is None:
        raise HTTPException(422, "Link inválido ou expirado.")
    usuario = banco.scalar(
        select(Usuario).where(Usuario.id == registro.usuario_id).with_for_update()
    )
    banco.refresh(registro)
    if not usuario.ativo or registro.utilizada_em or utc(registro.expira_em) <= agora_utc():
        raise HTTPException(422, "Link inválido ou expirado.")
    usuario.senha_hash = gerar_hash_senha(dados.senha)
    usuario.versao_sessao += 1
    banco.execute(
        update(RecuperacaoSenha)
        .where(RecuperacaoSenha.usuario_id == usuario.id, RecuperacaoSenha.utilizada_em.is_(None))
        .values(utilizada_em=agora_utc())
    )
    banco.commit()
    return {"mensagem": "Senha alterada. Entre novamente na sua conta."}
