"""Execute periodicamente: python -m app.tarefas.estornos."""

from app.banco_dados import SessaoLocal
from app.servicos.pagamentos import processar_estornos

if __name__ == "__main__":
    with SessaoLocal() as banco:
        processar_estornos(banco)
