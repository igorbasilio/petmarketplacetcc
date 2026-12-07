import { useCallback, useEffect, useRef, useState } from "react";
import { erroApi } from "../utilitarios";

/** Ignora respostas antigas quando filtros mudam ou o componente desmonta. */
export default function usarConsulta(
  buscar,
  parametros = {},
  habilitada = true,
) {
  const [dados, setDados] = useState(null);
  const [carregando, setCarregando] = useState(false);
  const [erro, setErro] = useState("");
  const versao = useRef(0);
  const chave = JSON.stringify(parametros);
  const atualizar = useCallback(
    async (silenciosa = false) => {
      const atual = ++versao.current;
      if (!habilitada) {
        setDados(null);
        setCarregando(false);
        return;
      }
      if (!silenciosa) setCarregando(true);
      setErro("");
      try {
        const resposta = await buscar(JSON.parse(chave));
        if (atual === versao.current) setDados(resposta.data);
      } catch (falha) {
        if (atual === versao.current) setErro(erroApi(falha));
      } finally {
        if (atual === versao.current) setCarregando(false);
      }
    },
    [buscar, chave, habilitada],
  );
  useEffect(() => {
    setDados(null);
    atualizar();
    return () => {
      versao.current += 1;
    };
  }, [atualizar]);
  useEffect(() => {
    const revalidar = () => {
      if (!document.hidden) atualizar(true);
    };
    window.addEventListener("focus", revalidar);
    window.addEventListener("notificacoes-atualizadas", revalidar);
    return () => {
      window.removeEventListener("focus", revalidar);
      window.removeEventListener("notificacoes-atualizadas", revalidar);
    };
  }, [atualizar]);
  return { dados, carregando, erro, atualizar };
}
