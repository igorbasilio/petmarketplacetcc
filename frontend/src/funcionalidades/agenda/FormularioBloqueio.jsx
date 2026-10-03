import { useState } from "react";
import Campo from "../../componentes/Campo";

export default function FormularioBloqueio({ aoSalvar, executando }) {
  const [inicio, setInicio] = useState("");
  const [fim, setFim] = useState("");
  const [motivo, setMotivo] = useState("");
  function enviar(e) {
    e.preventDefault();
    aoSalvar({
      inicio_em: new Date(inicio).toISOString(),
      fim_em: new Date(fim).toISOString(),
      motivo,
    });
  }
  return (
    <form className="form-grid" onSubmit={enviar}>
      <Campo
        rotulo="Início do bloqueio"
        tipo="datetime-local"
        valor={inicio}
        aoAlterar={setInicio}
        required
      />
      <Campo
        rotulo="Fim do bloqueio"
        tipo="datetime-local"
        valor={fim}
        aoAlterar={setFim}
        required
        min={inicio || undefined}
      />
      <Campo
        rotulo="Motivo"
        valor={motivo}
        aoAlterar={setMotivo}
        maxLength={500}
        className="full"
      />
      <div className="modal-actions full">
        <button disabled={executando} className="btn btn-primary">
          Bloquear período
        </button>
      </div>
    </form>
  );
}
