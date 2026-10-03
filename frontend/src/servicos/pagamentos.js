import api from "../api";
export const listarPagamentos = () => api.get("/pagamentos");
export const iniciarCheckout = (agendamento_id) =>
  api.post("/pagamentos/checkout", { agendamento_id });
export const consultarPagamento = (id) =>
  api.post(`/pagamentos/${id}/consultar`);
