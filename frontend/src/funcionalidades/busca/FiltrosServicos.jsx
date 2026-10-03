import { useState } from "react";
import Campo from "../../componentes/Campo";
import Aviso from "../../componentes/Aviso";
import { obterLocalizacao } from "../../servicos/localizacao";

export default function FiltrosServicos({ aoBuscar, carregando }) {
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
  const [erro, setErro] = useState("");
  const [localizando, setLocalizando] = useState(false);
  const campo = (nome, valor) =>
    setForm((atual) => ({ ...atual, [nome]: valor }));
  async function localizar() {
    setErro("");
    setLocalizando(true);
    try {
      const coordenadas = await obterLocalizacao();
      setForm((atual) => ({ ...atual, ...coordenadas }));
    } catch (falha) {
      setErro(falha.message);
    } finally {
      setLocalizando(false);
    }
  }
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
      <Aviso erro={erro} />
      <form className="form-grid" onSubmit={enviar}>
        <Campo
          rotulo="Serviço"
          valor={form.busca}
          aoAlterar={(v) => campo("busca", v)}
          placeholder="Ex.: banho"
          maxLength={120}
        />
        <Campo
          rotulo="Categoria"
          valor={form.categoria}
          aoAlterar={(v) => campo("categoria", v)}
          placeholder="Ex.: Banho e tosa"
          maxLength={80}
        />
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
          rotulo="Latitude"
          tipo="number"
          valor={form.latitude}
          aoAlterar={(v) => campo("latitude", v)}
          min={-90}
          max={90}
          step="any"
        />
        <Campo
          rotulo="Longitude"
          tipo="number"
          valor={form.longitude}
          aoAlterar={(v) => campo("longitude", v)}
          min={-180}
          max={180}
          step="any"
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
          <button
            className="btn btn-secondary"
            type="button"
            disabled={localizando}
            onClick={localizar}
          >
            Usar minha localização
          </button>
          <button
            className="btn btn-primary"
            disabled={carregando || localizando}
          >
            Buscar serviços
          </button>
        </div>
      </form>
    </section>
  );
}
