import {
  listarPagamentos,
  iniciarCheckout,
  consultarPagamento,
} from "../servicos/pagamentos";
import { listarAgendamentos } from "../servicos/agendamentos";
import usarConsulta from "../hooks/usarConsulta";
import usarOperacao from "../hooks/usarOperacao";
import Aviso from "../componentes/Aviso";
import CabecalhoPagina from "../componentes/CabecalhoPagina";
import { moeda, dataHora } from "../utilitarios";

const ROTULOS = {
  CRIANDO: "Criando checkout",
  INDETERMINADO: "Aguardando confirmação",
  PENDENTE: "Pendente",
  APROVADO: "Aprovado",
  RECUSADO: "Recusado",
  CANCELADO: "Cancelado",
  ESTORNO_PENDENTE: "Estorno solicitado",
  ESTORNADO: "Estornado",
  CONTESTADO: "Contestado",
};
export default function Pagamentos() {
  const pagamentos = usarConsulta(listarPagamentos);
  const agenda = usarConsulta(listarAgendamentos);
  const operacao = usarOperacao();
  const itens = agenda.dados || [];
  const porAgendamento = new Map(
    (pagamentos.dados || []).map((item) => [item.agendamento_id, item]),
  );
  async function pagar(agendamento) {
    await operacao.executar(async () => {
      const { data } = await iniciarCheckout(agendamento.id);
      window.location.assign(data.checkout_url);
    });
  }
  async function consultar(item) {
    if (
      await operacao.executar(
        () => consultarPagamento(item.id),
        "Status consultado no Mercado Pago.",
      )
    )
      pagamentos.atualizar();
  }
  return (
    <>
      <CabecalhoPagina
        titulo="Pagamentos"
        descricao="Pagamento online opcional pelo Mercado Pago."
      >
        <button
          className="btn btn-secondary"
          onClick={() => {
            pagamentos.atualizar();
            agenda.atualizar();
          }}
        >
          Atualizar lista
        </button>
      </CabecalhoPagina>
      <Aviso
        erro={pagamentos.erro || agenda.erro || operacao.erro}
        mensagem={operacao.mensagem}
        carregando={pagamentos.carregando || agenda.carregando}
      />
      <p>
        Ao retornar do checkout, consulte o status para confirmar o resultado. O
        retorno do navegador, por si só, não confirma o pagamento.
      </p>
      <div className="table-card">
        <table>
          <thead>
            <tr>
              <th>Atendimento</th>
              <th>Valor</th>
              <th>Pagamento</th>
              <th>Ações</th>
            </tr>
          </thead>
          <tbody>
            {itens.map((ag) => {
              const pagamento = porAgendamento.get(ag.id);
              const elegivel =
                ["PENDENTE", "CONFIRMADO"].includes(ag.status) &&
                new Date(ag.inicio_em) > new Date() &&
                (!pagamento ||
                  ["PENDENTE", "CRIANDO", "INDETERMINADO", "RECUSADO"].includes(
                    pagamento.status,
                  ));
              return (
                <tr key={ag.id}>
                  <td>
                    {ag.nome_pet} • {ag.nome_servico}
                    <small className="table-sub">
                      {dataHora(ag.inicio_em)}
                    </small>
                  </td>
                  <td>{moeda(ag.valor_contratado)}</td>
                  <td>
                    {pagamento
                      ? ROTULOS[pagamento.status] || pagamento.status
                      : "Não iniciado"}
                  </td>
                  <td>
                    <div className="row-actions">
                      {elegivel && (
                        <button
                          disabled={operacao.executando}
                          className="btn btn-primary"
                          onClick={() => pagar(ag)}
                        >
                          {pagamento ? "Continuar no checkout" : "Pagar online"}
                        </button>
                      )}
                      {pagamento && (
                        <button
                          disabled={operacao.executando}
                          className="btn btn-secondary"
                          onClick={() => consultar(pagamento)}
                        >
                          Consultar status
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </>
  );
}
