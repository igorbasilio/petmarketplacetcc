import api from "../api";
export const listarNotificacoes = () => api.get("/notificacoes");
export const marcarNotificacaoLida = (id) =>
  api.patch(`/notificacoes/${id}/lida`);

export const consultarResumoNotificacoes = () =>
  api.get("/notificacoes/resumo");

export const marcarTodasNotificacoesLidas = () =>
  api.patch("/notificacoes/lidas");
