from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy import String, func, select

from app.modelos import Estabelecimento, Notificacao, Pet, TipoUsuario, Usuario, agora_utc
from app.modelos.urgencia import SolicitacaoUrgencia
from app.nucleo.tempo import utc
from app.repositorios.acesso import pet_do_tutor
from app.servicos.catalogo import distancia
from app.servicos.notificacoes import registrar


def resposta(banco, item):
    total = banco.scalar(
        select(func.count())
        .select_from(Notificacao)
        .where(Notificacao.chave_evento == f"urgencia:{item.id}")
    )
    return dict(
        id=item.id,
        pet_id=item.pet_id,
        nome_pet=banco.get(Pet, item.pet_id).nome,
        descricao=item.descricao,
        telefone_contato=item.telefone_contato,
        status="EXPIRADA"
        if item.status == "ABERTA" and utc(item.expira_em) <= agora_utc()
        else item.status,
        criada_em=item.criada_em,
        expira_em=item.expira_em,
        encerrada_em=item.encerrada_em,
        prestadores_notificados=total,
    )


def criar(banco, usuario, dados):
    pet = pet_do_tutor(banco, dados.pet_id, usuario.id, True)
    anterior = banco.scalar(
        select(SolicitacaoUrgencia).where(
            SolicitacaoUrgencia.tutor_id == usuario.id,
            SolicitacaoUrgencia.chave_operacao == dados.chave_operacao,
        )
    )
    if anterior:
        if any(getattr(anterior, k) != v for k, v in dados.model_dump().items()):
            raise HTTPException(409, "Essa chave de operação já foi usada com outros dados.")
        return resposta(banco, anterior)
    if not pet.ativo:
        raise HTTPException(409, "Selecione um pet ativo.")
    existente = banco.scalar(
        select(SolicitacaoUrgencia.id).where(
            SolicitacaoUrgencia.pet_id == pet.id,
            SolicitacaoUrgencia.status == "ABERTA",
            SolicitacaoUrgencia.expira_em > agora_utc(),
        )
    )
    if existente:
        raise HTTPException(
            409, "Já existe uma solicitação aberta para esse pet. Encerre-a antes de criar outra."
        )
    item = SolicitacaoUrgencia(
        tutor_id=usuario.id, expira_em=agora_utc() + timedelta(hours=2), **dados.model_dump()
    )
    banco.add(item)
    banco.flush()
    destinatarios = set()
    lojas = banco.scalars(
        select(Estabelecimento)
        .join(Usuario, Estabelecimento.prestador_id == Usuario.id)
        .where(Estabelecimento.ativo.is_(True), Usuario.ativo.is_(True))
    )
    for loja in lojas:
        endereco = loja.endereco_detalhado
        if not endereco or endereco.latitude is None or endereco.longitude is None:
            continue
        km = distancia(
            float(item.latitude), float(item.longitude), endereco.latitude, endereco.longitude
        )
        if km <= item.raio_km:
            destinatarios.add(loja.prestador_id)
    for prestador_id in destinatarios:
        registrar(
            banco,
            prestador_id,
            "URGENCIA",
            "Solicitação de urgência na região",
            f"Um tutor solicitou atendimento para {pet.nome}. Consulte Urgências da região para ver os detalhes e o contato.",
            f"urgencia:{item.id}",
        )
    banco.commit()
    return resposta(banco, item)


def listar(banco, usuario):
    q = select(SolicitacaoUrgencia)
    if usuario.tipo == TipoUsuario.TUTOR:
        q = q.where(SolicitacaoUrgencia.tutor_id == usuario.id)
    else:
        q = q.where(
            SolicitacaoUrgencia.status == "ABERTA",
            SolicitacaoUrgencia.expira_em > agora_utc(),
            select(Notificacao.id)
            .where(
                Notificacao.usuario_id == usuario.id,
                Notificacao.chave_evento == "urgencia:" + SolicitacaoUrgencia.id.cast(String),
            )
            .exists(),
        )
    return [
        resposta(banco, x)
        for x in banco.scalars(q.order_by(SolicitacaoUrgencia.criada_em.desc()).limit(100))
    ]


def encerrar(banco, usuario, identificador):
    item = banco.scalar(
        select(SolicitacaoUrgencia)
        .where(SolicitacaoUrgencia.id == identificador, SolicitacaoUrgencia.tutor_id == usuario.id)
        .with_for_update()
    )
    if item is None:
        raise HTTPException(404, "Solicitação não localizada.")
    item.status, item.encerrada_em = "ENCERRADA", item.encerrada_em or agora_utc()
    banco.commit()
    return resposta(banco, item)
