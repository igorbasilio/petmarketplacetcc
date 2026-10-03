import { dataHora, moeda, rotuloStatus } from "../../utilitarios";
import { acoesStatus, podeRemarcar } from "./regrasStatus";

export default function TabelaAgendamentos({
  itens,
  tutor,
  executando,
  aoStatus,
  aoRemarcar,
  aoAvaliar,
}) {
  return (
    <div className="table-card">
      <table>
        <thead>
          <tr>
            <th>Atendimento</th>
            <th>Estabelecimento</th>
            <th>Horário</th>
            <th>Valor contratado</th>
            <th>Status</th>
            <th>Ações</th>
          </tr>
        </thead>
        <tbody>
          {itens.map((item) => (
            <tr key={item.id}>
              <td>
                {item.nome_pet}
                <small className="table-sub">{item.nome_servico}</small>
                {item.observacoes && (
                  <small className="table-sub">{item.observacoes}</small>
                )}
              </td>
              <td>{item.nome_estabelecimento}</td>
              <td>
                {dataHora(item.inicio_em)}
                <small className="table-sub">Até {dataHora(item.fim_em)}</small>
              </td>
              <td>
                {moeda(item.valor_contratado)}
                <small className="table-sub">
                  {item.pagamento_status?.replaceAll("_", " ") ||
                    "Pagamento não iniciado"}
                </small>
              </td>
              <td>
                <span className={`status ${item.status.toLowerCase()}`}>
                  {rotuloStatus[item.status]}
                </span>
              </td>
              <td>
                <div className="row-actions">
                  {acoesStatus(item, tutor).map((status) => (
                    <button
                      disabled={executando}
                      className={
                        status === "CANCELADO"
                          ? "btn btn-danger-ghost"
                          : "btn btn-secondary"
                      }
                      key={status}
                      onClick={() => aoStatus(item, status)}
                    >
                      {status === "CANCELADO"
                        ? "Cancelar"
                        : rotuloStatus[status]}
                    </button>
                  ))}
                  {podeRemarcar(item) && (
                    <button
                      disabled={executando}
                      className="btn btn-secondary"
                      onClick={() => aoRemarcar(item)}
                    >
                      Remarcar
                    </button>
                  )}
                  {tutor &&
                    item.status === "CONCLUIDO" &&
                    !item.avaliacao_id && (
                      <button
                        className="btn btn-primary"
                        onClick={() => aoAvaliar(item)}
                      >
                        Avaliar
                      </button>
                    )}
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
