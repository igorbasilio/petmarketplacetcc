import { useState } from "react";
import Campo from "../../componentes/Campo";
import Aviso from "../../componentes/Aviso";
import LocalizacaoPorEndereco from "../busca/LocalizacaoPorEndereco";
export default function FormularioUrgencia({
  pets,
  aoEnviar,
  executando,
  telefone = "",
}) {
  const [form, setForm] = useState({
    pet_id: pets.find((p) => p.ativo)?.id || "",
    descricao: "",
    telefone_contato: telefone,
    latitude: "",
    longitude: "",
    raio_km: 20,
  });
  const [erro, setErro] = useState("");
  function campo(k, v) {
    setForm((a) => ({ ...a, [k]: v }));
  }
  async function enviar(e) {
    e.preventDefault();
    if (form.latitude === "" || form.longitude === "") {
      setErro(
        "Localize o endereço ou use a localização do dispositivo antes de enviar.",
      );
      return;
    }
    setErro("");
    const dados = {
      ...form,
      pet_id: Number(form.pet_id),
      latitude: Number(Number(form.latitude).toFixed(6)),
      longitude: Number(Number(form.longitude).toFixed(6)),
      raio_km: Number(form.raio_km),
    };
    const nome = "urgencia:" + JSON.stringify(dados);
    let chave = sessionStorage.getItem(nome);
    if (!chave) {
      chave = crypto.randomUUID();
      sessionStorage.setItem(nome, chave);
    }
    if (await aoEnviar({ ...dados, chave_operacao: chave }))
      sessionStorage.removeItem(nome);
  }
  return (
    <form className="form-grid" onSubmit={enviar}>
      <Aviso erro={erro} />
      <label>
        Pet
        <select
          value={form.pet_id}
          required
          onChange={(e) => campo("pet_id", e.target.value)}
        >
          <option value="">Selecione</option>
          {pets
            .filter((p) => p.ativo)
            .map((p) => (
              <option key={p.id} value={p.id}>
                {p.nome}
              </option>
            ))}
        </select>
      </label>
      <Campo
        rotulo="Telefone para contato"
        tipo="tel"
        valor={form.telefone_contato}
        aoAlterar={(v) => campo("telefone_contato", v)}
        minLength={8}
        maxLength={20}
        required
      />
      <label className="full">
        Descrição da solicitação
        <textarea
          value={form.descricao}
          onChange={(e) => campo("descricao", e.target.value)}
          minLength={10}
          maxLength={2000}
          required
        />
      </label>
      <LocalizacaoPorEndereco
        localizada={form.latitude !== "" && form.longitude !== ""}
        aoLocalizar={(dados) => {
          setForm((a) => ({ ...a, latitude: "", longitude: "", ...dados }));
          setErro("");
        }}
      />
      <Campo
        rotulo="Raio do alerta (km)"
        tipo="number"
        valor={form.raio_km}
        aoAlterar={(v) => campo("raio_km", v)}
        min={1}
        max={100}
        required
      />
      <p className="full">
        A solicitação fica aberta por duas horas. Os prestadores ativos com
        estabelecimento localizado nesse raio receberão seu pedido e telefone de
        contato.
      </p>
      <div className="modal-actions full">
        <button className="btn btn-primary" disabled={executando}>
          Enviar solicitação
        </button>
      </div>
    </form>
  );
}
