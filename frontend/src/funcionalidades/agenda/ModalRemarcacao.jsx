import { useState } from "react";
import Modal from "../../componentes/Modal";
import Campo from "../../componentes/Campo";
import Aviso from "../../componentes/Aviso";
import usarOperacao from "../../hooks/usarOperacao";
import { remarcar } from "../../servicos/agendamentos";
import { dataHora } from "../../utilitarios";

export default function ModalRemarcacao({ agendamento, aoFechar, aoConcluir }) {
  const [inicio, setInicio] = useState("");
  const operacao = usarOperacao();
  async function enviar(evento) {
    evento.preventDefault();
    if (
      await operacao.executar(() =>
        remarcar(agendamento.id, new Date(inicio).toISOString()),
      )
    )
      aoConcluir();
  }
  return (
    <Modal
      titulo="Remarcar atendimento"
      aberto
      aoFechar={() => !operacao.executando && aoFechar()}
    >
      <p>
        {agendamento.nome_pet} • {agendamento.nome_servico}
      </p>
      <p>Horário atual: {dataHora(agendamento.inicio_em)}</p>
      <p>
        O novo intervalo será validado conforme o expediente e os horários
        ocupados.
      </p>
      <Aviso erro={operacao.erro} />
      <form onSubmit={enviar}>
        <Campo
          rotulo="Novo início"
          tipo="datetime-local"
          valor={inicio}
          aoAlterar={setInicio}
          required
        />
        <div className="modal-actions">
          <button disabled={operacao.executando} className="btn btn-primary">
            Confirmar remarcação
          </button>
        </div>
      </form>
    </Modal>
  );
}
