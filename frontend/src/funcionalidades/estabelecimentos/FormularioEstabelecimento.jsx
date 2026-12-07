import { useState } from "react";
import Campo from "../../componentes/Campo";
import Aviso from "../../componentes/Aviso";
import { consultarCep } from "../../servicos/localizacao";
import LocalizacaoPorEndereco from "../busca/LocalizacaoPorEndereco";

export default function FormularioEstabelecimento({
  inicial,
  aoSalvar,
  executando,
}) {
  const [form, setForm] = useState({
    nome_fantasia: inicial?.nome_fantasia || "",
    razao_social: inicial?.razao_social || "",
    tipo_estabelecimento: inicial?.tipo_estabelecimento || "Pet shop",
    telefone: inicial?.telefone || "",
    email_comercial: inicial?.email_comercial || "",
    descricao: inicial?.descricao || "",
    ativo: inicial?.ativo ?? true,
  });
  const [endereco, setEndereco] = useState({
    cep: inicial?.cep?.replace(/\D/g, "") || "",
    logradouro: inicial?.endereco || "",
    numero: "",
    complemento: "",
    bairro: "",
    cidade: inicial?.cidade || "",
    uf: inicial?.estado || "",
    latitude: inicial?.latitude || "",
    longitude: inicial?.longitude || "",
    ...Object.fromEntries(
      Object.entries(inicial?.endereco_detalhado || {}).map(
        ([chave, valor]) => [chave, valor ?? ""],
      ),
    ),
  });
  const [erro, setErro] = useState("");
  const [consultando, setConsultando] = useState(false);
  const campo = (nome, valor) =>
    setForm((atual) => ({ ...atual, [nome]: valor }));
  const local = (nome, valor) =>
    setEndereco((atual) => ({
      ...atual,
      ...(["cep", "logradouro", "numero", "bairro", "cidade", "uf"].includes(
        nome,
      )
        ? { latitude: "", longitude: "" }
        : {}),
      [nome]: valor,
    }));
  async function consultar(operacao) {
    setErro("");
    setConsultando(true);
    try {
      const dados = await operacao();
      setEndereco((atual) => ({
        ...atual,
        latitude: "",
        longitude: "",
        ...dados,
      }));
    } catch (falha) {
      setErro(falha.message);
    } finally {
      setConsultando(false);
    }
  }
  function enviar(evento) {
    evento.preventDefault();
    const dadosEndereco = Object.fromEntries(
      Object.entries(endereco).map(([chave, valor]) => [
        chave,
        valor === "" ? null : valor,
      ]),
    );
    dadosEndereco.cep = endereco.cep.replace(/\D/g, "");
    dadosEndereco.latitude =
      endereco.latitude === "" ? null : Number(endereco.latitude);
    dadosEndereco.longitude =
      endereco.longitude === "" ? null : Number(endereco.longitude);
    aoSalvar({
      ...form,
      email_comercial: form.email_comercial || null,
      endereco_detalhado: dadosEndereco,
    });
  }
  return (
    <form className="form-grid" onSubmit={enviar}>
      <Aviso erro={erro} />
      <Campo
        rotulo="Nome fantasia"
        valor={form.nome_fantasia}
        aoAlterar={(v) => campo("nome_fantasia", v)}
        required
        minLength={2}
        maxLength={150}
      />
      <Campo
        rotulo="Razão social"
        valor={form.razao_social}
        aoAlterar={(v) => campo("razao_social", v)}
        maxLength={180}
      />
      <Campo
        rotulo="Tipo de estabelecimento"
        valor={form.tipo_estabelecimento}
        aoAlterar={(v) => campo("tipo_estabelecimento", v)}
        required
        maxLength={80}
      />
      <Campo
        rotulo="Telefone comercial"
        valor={form.telefone}
        aoAlterar={(v) => campo("telefone", v)}
        required
        maxLength={20}
      />
      <Campo
        rotulo="E-mail comercial"
        tipo="email"
        valor={form.email_comercial}
        aoAlterar={(v) => campo("email_comercial", v)}
      />
      <Campo
        rotulo="CEP"
        valor={endereco.cep}
        aoAlterar={(v) => local("cep", v)}
        required
        maxLength={9}
      />
      <div className="row-actions full">
        <button
          type="button"
          disabled={consultando}
          className="btn btn-secondary"
          onClick={() => consultar(() => consultarCep(endereco.cep))}
        >
          Consultar CEP
        </button>
      </div>
      <Campo
        rotulo="Logradouro"
        valor={endereco.logradouro}
        aoAlterar={(v) => local("logradouro", v)}
        required
        maxLength={180}
      />
      <Campo
        rotulo="Número"
        valor={endereco.numero}
        aoAlterar={(v) => local("numero", v)}
        required
        maxLength={20}
      />
      <Campo
        rotulo="Complemento"
        valor={endereco.complemento}
        aoAlterar={(v) => local("complemento", v)}
        maxLength={100}
      />
      <Campo
        rotulo="Bairro"
        valor={endereco.bairro}
        aoAlterar={(v) => local("bairro", v)}
        required
        maxLength={100}
      />
      <Campo
        rotulo="Cidade"
        valor={endereco.cidade}
        aoAlterar={(v) => local("cidade", v)}
        required
        maxLength={100}
      />
      <Campo
        rotulo="UF"
        valor={endereco.uf}
        aoAlterar={(v) => local("uf", v.toUpperCase())}
        required
        pattern="[A-Z]{2}"
        maxLength={2}
      />
      <LocalizacaoPorEndereco
        endereco={[
          endereco.logradouro,
          endereco.numero,
          endereco.bairro,
          endereco.cidade,
          endereco.uf,
          endereco.cep,
        ]
          .filter(Boolean)
          .join(", ")}
        localizada={endereco.latitude !== "" && endereco.longitude !== ""}
        aoLocalizar={(dados) =>
          setEndereco((atual) => ({
            ...atual,
            latitude: "",
            longitude: "",
            ...dados,
          }))
        }
      />
      <p className="full">
        Localize o endereço para aparecer nas buscas por proximidade. Use a
        localização do dispositivo apenas se estiver no estabelecimento.
      </p>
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
        Estabelecimento ativo
      </label>
      <div className="modal-actions full">
        <button
          disabled={executando || consultando}
          className="btn btn-primary"
        >
          Salvar estabelecimento
        </button>
      </div>
    </form>
  );
}
