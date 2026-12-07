import api from "../api";
export const listarUrgencias = () => api.get("/urgencias");
export const criarUrgencia = (dados) => api.post("/urgencias", dados);
export const encerrarUrgencia = (id) => api.patch(`/urgencias/${id}/encerrar`);
