import { useState } from "react";
import { usarAutenticacao } from "../contexto/ContextoAutenticacao";
import { usarEstabelecimento } from "../contexto/ContextoEstabelecimento";
import { listarAgendamentos, alterarStatus } from "../servicos/agendamentos";
import usarConsulta from "../hooks/usarConsulta";
import usarOperacao from "../hooks/usarOperacao";
import Aviso from "../componentes/Aviso";
import CabecalhoPagina from "../componentes/CabecalhoPagina";
import SeletorEstabelecimento from "../componentes/SeletorEstabelecimento";
import EstadoVazio from "../componentes/EstadoVazio";
import TabelaAgendamentos from "../funcionalidades/agenda/TabelaAgendamentos";
import ModalRemarcacao from "../funcionalidades/agenda/ModalRemarcacao";
import ModalAvaliacao from "../funcionalidades/avaliacoes/ModalAvaliacao";
import { rotuloStatus, dataLocal } from "../utilitarios";

export default function Agendamentos() {
  const { usuario } = usarAutenticacao();
  const { selecionado } = usarEstabelecimento();
  const tutor = usuario.tipo === "TUTOR";
  const consulta = usarConsulta(
    listarAgendamentos,
    tutor ? {} : { estabelecimento_id: selecionado?.id },
    tutor || !!selecionado,
  );
  const operacao = usarOperacao();
  const [status, setStatus] = useState("");
  const [dia, setDia] = useState("");
  const [remarcando, setRemarcando] = useState(null);
  const [avaliando, setAvaliando] = useState(null);
  const itens = (consulta.dados || []).filter(
    (item) =>
      (!status || item.status === status) &&
      (!dia || dataLocal(item.inicio_em) === dia),
  );
  async function mudar(item, novo) {
    if (
      novo === "CANCELADO" &&
      !confirm(
        "Cancelar este agendamento? Pagamentos aprovados serão encaminhados para estorno.",
      )
    )
      return;
    if (
      await operacao.executar(
        () => alterarStatus(item.id, novo),
        "Agendamento atualizado.",
      )
    )
      consulta.atualizar();
  }
  return (
    <>
      <CabecalhoPagina
        titulo={tutor ? "Meus agendamentos" : "Agenda de atendimentos"}
        descricao="Acompanhe, confirme e atualize os atendimentos."
      >
        <button className="btn btn-secondary" onClick={consulta.atualizar}>
          Atualizar agenda
        </button>
      </CabecalhoPagina>
      {!tutor && <SeletorEstabelecimento />}
      <div className="panel form-grid">
        <label>
          Status
          <select value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">Todos</option>
            {Object.entries(rotuloStatus).map(([codigo, rotulo]) => (
              <option key={codigo} value={codigo}>
                {rotulo}
              </option>
            ))}
          </select>
        </label>
        <label>
          Dia
          <input
            type="date"
            value={dia}
            onChange={(e) => setDia(e.target.value)}
          />
        </label>
      </div>
      <Aviso
        erro={consulta.erro || operacao.erro}
        mensagem={operacao.mensagem}
        carregando={consulta.carregando}
      />
      {!consulta.carregando && !consulta.erro && itens.length === 0 && (
        <EstadoVazio
          titulo="Nenhum agendamento encontrado"
          texto="Os atendimentos aparecerão aqui conforme os filtros."
        />
      )}
      {!!itens.length && (
        <TabelaAgendamentos
          itens={itens}
          tutor={tutor}
          executando={operacao.executando}
          aoStatus={mudar}
          aoRemarcar={setRemarcando}
          aoAvaliar={setAvaliando}
        />
      )}
      {remarcando && (
        <ModalRemarcacao
          agendamento={remarcando}
          aoFechar={() => setRemarcando(null)}
          aoConcluir={() => {
            setRemarcando(null);
            consulta.atualizar();
          }}
        />
      )}
      {avaliando && (
        <ModalAvaliacao
          agendamento={avaliando}
          aoFechar={() => setAvaliando(null)}
          aoConcluir={() => {
            setAvaliando(null);
            consulta.atualizar();
          }}
        />
      )}
    </>
  );
}
