from math import asin, cos, radians, sin, sqrt

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload

from app.modelos import Avaliacao, Estabelecimento, Servico
from app.repositorios.acesso import estabelecimento_do_prestador, servico_do_prestador
from app.servicos.disponibilidade import horarios_livres


def distancia(latitude, longitude, destino_lat, destino_lon):
    lat1, lat2 = radians(latitude), radians(float(destino_lat))
    delta_lat, delta_lon = lat2 - lat1, radians(float(destino_lon) - longitude)
    return (
        6371
        * 2
        * asin(
            min(1, sqrt(sin(delta_lat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2))
        )
    )


def resposta(item, media=None, total=0, km=None):
    endereco = item.estabelecimento.endereco_detalhado
    return {
        **{
            campo: getattr(item, campo)
            for campo in (
                "id",
                "estabelecimento_id",
                "nome",
                "descricao",
                "categoria",
                "preco",
                "duracao_minutos",
                "ativo",
            )
        },
        "nome_estabelecimento": item.estabelecimento.nome_fantasia,
        "cidade": endereco.cidade if endereco else None,
        "nota_media": media,
        "total_avaliacoes": total,
        "distancia_km": round(km, 2) if km is not None else None,
    }


def listar_categorias(banco):
    consulta = (
        select(Servico.categoria)
        .join(Servico.estabelecimento)
        .where(
            Servico.ativo.is_(True),
            Estabelecimento.ativo.is_(True),
            Servico.categoria.is_not(None),
            func.length(func.trim(Servico.categoria)) > 0,
        )
        .distinct()
        .order_by(Servico.categoria)
    )
    return list(banco.scalars(consulta))


def buscar(
    banco,
    busca=None,
    categoria=None,
    preco_minimo=None,
    preco_maximo=None,
    nota_minima=None,
    latitude=None,
    longitude=None,
    raio_km=20,
    dia=None,
):
    if (latitude is None) != (longitude is None):
        raise HTTPException(422, "Informe latitude e longitude juntas.")
    if preco_minimo is not None and preco_maximo is not None and preco_minimo > preco_maximo:
        raise HTTPException(422, "O preço mínimo não pode superar o preço máximo.")
    medias = (
        select(
            Avaliacao.estabelecimento_id.label("estab_id"),
            func.avg(Avaliacao.nota).label("media"),
            func.count(Avaliacao.id).label("total"),
        )
        .group_by(Avaliacao.estabelecimento_id)
        .subquery()
    )
    consulta = (
        select(Servico, medias.c.media, medias.c.total)
        .join(Servico.estabelecimento)
        .outerjoin(medias, medias.c.estab_id == Estabelecimento.id)
        .options(joinedload(Servico.estabelecimento).joinedload(Estabelecimento.endereco_detalhado))
        .where(Servico.ativo.is_(True), Estabelecimento.ativo.is_(True))
    )
    if busca:
        consulta = consulta.where(Servico.nome.ilike(f"%{busca}%"))
    if categoria:
        consulta = consulta.where(Servico.categoria == categoria)
    if preco_minimo is not None:
        consulta = consulta.where(Servico.preco >= preco_minimo)
    if preco_maximo is not None:
        consulta = consulta.where(Servico.preco <= preco_maximo)
    if nota_minima is not None:
        consulta = consulta.where(medias.c.media >= nota_minima)
    resultados = []
    for item, media, total in banco.execute(consulta.order_by(Servico.nome).limit(500)):
        if dia is not None and not horarios_livres(banco, item, None, dia):
            continue
        km = None
        if latitude is not None:
            endereco = item.estabelecimento.endereco_detalhado
            if not endereco or endereco.latitude is None or endereco.longitude is None:
                continue
            km = distancia(latitude, longitude, endereco.latitude, endereco.longitude)
            if km > raio_km:
                continue
        resultados.append(
            resposta(item, float(media) if media is not None else None, total or 0, km)
        )
    if latitude is not None:
        resultados.sort(key=lambda item: item["distancia_km"])
    return resultados


def listar_meus(banco, usuario, estabelecimento_id=None):
    consulta = (
        select(Servico).join(Estabelecimento).where(Estabelecimento.prestador_id == usuario.id)
    )
    if estabelecimento_id is not None:
        consulta = consulta.where(Servico.estabelecimento_id == estabelecimento_id)
    return [resposta(item) for item in banco.scalars(consulta.order_by(Servico.nome))]


def salvar(banco, usuario, dados, identificador=None):
    if identificador:
        item = servico_do_prestador(banco, identificador, usuario.id)
        estabelecimento_do_prestador(banco, item.estabelecimento_id, usuario.id, True)
        banco.refresh(item)
    else:
        estabelecimento_do_prestador(banco, dados.estabelecimento_id, usuario.id, True)
        item = Servico()
    for campo, valor in dados.model_dump().items():
        setattr(item, campo, valor)
    banco.add(item)
    banco.commit()
    return resposta(item)


def remover(banco, usuario, identificador):
    item = servico_do_prestador(banco, identificador, usuario.id)
    estabelecimento_do_prestador(banco, item.estabelecimento_id, usuario.id, True)
    banco.refresh(item)
    if item.agendamentos:
        item.ativo = False
        mensagem = "Serviço inativado para preservar o histórico."
    else:
        banco.delete(item)
        mensagem = "Serviço removido."
    banco.commit()
    return {"mensagem": mensagem}
