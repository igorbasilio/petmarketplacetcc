"""Consulta explícita de endereço; cache limitado e timeout, sem registrar localização em logs."""

import math
from collections import OrderedDict
from threading import Lock
from time import monotonic

import httpx
from fastapi import HTTPException

_cache = OrderedDict()
_lock = Lock()


def requisitar(url, parametros=None):
    try:
        resposta = httpx.get(
            url, params=parametros, timeout=10, headers={"User-Agent": "PetMarketplaceTCC/1.0"}
        )
        if resposta.status_code == 404:
            raise HTTPException(
                404, "Endereço não encontrado. Informe cidade e UF ou use sua localização."
            )
        resposta.raise_for_status()
        return resposta.json()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(
            503,
            "A consulta de endereço está indisponível. Tente novamente mais tarde ou use a localização do dispositivo.",
        )


def coordenadas(latitude, longitude):
    try:
        lat, lon = float(latitude), float(longitude)
        if math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180:
            return lat, lon
    except (TypeError, ValueError):
        pass
    return None


def consultar(consulta):
    chave = consulta.strip().casefold()
    with _lock:
        registro = _cache.get(chave)
        if registro and registro[0] > monotonic():
            _cache.move_to_end(chave)
            return registro[1]
    digitos = "".join(c for c in consulta if c.isdigit())
    cep = len(digitos) == 8 and all(c.isdigit() or c in "-. " for c in consulta)
    if cep:
        dados = requisitar(f"https://brasilapi.com.br/api/cep/v2/{digitos}")
        local = (dados.get("location") or {}).get("coordinates") or {}
        ponto = coordenadas(local.get("latitude"), local.get("longitude"))
        descricao = ", ".join(
            filter(None, [dados.get("street"), dados.get("city"), dados.get("state"), digitos])
        )
        if ponto:
            resultados = [dict(descricao=descricao, latitude=ponto[0], longitude=ponto[1])]
        else:
            resultados = pesquisar_endereco(descricao)
    else:
        resultados = pesquisar_endereco(consulta)
    with _lock:
        _cache[chave] = (monotonic() + 3600, resultados)
        _cache.move_to_end(chave)
        while len(_cache) > 128:
            _cache.popitem(last=False)
    return resultados


def pesquisar_endereco(consulta):
    dados = requisitar(
        "https://photon.komoot.io/api/",
        {"q": consulta, "limit": 5, "bbox": "-73.99,-33.75,-34.79,5.27"},
    )
    resultados = []
    for item in dados.get("features", []):
        props = item.get("properties", {})
        if props.get("countrycode", "").upper() != "BR":
            continue
        coords = item.get("geometry", {}).get("coordinates", [])
        ponto = coordenadas(coords[1], coords[0]) if len(coords) >= 2 else None
        if ponto:
            partes = [
                props.get(k)
                for k in ["name", "street", "housenumber", "district", "city", "state", "postcode"]
            ]
            descricao = ", ".join(dict.fromkeys(str(v) for v in partes if v))
            resultados.append(
                dict(descricao=descricao or consulta, latitude=ponto[0], longitude=ponto[1])
            )
    if not resultados:
        raise HTTPException(
            404, "Endereço não encontrado. Inclua cidade e UF ou use sua localização."
        )
    return resultados
