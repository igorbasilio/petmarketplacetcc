"""Registra amostras reais para RNF002. Não transforma uma execução em evidência de 30 dias."""

import argparse
import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen


def amostrar(url):
    inicio = time.monotonic()
    disponivel = False
    try:
        with urlopen(url, timeout=10) as resposta:
            disponivel = resposta.status == 200 and json.load(resposta).get("status") == "ok"
    except Exception:
        pass
    duracao = time.monotonic() - inicio
    return (
        datetime.now(timezone.utc).isoformat(),
        int(disponivel and duracao <= 10),
        round(duracao, 3),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--url", default="http://localhost:8000/saude")
    p.add_argument("--arquivo", default="monitoramento.csv")
    p.add_argument("--uma-amostra", action="store_true")
    args = p.parse_args()
    arquivo = Path(args.arquivo)
    try:
        while True:
            inicio = time.monotonic()
            novo = not arquivo.exists()
            with arquivo.open("a", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                if novo:
                    w.writerow(["instante_utc", "disponivel", "duracao_segundos"])
                registro = amostrar(args.url)
                w.writerow(registro)
            print(f"{registro[0]} — disponível: {bool(registro[1])}", flush=True)
            if args.uma_amostra:
                break
            time.sleep(max(0, 300 - (time.monotonic() - inicio)))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
