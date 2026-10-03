import { useState } from "react";
import Campo from "../../componentes/Campo";

export default function FormularioPet({ inicial, aoSalvar, executando }) {
  const [form, setForm] = useState({
    nome: inicial?.nome || "",
    especie: inicial?.especie || "",
    raca: inicial?.raca || "",
    data_nascimento: inicial?.data_nascimento?.slice(0, 10) || "",
    peso: inicial?.peso || "",
    sexo: inicial?.sexo || "",
    alergias: inicial?.alergias || "",
    observacoes_medicas: inicial?.observacoes_medicas || "",
    ativo: inicial?.ativo ?? true,
  });
  const campo = (nome, valor) =>
    setForm((atual) => ({ ...atual, [nome]: valor }));
  function enviar(evento) {
    evento.preventDefault();
    aoSalvar({
      ...form,
      peso: form.peso ? Number(form.peso) : null,
      data_nascimento: form.data_nascimento
        ? `${form.data_nascimento}T00:00:00-03:00`
        : null,
    });
  }
  return (
    <form className="form-grid" onSubmit={enviar}>
      <Campo
        rotulo="Nome"
        valor={form.nome}
        aoAlterar={(v) => campo("nome", v)}
        maxLength={100}
        required
      />
      <Campo
        rotulo="Espécie"
        valor={form.especie}
        aoAlterar={(v) => campo("especie", v)}
        maxLength={60}
        required
      />
      <Campo
        rotulo="Raça"
        valor={form.raca}
        aoAlterar={(v) => campo("raca", v)}
        maxLength={100}
      />
      <Campo
        rotulo="Nascimento"
        tipo="date"
        valor={form.data_nascimento}
        aoAlterar={(v) => campo("data_nascimento", v)}
      />
      <Campo
        rotulo="Peso (kg)"
        tipo="number"
        valor={form.peso}
        aoAlterar={(v) => campo("peso", v)}
        min="0.01"
        max="99999"
        step="0.01"
      />
      <label>
        Sexo
        <select
          value={form.sexo}
          onChange={(e) => campo("sexo", e.target.value)}
        >
          <option value="">Não informado</option>
          <option>Macho</option>
          <option>Fêmea</option>
        </select>
      </label>
      <label className="full">
        Alergias (separadas por ponto e vírgula)
        <textarea
          value={form.alergias}
          onChange={(e) => campo("alergias", e.target.value)}
          maxLength={5000}
        />
      </label>
      <label className="full">
        Observações médicas
        <textarea
          value={form.observacoes_medicas}
          onChange={(e) => campo("observacoes_medicas", e.target.value)}
          maxLength={5000}
        />
      </label>
      <label className="checkbox-label">
        <input
          type="checkbox"
          checked={form.ativo}
          onChange={(e) => campo("ativo", e.target.checked)}
        />
        Pet ativo
      </label>
      <div className="modal-actions full">
        <button disabled={executando} className="btn btn-primary">
          Salvar pet
        </button>
      </div>
    </form>
  );
}
