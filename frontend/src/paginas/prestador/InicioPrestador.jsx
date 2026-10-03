import { useState } from "react";
import { Link } from "react-router-dom";
import { usarEstabelecimento } from "../../contexto/ContextoEstabelecimento";
import { consultarIndicadores } from "../../servicos/indicadores";
import usarConsulta from "../../hooks/usarConsulta";
import Aviso from "../../componentes/Aviso";
import CabecalhoPagina from "../../componentes/CabecalhoPagina";
import SeletorEstabelecimento from "../../componentes/SeletorEstabelecimento";
import CartoesIndicadores from "../../funcionalidades/indicadores/CartoesIndicadores";
import { dataLocal, rotuloStatus } from "../../utilitarios";

export default function InicioPrestador() {
  const { selecionado } = usarEstabelecimento();
  const hoje = dataLocal();
  const [inicio, setInicio] = useState(hoje.slice(0, 8) + "01");
  const [fim, setFim] = useState(hoje);
  const consulta = usarConsulta(
    consultarIndicadores,
    { inicio, fim, estabelecimento_id: selecionado?.id },
    !!selecionado,
  );
  return (
    <>
      <CabecalhoPagina
        titulo="Indicadores"
        descricao="Resultados dos atendimentos no período selecionado."
      />
      <SeletorEstabelecimento />
      <section className="panel form-grid">
        <label>
          Início
          <input
            type="date"
            value={inicio}
            onChange={(e) => setInicio(e.target.value)}
            required
          />
        </label>
        <label>
          Fim
          <input
            type="date"
            value={fim}
            min={inicio}
            onChange={(e) => setFim(e.target.value)}
            required
          />
        </label>
      </section>
      <Aviso erro={consulta.erro} carregando={consulta.carregando} />
      {consulta.dados && (
        <>
          <CartoesIndicadores dados={consulta.dados} />
          <section className="panel">
            <h2>Atendimentos por status</h2>
            {Object.entries(consulta.dados.por_status).map(
              ([status, quantidade]) => (
                <div className="chart-row" key={status}>
                  <span>{rotuloStatus[status]}</span>
                  <progress
                    max={Math.max(consulta.dados.total_agendamentos, 1)}
                    value={quantidade}
                  />
                  <strong>{quantidade}</strong>
                </div>
              ),
            )}
            <p>
              Os valores usam o preço contratado dos atendimentos concluídos,
              considerando a data de início de cada atendimento. Pagamentos e
              estornos podem ter datas diferentes.
            </p>
          </section>
        </>
      )}
      <div className="cards-grid">
        {[
          ["/prestador/estabelecimento", "Estabelecimentos"],
          ["/prestador/servicos", "Catálogo de serviços"],
          ["/prestador/disponibilidade", "Horários e bloqueios"],
        ].map(([destino, rotulo]) => (
          <Link key={destino} className="action-card" to={destino}>
            <h3>{rotulo}</h3>
            <p>Gerenciar</p>
          </Link>
        ))}
      </div>
    </>
  );
}
