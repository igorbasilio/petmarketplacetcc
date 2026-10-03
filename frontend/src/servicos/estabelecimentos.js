import api from "../api";
export const listarEstabelecimentos = () => api.get("/estabelecimentos/meus");
export const salvarEstabelecimento = (dados, id) =>
  id
    ? api.put(`/estabelecimentos/${id}`, dados)
    : api.post("/estabelecimentos", dados);
export const listarHorarios = (id) =>
  api.get(`/estabelecimentos/${id}/horarios`);
export const salvarHorarios = (id, horarios) =>
  api.put(`/estabelecimentos/${id}/horarios`, { horarios });
export const listarBloqueios = (id) =>
  api.get(`/estabelecimentos/${id}/bloqueios`);
export const criarBloqueio = (id, dados) =>
  api.post(`/estabelecimentos/${id}/bloqueios`, dados);
export const removerBloqueio = (id, bloqueioId) =>
  api.delete(`/estabelecimentos/${id}/bloqueios/${bloqueioId}`);
