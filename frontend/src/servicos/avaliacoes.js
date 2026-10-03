import api from "../api";
export const listarAvaliacoes = (params) =>
  api.get("/avaliacoes/minhas", { params });
export const avaliar = (dados) => api.post("/avaliacoes", dados);
