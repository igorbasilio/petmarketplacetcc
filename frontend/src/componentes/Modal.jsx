import { useEffect, useRef, useId } from "react";

export default function Modal({ titulo, aberto, aoFechar, children }) {
  const dialogo = useRef(null);
  const tituloId = useId();
  useEffect(() => {
    const elemento = dialogo.current;
    if (aberto && elemento && !elemento.open) elemento.showModal();
    if (!aberto && elemento?.open) elemento.close();
  }, [aberto]);
  if (!aberto) return null;
  return (
    <dialog
      ref={dialogo}
      className="modal-card"
      aria-labelledby={tituloId}
      onCancel={(evento) => {
        evento.preventDefault();
        aoFechar();
      }}
    >
      <div className="modal-header">
        <h3 id={tituloId}>{titulo}</h3>
        <button
          type="button"
          className="icon-button"
          aria-label="Fechar"
          onClick={aoFechar}
        >
          ×
        </button>
      </div>
      {children}
    </dialog>
  );
}
