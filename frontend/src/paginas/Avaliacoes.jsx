import { useState } from "react";
import { usarAutenticacao } from "../contexto/ContextoAutenticacao";
import { usarEstabelecimento } from "../contexto/ContextoEstabelecimento";
import { listarAvaliacoes } from "../servicos/avaliacoes";
import { listarAgendamentos } from "../servicos/agendamentos";
import usarConsulta from "../hooks/usarConsulta";
import Aviso from "../componentes/Aviso";
import CabecalhoPagina from "../componentes/CabecalhoPagina";
import SeletorEstabelecimento from "../componentes/SeletorEstabelecimento";
import EstadoVazio from "../componentes/EstadoVazio";
import ModalAvaliacao from "../funcionalidades/avaliacoes/ModalAvaliacao";
import { dataHora } from "../utilitarios";

export default function Avaliacoes() {
  const { usuario } = usarAutenticacao();
  const { selecionado } = usarEstabelecimento();
  const tutor = usuario.tipo === "TUTOR";
  const consulta = usarConsulta(
    listarAvaliacoes,
    tutor ? {} : { estabelecimento_id: selecionado?.id },
    tutor || !!selecionado,
  );
  const agenda = usarConsulta(listarAgendamentos, {}, tutor);
  const [avaliando, setAvaliando] = useState(null);
  const pendentes =
    agenda.dados?.filter(
      (item) => item.status === "CONCLUIDO" && !item.avaliacao_id,
    ) || [];
  return (
    <>
      <CabecalhoPagina
        titulo="Avaliações"
        descricao={
          tutor
            ? "Avalie seus atendimentos concluídos."
            : "Comentários recebidos dos tutores."
        }
      />
      {!tutor && <SeletorEstabelecimento />}
      <Aviso
        erro={consulta.erro || agenda.erro}
        carregando={consulta.carregando}
      />
      {!!pendentes.length && (
        <section className="panel">
          <h2>Atendimentos para avaliar</h2>
          {pendentes.map((item) => (
            <div className="review-row" key={item.id}>
              <span>
                {item.nome_pet} • {item.nome_servico} •{" "}
                {dataHora(item.inicio_em)}
              </span>
              <button
                className="btn btn-primary"
                onClick={() => setAvaliando(item)}
              >
                Avaliar
              </button>
            </div>
          ))}
        </section>
      )}
      {consulta.dados?.length === 0 && (
        <EstadoVazio
          titulo="Nenhuma avaliação registrada"
          texto="As avaliações aparecem após a conclusão dos atendimentos."
        />
      )}
      <div className="cards-grid">
        {consulta.dados?.map((item) => (
          <article className="panel" key={item.id}>
            <strong>{item.nota} ★</strong>
            <p>{item.comentario || "Avaliação sem comentário."}</p>
            <small>
              Atendimento #{item.agendamento_id} • {dataHora(item.criado_em)}
            </small>
          </article>
        ))}
      </div>
      {avaliando && (
        <ModalAvaliacao
          agendamento={avaliando}
          aoFechar={() => setAvaliando(null)}
          aoConcluir={() => {
            setAvaliando(null);
            agenda.atualizar();
            consulta.atualizar();
          }}
        />
      )}
    </>
  );
}
