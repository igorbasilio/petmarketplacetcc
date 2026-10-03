import { useEffect, useState } from "react";
import { usarAutenticacao } from "../../contexto/ContextoAutenticacao";
import {
  consultarDisponibilidade,
  reservar,
} from "../../servicos/agendamentos";
import usarConsulta from "../../hooks/usarConsulta";
import usarOperacao from "../../hooks/usarOperacao";
import Aviso from "../../componentes/Aviso";
import Modal from "../../componentes/Modal";
import { dataHora, dataLocal, moeda } from "../../utilitarios";

export default function ModalReserva({ servico, pets, aoFechar, aoConcluir }) {
  const { usuario } = usarAutenticacao();
  const [petId, setPetId] = useState(pets.find((pet) => pet.ativo)?.id || "");
  const [dia, setDia] = useState(dataLocal());
  const [inicio, setInicio] = useState("");
  const [observacoes, setObservacoes] = useState("");
  const operacao = usarOperacao();
  const consulta = usarConsulta(
    consultarDisponibilidade,
    { servico_id: servico.id, pet_id: petId, dia },
    !!petId && !!dia,
  );
  useEffect(() => setInicio(""), [dia, petId]);
  async function enviar(evento) {
    evento.preventDefault();
    const dados = {
      pet_id: Number(petId),
      servico_id: servico.id,
      inicio_em: inicio,
      observacoes,
    };
    const chaveArmazenamento = `reserva:${usuario.id}:${JSON.stringify(dados)}`;
    let chave = sessionStorage.getItem(chaveArmazenamento);
    if (!chave) {
      chave = crypto.randomUUID();
      sessionStorage.setItem(chaveArmazenamento, chave);
    }
    const confirmado = await operacao.executar(() =>
      reservar({ ...dados, chave_operacao: chave }),
    );
    if (confirmado) {
      aoConcluir();
    } else {
      consulta.atualizar();
    }
  }
  return (
    <Modal
      titulo={`Agendar ${servico.nome}`}
      aberto
      aoFechar={() => !operacao.executando && aoFechar()}
    >
      <p>
        {servico.nome_estabelecimento} • {moeda(servico.preco)}
      </p>
      <Aviso
        erro={consulta.erro || operacao.erro}
        carregando={consulta.carregando}
      />
      <form className="form-grid" onSubmit={enviar}>
        <label>
          Pet
          <select
            value={petId}
            onChange={(e) => setPetId(e.target.value)}
            required
          >
            <option value="">Selecione</option>
            {pets
              .filter((pet) => pet.ativo)
              .map((pet) => (
                <option value={pet.id} key={pet.id}>
                  {pet.nome}
                </option>
              ))}
          </select>
        </label>
        <label>
          Dia
          <input
            type="date"
            min={dataLocal()}
            value={dia}
            onChange={(e) => setDia(e.target.value)}
            required
          />
        </label>
        <label className="full">
          Horário disponível
          <select
            value={inicio}
            onChange={(e) => setInicio(e.target.value)}
            required
            disabled={consulta.carregando}
          >
            <option value="">Selecione um horário</option>
            {consulta.dados?.map((item) => (
              <option key={item.inicio_em} value={item.inicio_em}>
                {dataHora(item.inicio_em)}
              </option>
            ))}
          </select>
        </label>
        {consulta.dados?.length === 0 && (
          <p className="full">
            Não há horários livres nesse dia. Escolha outra data.
          </p>
        )}
        <label className="full">
          Observações
          <textarea
            maxLength={3000}
            value={observacoes}
            onChange={(e) => setObservacoes(e.target.value)}
          />
        </label>
        <div className="modal-actions full">
          <button
            disabled={operacao.executando || !inicio || consulta.carregando}
            className="btn btn-primary"
          >
            Confirmar agendamento
          </button>
        </div>
      </form>
    </Modal>
  );
}
