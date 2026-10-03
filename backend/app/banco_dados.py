from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import configuracoes


class Base(DeclarativeBase):
    pass


motor = create_engine(configuracoes.url_banco, pool_pre_ping=True)
SessaoLocal = sessionmaker(bind=motor, autocommit=False, autoflush=False)


def obter_banco():
    banco = SessaoLocal()
    try:
        yield banco
    except Exception:
        banco.rollback()
        raise
    finally:
        banco.close()
