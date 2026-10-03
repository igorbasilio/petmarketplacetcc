from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracoes(BaseSettings):
    nome_aplicacao: str = Field(default="Pet Marketplace TCC", alias="APP_NAME")
    url_banco: str = Field(alias="DATABASE_URL")
    chave_secreta: str = Field(min_length=32, alias="SECRET_KEY")
    expiracao_token_minutos: int = Field(default=60, alias="ACCESS_TOKEN_EXPIRE_MINUTES", ge=1)
    url_frontend: str = Field(default="http://localhost:5173", alias="FRONTEND_URL")
    smtp_host: str | None = Field(default=None, alias="SMTP_HOST")
    smtp_port: int = Field(default=587, alias="SMTP_PORT")
    smtp_usuario: str | None = Field(default=None, alias="SMTP_USER")
    smtp_senha: str | None = Field(default=None, alias="SMTP_PASSWORD")
    smtp_remetente: str = Field(default="nao-responda@localhost", alias="SMTP_FROM")
    smtp_tls: bool = Field(default=True, alias="SMTP_TLS")
    mercado_pago_token: str | None = Field(default=None, alias="MERCADO_PAGO_ACCESS_TOKEN")
    mercado_pago_webhook_segredo: str | None = Field(
        default=None, alias="MERCADO_PAGO_WEBHOOK_SECRET"
    )
    url_api_publica: str | None = Field(default=None, alias="PUBLIC_API_URL")
    pagamento_sandbox: bool = Field(default=True, alias="PAYMENT_SANDBOX")
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def obter_configuracoes():
    return Configuracoes()


configuracoes = obter_configuracoes()
