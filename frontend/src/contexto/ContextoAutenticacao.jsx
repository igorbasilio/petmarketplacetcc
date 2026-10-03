import { createContext, useContext, useEffect, useState } from "react";
import * as autenticacao from "../servicos/autenticacao";

const Contexto = createContext(null);
function usuarioSalvo() {
  try {
    return JSON.parse(localStorage.getItem("usuario") || "null");
  } catch {
    return null;
  }
}
export function ProvedorAutenticacao({ children }) {
  const [usuario, setUsuario] = useState(usuarioSalvo);
  const [carregando, setCarregando] = useState(true);
  const [erroSessao, setErroSessao] = useState("");
  function sair() {
    localStorage.removeItem("token");
    localStorage.removeItem("usuario");
    setUsuario(null);
  }
  useEffect(() => {
    window.addEventListener("sessao-expirada", sair);
    if (!localStorage.getItem("token")) {
      setCarregando(false);
    } else
      autenticacao
        .consultarSessao()
        .then(({ data }) => {
          setUsuario(data);
          localStorage.setItem("usuario", JSON.stringify(data));
        })
        .catch((erro) => {
          if (erro.response?.status === 401) sair();
          else
            setErroSessao(
              "Não foi possível verificar sua sessão. Confira a conexão e atualize a página.",
            );
        })
        .finally(() => setCarregando(false));
    return () => window.removeEventListener("sessao-expirada", sair);
  }, []);
  async function entrar(email, senha) {
    const { data } = await autenticacao.entrar({ email, senha });
    localStorage.setItem("token", data.token_acesso);
    localStorage.setItem("usuario", JSON.stringify(data.usuario));
    setUsuario(data.usuario);
    setErroSessao("");
    return data.usuario;
  }
  async function cadastrar(dados) {
    const { data } = await autenticacao.cadastrar(dados);
    return data;
  }
  return (
    <Contexto.Provider
      value={{ usuario, carregando, erroSessao, entrar, cadastrar, sair }}
    >
      {children}
    </Contexto.Provider>
  );
}
export const usarAutenticacao = () => useContext(Contexto);
