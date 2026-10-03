import smtplib
from email.message import EmailMessage

from fastapi import HTTPException

from app.config import configuracoes


def enviar_recuperacao(destinatario, token):
    if not configuracoes.smtp_host:
        raise HTTPException(
            503, "A recuperação de senha aguarda a configuração do envio de e-mail."
        )
    mensagem = EmailMessage()
    mensagem["From"] = configuracoes.smtp_remetente
    mensagem["To"] = destinatario
    mensagem["Subject"] = "Redefinição de senha — Pet Marketplace"
    mensagem.set_content(
        "Para redefinir sua senha, abra o link abaixo. Ele expira em 30 minutos.\n\n"
        + configuracoes.url_frontend.rstrip("/")
        + "/redefinir-senha?token="
        + token
        + "\n\nSe você não solicitou a alteração, ignore este e-mail."
    )
    try:
        with smtplib.SMTP(configuracoes.smtp_host, configuracoes.smtp_port, timeout=10) as cliente:
            if configuracoes.smtp_tls:
                cliente.starttls()
            if configuracoes.smtp_usuario:
                cliente.login(configuracoes.smtp_usuario, configuracoes.smtp_senha or "")
            cliente.send_message(mensagem)
    except (OSError, smtplib.SMTPException):
        raise HTTPException(503, "Não foi possível enviar o e-mail. Tente novamente mais tarde.")
