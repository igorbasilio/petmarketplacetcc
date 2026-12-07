import { useState } from "react";
import Campo from "../../componentes/Campo";
import Aviso from "../../componentes/Aviso";
import usarConsulta from "../../hooks/usarConsulta";
import { listarCategorias } from "../../servicos/catalogo";
import LocalizacaoPorEndereco from "./LocalizacaoPorEndereco";

export default function FiltrosServicos({ aoBuscar, carregando }) {
  const categorias = usarConsulta(listarCategorias);
  const [form, setForm] = useState({
    busca: "",
    categoria: "",
    preco_minimo: "",
    preco_maximo: "",
    nota_minima: "",
    raio_km: 20,
    latitude: "",
    longitude: "",
    dia: "",
  });
  const campo = (nome, valor) =>
    setForm((atual) => ({ ...atual, [nome]: valor }));
  function enviar(evento) {
    evento.preventDefault();
    aoBuscar(
      Object.fromEntries(
        Object.entries(form).filter(([, valor]) => valor !== ""),
      ),
    );
  }
  return (
    <section className="panel">
      <form className="form-grid" onSubmit={enviar}>
        <LocalizacaoPorEndereco
          localizada={form.latitude !== "" && form.longitude !== ""}
          aoLocalizar={(dados) =>
            setForm((atual) => ({
              ...atual,
              latitude: "",
              longitude: "",
              ...dados,
            }))
          }
        />
        <Campo
          rotulo="Serviço"
          valor={form.busca}
          aoAlterar={(v) => campo("busca", v)}
          placeholder="Ex.: banho"
          maxLength={120}
        />
        <label>
          Categoria
          <select
            value={form.categoria}
            onChange={(e) => campo("categoria", e.target.value)}
            disabled={categorias.carregando}
          >
            <option value="">
              {categorias.carregando
                ? "Carregando categorias..."
                : "Todas as categorias"}
            </option>
            {(categorias.dados || []).map((categoria) => (
              <option key={categoria} value={categoria}>
                {categoria}
              </option>
            ))}
          </select>
        </label>
        <Aviso erro={categorias.erro} />
        <Campo
          rotulo="Preço mínimo"
          tipo="number"
          valor={form.preco_minimo}
          aoAlterar={(v) => campo("preco_minimo", v)}
          min={0}
          step="0.01"
        />
        <Campo
          rotulo="Preço máximo"
          tipo="number"
          valor={form.preco_maximo}
          aoAlterar={(v) => campo("preco_maximo", v)}
          min={0}
          step="0.01"
        />
        <label>
          Avaliação mínima
          <select
            value={form.nota_minima}
            onChange={(e) => campo("nota_minima", e.target.value)}
          >
            <option value="">Todas</option>
            <option value="3">3 estrelas</option>
            <option value="4">4 estrelas</option>
            <option value="5">5 estrelas</option>
          </select>
        </label>
        <Campo
          rotulo="Disponível no dia"
          tipo="date"
          valor={form.dia}
          aoAlterar={(v) => campo("dia", v)}
        />
        <Campo
          rotulo="Raio de busca (km)"
          tipo="number"
          valor={form.raio_km}
          aoAlterar={(v) => campo("raio_km", v)}
          min={1}
          max={500}
        />
        <div className="row-actions full">
          <button className="btn btn-primary" disabled={carregando}>
            Buscar serviços
          </button>
        </div>
      </form>
    </section>
  );
}
