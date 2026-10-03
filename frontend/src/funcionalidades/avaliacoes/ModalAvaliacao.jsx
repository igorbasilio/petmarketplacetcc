import { useState } from "react";
import Modal from "../../componentes/Modal";
import Aviso from "../../componentes/Aviso";
import usarOperacao from "../../hooks/usarOperacao";
import { avaliar } from "../../servicos/avaliacoes";

export default function ModalAvaliacao({ agendamento, aoFechar, aoConcluir }) {
  const [nota, setNota] = useState(5);
  const [comentario, setComentario] = useState("");
  const operacao = usarOperacao();
  async function enviar(evento) {
    evento.preventDefault();
    if (
      await operacao.executar(() =>
        avaliar({
          agendamento_id: agendamento.id,
          nota: Number(nota),
          comentario,
        }),
      )
    )
      aoConcluir();
  }
  return (
    <Modal
      titulo="Avaliar atendimento"
      aberto
      aoFechar={() => !operacao.executando && aoFechar()}
    >
      <p>
        {agendamento.nome_servico} • {agendamento.nome_estabelecimento}
      </p>
      <Aviso erro={operacao.erro} />
      <form onSubmit={enviar}>
        <label>
          Nota
          <select value={nota} onChange={(e) => setNota(e.target.value)}>
            {[5, 4, 3, 2, 1].map((n) => (
              <option key={n} value={n}>
                {n} {n === 1 ? "estrela" : "estrelas"}
              </option>
            ))}
          </select>
        </label>
        <label>
          Comentário (opcional)
          <textarea
            value={comentario}
            onChange={(e) => setComentario(e.target.value)}
            maxLength={2000}
          />
        </label>
        <div className="modal-actions">
          <button disabled={operacao.executando} className="btn btn-primary">
            Enviar avaliação
          </button>
        </div>
      </form>
    </Modal>
  );
}
