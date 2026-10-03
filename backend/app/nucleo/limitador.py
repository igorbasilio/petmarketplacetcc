"""Limitação de tentativas por processo; use um armazenamento compartilhado na implantação."""

from collections import OrderedDict, deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException

_registros = OrderedDict()
_lock = Lock()


def limitar(chave, limite, intervalo=900):
    agora = monotonic()
    with _lock:
        tentativas = _registros.setdefault(chave, deque())
        _registros.move_to_end(chave)
        while tentativas and tentativas[0] <= agora - intervalo:
            tentativas.popleft()
        if len(tentativas) >= limite:
            raise HTTPException(
                429,
                "Muitas tentativas. Aguarde alguns minutos.",
                headers={"Retry-After": str(intervalo)},
            )
        tentativas.append(agora)
        while len(_registros) > 10000:
            _registros.popitem(last=False)
