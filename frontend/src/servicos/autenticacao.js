import api from "../api";
export const entrar = (dados) => api.post("/autenticacao/login", dados);
export const cadastrar = (dados) => api.post("/autenticacao/cadastro", dados);
export const consultarSessao = () => api.get("/autenticacao/eu");
export const solicitarRecuperacao = (email) =>
  api.post("/autenticacao/recuperar-senha", { email });
export const redefinirSenha = (dados) =>
  api.post("/autenticacao/redefinir-senha", dados);
