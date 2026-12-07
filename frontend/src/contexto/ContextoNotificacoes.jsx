import { createContext, useContext, useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { consultarResumoNotificacoes } from "../servicos/notificacoes";
const Contexto = createContext({ naoLidas: 0, atualizar: () => {} });
export function ProvedorNotificacoes({ children }) {
  const [naoLidas, setNaoLidas] = useState(0);
  const [aviso, setAviso] = useState(null);
  const atualizarRef = useRef(() => {});
  useEffect(() => {
    let ativa = true,
      ocupada = false,
      ultimoId = null;
    async function atualizar() {
      if (ocupada || document.hidden) return;
      ocupada = true;
      try {
        const { data } = await consultarResumoNotificacoes();
        if (!ativa) return;
        setNaoLidas(data.nao_lidas);
        if (ultimoId !== null && data.ultima_id > ultimoId) {
          setAviso(data.ultima_titulo);
          window.dispatchEvent(new Event("notificacoes-atualizadas"));
        }
        ultimoId = data.ultima_id;
      } catch {
        /* A página de notificações permite consultar erros e tentar novamente. */
      } finally {
        ocupada = false;
      }
    }
    atualizarRef.current = atualizar;
    atualizar();
    const intervalo = setInterval(atualizar, 5000);
    window.addEventListener("focus", atualizar);
    document.addEventListener("visibilitychange", atualizar);
    return () => {
      ativa = false;
      clearInterval(intervalo);
      window.removeEventListener("focus", atualizar);
      document.removeEventListener("visibilitychange", atualizar);
    };
  }, []);
  useEffect(() => {
    if (!aviso) return;
    const t = setTimeout(() => setAviso(null), 10000);
    return () => clearTimeout(t);
  }, [aviso]);
  return (
    <Contexto.Provider
      value={{ naoLidas, atualizar: () => atualizarRef.current() }}
    >
      {aviso && (
        <div className="notification-toast" role="status">
          {aviso}{" "}
          <Link to="/notificacoes" onClick={() => setAviso(null)}>
            Ver notificações
          </Link>
          <button
            type="button"
            aria-label="Fechar aviso"
            onClick={() => setAviso(null)}
          >
            ×
          </button>
        </div>
      )}
      {children}
    </Contexto.Provider>
  );
}
export const usarNotificacoes = () => useContext(Contexto);
