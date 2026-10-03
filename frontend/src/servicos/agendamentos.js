import api from "../api";
export const listarAgendamentos = (params) =>
  api.get("/agendamentos/meus", { params });
export const consultarDisponibilidade = (params) =>
  api.get("/agendamentos/disponibilidade", { params });
export const reservar = (dados) => api.post("/agendamentos", dados);
export const alterarStatus = (id, status) =>
  api.patch(`/agendamentos/${id}/status`, { status });
export const remarcar = (id, inicio_em) =>
  api.patch(`/agendamentos/${id}/horario`, { inicio_em });
