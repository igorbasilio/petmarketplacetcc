import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
  timeout: 20000,
});
api.interceptors.request.use((configuracao) => {
  const token = localStorage.getItem("token");
  if (token) configuracao.headers.Authorization = `Bearer ${token}`;
  return configuracao;
});
api.interceptors.response.use(
  (resposta) => resposta,
  (erro) => {
    if (
      erro.response?.status === 401 &&
      !erro.config?.url?.includes("/login")
    ) {
      window.dispatchEvent(new Event("sessao-expirada"));
    }
    return Promise.reject(erro);
  },
);
export default api;
