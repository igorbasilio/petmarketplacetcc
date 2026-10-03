import { useRef, useState } from "react";
import { erroApi } from "../utilitarios";

/** Impede envio duplo; falhas nunca são apresentadas como sucesso. */
export default function usarOperacao() {
  const bloqueada = useRef(false);
  const [executando, setExecutando] = useState(false);
  const [erro, setErro] = useState("");
  const [mensagem, setMensagem] = useState("");
  async function executar(operacao, sucesso = "") {
    if (bloqueada.current) return false;
    bloqueada.current = true;
    setExecutando(true);
    setErro("");
    setMensagem("");
    try {
      await operacao();
      setMensagem(sucesso);
      return true;
    } catch (falha) {
      setErro(erroApi(falha));
      return false;
    } finally {
      bloqueada.current = false;
      setExecutando(false);
    }
  }
  return { executar, executando, erro, mensagem, setErro };
}
