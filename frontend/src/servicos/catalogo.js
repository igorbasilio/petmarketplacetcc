import api from "../api";
export const listarCategorias = () => api.get("/servicos/categorias");
export const buscarServicos = (params) => api.get("/servicos", { params });
export const listarMeusServicos = (params) =>
  api.get("/servicos/meus", { params });
export const salvarServico = (dados, id) =>
  id ? api.put(`/servicos/${id}`, dados) : api.post("/servicos", dados);
export const removerServico = (id) => api.delete(`/servicos/${id}`);
