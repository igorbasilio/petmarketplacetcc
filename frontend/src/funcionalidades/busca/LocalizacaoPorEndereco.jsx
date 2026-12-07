import { useRef, useState } from "react";
import Campo from "../../componentes/Campo";
import Aviso from "../../componentes/Aviso";
import {
  consultarLocalizacao,
  obterLocalizacao,
} from "../../servicos/localizacao";

export default function LocalizacaoPorEndereco({
  aoLocalizar,
  endereco,
  localizada = false,
}) {
  const [consulta, setConsulta] = useState("");
  const [resposta, setResposta] = useState(null);
  const [selecao, setSelecao] = useState(null);
  const [erro, setErro] = useState("");
  const [ocupada, setOcupada] = useState(false);
  const consultaAtual = endereco ?? consulta;
  const consultaRef = useRef(consultaAtual);
  consultaRef.current = consultaAtual;
  const resultados = resposta?.consulta === consultaAtual ? resposta.itens : [];

  function aplicar(item, origem) {
    aoLocalizar({
      latitude: Number(Number(item.latitude).toFixed(6)),
      longitude: Number(Number(item.longitude).toFixed(6)),
    });
    setSelecao({ consulta: origem, descricao: item.descricao });
  }

  function alterarConsulta(valor) {
    setConsulta(valor);
    setResposta(null);
    setSelecao(null);
    setErro("");
    aoLocalizar(null);
  }

  async function localizar(porEndereco) {
    const origem = consultaAtual;
    setOcupada(true);
    setErro("");
    setResposta(null);
    setSelecao(null);
    aoLocalizar(null);
    try {
      if (porEndereco) {
        const { data } = await consultarLocalizacao(origem.trim());
        if (consultaRef.current !== origem) return;
        setResposta({ consulta: origem, itens: data });
        if (data.length === 1) aplicar(data[0], origem);
      } else {
        const ponto = await obterLocalizacao();
        if (consultaRef.current === origem)
          aplicar(
            { ...ponto, descricao: "Localização do dispositivo definida." },
            origem,
          );
      }
    } catch (falha) {
      if (consultaRef.current === origem)
        setErro(falha.response?.data?.detail || falha.message);
    } finally {
      setOcupada(false);
    }
  }
  return (
    <div className="full location-picker">
      {endereco === undefined && (
        <Campo
          rotulo="CEP ou endereço"
          valor={consulta}
          aoAlterar={alterarConsulta}
          maxLength={220}
          placeholder="CEP ou rua, cidade e UF"
        />
      )}
      <div className="row-actions">
        <button
          type="button"
          className="btn btn-secondary"
          disabled={ocupada || consultaAtual.trim().length < 3}
          onClick={() => localizar(true)}
        >
          Localizar endereço
        </button>
        <button
          type="button"
          className="btn btn-secondary"
          disabled={ocupada}
          onClick={() => localizar(false)}
        >
          Usar minha localização
        </button>
      </div>
      <Aviso erro={erro} carregando={ocupada} />
      {resultados.length > 1 && (
        <label>
          Endereço encontrado
          <select
            defaultValue=""
            onChange={(e) =>
              aplicar(resultados[Number(e.target.value)], consultaAtual)
            }
          >
            <option value="" disabled>
              Selecione o endereço correto
            </option>
            {resultados.map((item, i) => (
              <option value={i} key={i}>
                {item.descricao}
              </option>
            ))}
          </select>
        </label>
      )}
      {localizada && (
        <p className="muted" role="status">
          {selecao?.consulta === consultaAtual && selecao.descricao
            ? selecao.descricao
            : "Localização definida."}
        </p>
      )}
      <small>
        Endereços: BrasilAPI e{" "}
        <a
          href="https://www.openstreetmap.org/copyright"
          target="_blank"
          rel="noreferrer"
        >
          OpenStreetMap
        </a>
        .
      </small>
    </div>
  );
}
