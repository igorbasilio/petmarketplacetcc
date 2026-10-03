import { createContext, useContext, useEffect, useState } from "react";
import { usarAutenticacao } from "./ContextoAutenticacao";
import usarConsulta from "../hooks/usarConsulta";
import { listarEstabelecimentos } from "../servicos/estabelecimentos";

const Contexto = createContext(null);
export function ProvedorEstabelecimento({ children }) {
  const { usuario } = usarAutenticacao();
  const chave = `estabelecimento:${usuario?.id}`;
  const [idSelecionado, setIdSelecionado] = useState(
    () => Number(localStorage.getItem(chave)) || null,
  );
  const consulta = usarConsulta(
    listarEstabelecimentos,
    {},
    usuario?.tipo === "PRESTADOR",
  );
  const estabelecimentos = consulta.dados || [];
  const selecionado =
    estabelecimentos.find((item) => item.id === idSelecionado) ||
    estabelecimentos[0] ||
    null;
  useEffect(() => {
    setIdSelecionado(Number(localStorage.getItem(chave)) || null);
  }, [chave]);
  function selecionar(id) {
    setIdSelecionado(Number(id));
    localStorage.setItem(chave, id);
  }
  return (
    <Contexto.Provider
      value={{ ...consulta, estabelecimentos, selecionado, selecionar }}
    >
      {children}
    </Contexto.Provider>
  );
}
export const usarEstabelecimento = () => useContext(Contexto);
