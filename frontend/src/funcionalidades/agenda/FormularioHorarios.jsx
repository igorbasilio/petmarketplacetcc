import { useState } from "react";
const DIAS = [
  "Domingo",
  "Segunda-feira",
  "Terça-feira",
  "Quarta-feira",
  "Quinta-feira",
  "Sexta-feira",
  "Sábado",
];

export default function FormularioHorarios({ inicial, aoSalvar, executando }) {
  const [horarios, setHorarios] = useState(inicial || []);
  function alterar(indice, campo, valor) {
    setHorarios((itens) =>
      itens.map((item, posicao) =>
        posicao === indice ? { ...item, [campo]: valor } : item,
      ),
    );
  }
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        aoSalvar(horarios);
      }}
    >
      <p>
        Os atendimentos precisam caber inteiramente em um período ativo. Você
        pode cadastrar mais de um período por dia.
      </p>
      {horarios.map((item, indice) => (
        <div className="schedule-row" key={indice}>
          <label>
            Dia
            <select
              value={item.dia_semana}
              onChange={(e) =>
                alterar(indice, "dia_semana", Number(e.target.value))
              }
            >
              {DIAS.map((dia, valor) => (
                <option key={valor} value={valor}>
                  {dia}
                </option>
              ))}
            </select>
          </label>
          <label>
            Início
            <input
              type="time"
              required
              value={item.hora_inicio.slice(0, 5)}
              onChange={(e) => alterar(indice, "hora_inicio", e.target.value)}
            />
          </label>
          <label>
            Fim
            <input
              type="time"
              required
              value={item.hora_fim.slice(0, 5)}
              onChange={(e) => alterar(indice, "hora_fim", e.target.value)}
            />
          </label>
          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={item.ativo}
              onChange={(e) => alterar(indice, "ativo", e.target.checked)}
            />
            Ativo
          </label>
          <button
            type="button"
            className="btn btn-danger-ghost"
            onClick={() =>
              setHorarios((itens) => itens.filter((_, i) => i !== indice))
            }
          >
            Remover
          </button>
        </div>
      ))}
      <div className="row-actions">
        <button
          type="button"
          className="btn btn-secondary"
          onClick={() =>
            setHorarios((itens) => [
              ...itens,
              {
                dia_semana: 1,
                hora_inicio: "08:00",
                hora_fim: "18:00",
                ativo: true,
              },
            ])
          }
        >
          + Período
        </button>
        <button disabled={executando} className="btn btn-primary">
          Salvar horários
        </button>
      </div>
    </form>
  );
}
