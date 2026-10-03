from fastapi import HTTPException

from app.modelos import Agendamento, Servico, TipoUsuario, agora_utc
from app.modelos import StatusAgendamento as Status
from app.nucleo.tempo import utc
from app.repositorios.acesso import agendamento_do_usuario, pet_do_tutor
from app.repositorios.agendamentos import consultar_do_usuario, operacao_anterior
from app.servicos.disponibilidade import bloquear_recursos, horarios_livres, verificar_intervalo
from app.servicos.notificacoes import avisar_agendamento

TRANSICOES = {
    Status.PENDENTE: {Status.CONFIRMADO, Status.CANCELADO},
    Status.CONFIRMADO: {Status.EM_ANDAMENTO, Status.CANCELADO},
    Status.EM_ANDAMENTO: {Status.AGUARDANDO_RETIRADA, Status.CONCLUIDO},
    Status.AGUARDANDO_RETIRADA: {Status.CONCLUIDO},
    Status.CONCLUIDO: set(),
    Status.CANCELADO: set(),
}


def resposta(item):
    return {
        **{
            campo: getattr(item, campo)
            for campo in (
                "id",
                "tutor_id",
                "pet_id",
                "servico_id",
                "estabelecimento_id",
                "inicio_em",
                "fim_em",
                "valor_contratado",
                "status",
                "observacoes",
            )
        },
        "nome_pet": item.pet.nome,
        "nome_servico": item.servico.nome,
        "nome_estabelecimento": item.servico.estabelecimento.nome_fantasia,
        "avaliacao_id": item.avaliacao.id if item.avaliacao else None,
        "pagamento_status": item.pagamento.status if item.pagamento else None,
    }


def listar(banco, usuario, estabelecimento_id=None):
    return [
        resposta(item)
        for item in banco.scalars(consultar_do_usuario(banco, usuario, estabelecimento_id))
    ]


def mesma_operacao(item, dados):
    if (
        item.pet_id != dados.pet_id
        or item.servico_id != dados.servico_id
        or utc(item.inicio_em) != utc(dados.inicio_em)
        or item.observacoes != dados.observacoes
    ):
        raise HTTPException(409, "Essa chave de operação já foi usada com outros dados.")
    return resposta(item)


def criar(banco, usuario, dados):
    anterior = operacao_anterior(banco, usuario.id, dados.chave_operacao)
    if anterior:
        return mesma_operacao(anterior, dados)
    servico = banco.get(Servico, dados.servico_id)
    if not servico:
        raise HTTPException(404, "Serviço não localizado.")
    bloquear_recursos(banco, servico.estabelecimento_id, dados.pet_id)
    # Releitura após o bloqueio: uma solicitação concorrente pode ter concluído.
    anterior = operacao_anterior(banco, usuario.id, dados.chave_operacao)
    if anterior:
        return mesma_operacao(anterior, dados)
    banco.refresh(servico)
    pet = pet_do_tutor(banco, dados.pet_id, usuario.id)
    inicio, fim = verificar_intervalo(banco, servico, pet, dados.inicio_em)
    item = Agendamento(
        tutor_id=usuario.id,
        pet_id=pet.id,
        servico_id=servico.id,
        estabelecimento_id=servico.estabelecimento_id,
        inicio_em=inicio,
        fim_em=fim,
        valor_contratado=servico.preco,
        observacoes=dados.observacoes,
        chave_operacao=dados.chave_operacao,
    )
    banco.add(item)
    banco.flush()
    avisar_agendamento(
        banco,
        item,
        "Novo agendamento",
        f"Agendamento de {pet.nome} registrado. Aguardando confirmação.",
    )
    banco.commit()
    return resposta(item)


def alterar_status(banco, usuario, identificador, novo):
    item = agendamento_do_usuario(banco, identificador, usuario)
    bloquear_recursos(banco, item.estabelecimento_id, item.pet_id)
    banco.refresh(item)
    if novo == item.status:
        return resposta(item)
    if usuario.tipo == TipoUsuario.TUTOR and novo != Status.CANCELADO:
        raise HTTPException(403, "O tutor pode apenas cancelar o próprio agendamento.")
    if novo not in TRANSICOES[item.status]:
        raise HTTPException(409, "Essa mudança de status não é permitida.")
    if novo == Status.CANCELADO:
        if utc(item.inicio_em) <= agora_utc():
            raise HTTPException(409, "O agendamento só pode ser cancelado antes do início.")
        if item.pagamento and item.pagamento.status == "APROVADO":
            # O estorno externo será processado após a transação de cancelamento.
            item.pagamento.status = "ESTORNO_PENDENTE"
    item.status = novo
    avisar_agendamento(
        banco,
        item,
        "Agendamento atualizado",
        f"O atendimento de {item.pet.nome} está {novo.value.lower().replace('_', ' ')}.",
    )
    banco.commit()
    return resposta(item)


def reagendar(banco, usuario, identificador, dados):
    item = agendamento_do_usuario(banco, identificador, usuario)
    bloquear_recursos(banco, item.estabelecimento_id, item.pet_id)
    banco.refresh(item)
    if (
        item.status not in (Status.PENDENTE, Status.CONFIRMADO)
        or utc(item.inicio_em) <= agora_utc()
    ):
        raise HTTPException(
            409, "Somente agendamentos futuros pendentes ou confirmados podem ser remarcados."
        )
    inicio, fim = verificar_intervalo(banco, item.servico, item.pet, dados.inicio_em, item.id)
    item.inicio_em, item.fim_em = inicio, fim
    avisar_agendamento(
        banco,
        item,
        "Agendamento remarcado",
        f"O atendimento de {item.pet.nome} teve seu horário alterado.",
    )
    banco.commit()
    return resposta(item)


def disponibilidade(banco, usuario, servico_id, pet_id, dia):
    servico = banco.get(Servico, servico_id)
    if not servico or not servico.ativo or not servico.estabelecimento.ativo:
        raise HTTPException(404, "Serviço não localizado.")
    pet = pet_do_tutor(banco, pet_id, usuario.id)
    return horarios_livres(banco, servico, pet, dia)
