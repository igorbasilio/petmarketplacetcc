from datetime import datetime

from app.esquemas.comum import Esquema


class RespostaNotificacao(Esquema):
    id: int
    tipo: str
    titulo: str
    mensagem: str
    criada_em: datetime
    lida_em: datetime | None = None
