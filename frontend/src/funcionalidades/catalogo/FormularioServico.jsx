import { useState } from "react";
import Campo from "../../componentes/Campo";

export default function FormularioServico({ inicial, aoSalvar, executando }) {
  const [form, setForm] = useState({
    nome: inicial?.nome || "",
    descricao: inicial?.descricao || "",
    categoria: inicial?.categoria || "Banho e tosa",
    preco: inicial?.preco || "",
    duracao_minutos: inicial?.duracao_minutos || 60,
    ativo: inicial?.ativo ?? true,
  });
  const campo = (nome, valor) =>
    setForm((atual) => ({ ...atual, [nome]: valor }));
  function enviar(e) {
    e.preventDefault();
    aoSalvar({
      ...form,
      preco: Number(form.preco),
      duracao_minutos: Number(form.duracao_minutos),
    });
  }
  return (
    <form onSubmit={enviar} className="form-grid">
      <Campo
        rotulo="Nome"
        valor={form.nome}
        aoAlterar={(v) => campo("nome", v)}
        required
        minLength={2}
        maxLength={120}
      />
      <Campo
        rotulo="Categoria"
        valor={form.categoria}
        aoAlterar={(v) => campo("categoria", v)}
        required
        maxLength={80}
      />
      <Campo
        rotulo="Preço (R$)"
        tipo="number"
        valor={form.preco}
        aoAlterar={(v) => campo("preco", v)}
        required
        step="0.01"
        min="0.01"
      />
      <Campo
        rotulo="Duração (minutos)"
        tipo="number"
        valor={form.duracao_minutos}
        aoAlterar={(v) => campo("duracao_minutos", v)}
        required
        min="1"
        max="1440"
      />
      <label className="full">
        Descrição
        <textarea
          value={form.descricao}
          onChange={(e) => campo("descricao", e.target.value)}
          maxLength={5000}
        />
      </label>
      <label className="checkbox-label">
        <input
          type="checkbox"
          checked={form.ativo}
          onChange={(e) => campo("ativo", e.target.checked)}
        />
        Serviço ativo
      </label>
      <div className="modal-actions full">
        <button disabled={executando} className="btn btn-primary">
          Salvar serviço
        </button>
      </div>
    </form>
  );
}
