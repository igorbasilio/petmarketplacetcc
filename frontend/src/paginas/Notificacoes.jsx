import { useEffect } from "react";
import { Link } from "react-router-dom";
import { usarNotificacoes } from "../contexto/ContextoNotificacoes";
import {
  listarNotificacoes,
  marcarNotificacaoLida,
  marcarTodasNotificacoesLidas,
} from "../servicos/notificacoes";
import usarConsulta from "../hooks/usarConsulta";
import usarOperacao from "../hooks/usarOperacao";
import Aviso from "../componentes/Aviso";
import CabecalhoPagina from "../componentes/CabecalhoPagina";
import EstadoVazio from "../componentes/EstadoVazio";
import { dataHora } from "../utilitarios";

export default function Notificacoes() {
  const resumo = usarNotificacoes();
  const consulta = usarConsulta(listarNotificacoes);
  const operacao = usarOperacao();
  useEffect(() => {
    const intervalo = setInterval(() => {
      if (!document.hidden) consulta.atualizar(true);
    }, 5000);
    return () => clearInterval(intervalo);
  }, [consulta.atualizar]);
  async function ler(item) {
    if (await operacao.executar(() => marcarNotificacaoLida(item.id))) {
      consulta.atualizar(true);
      resumo.atualizar();
    }
  }
  async function lerTodas() {
    if (await operacao.executar(marcarTodasNotificacoesLidas)) {
      consulta.atualizar(true);
      resumo.atualizar();
    }
  }
  return (
    <>
      <CabecalhoPagina
        titulo="Notificações"
        descricao="Atualizações de atendimentos, pagamentos e avaliações."
      >
        {resumo.naoLidas > 0 && (
          <button
            className="btn btn-secondary"
            disabled={operacao.executando}
            onClick={lerTodas}
          >
            Marcar todas como lidas
          </button>
        )}
        <button
          className="btn btn-secondary"
          onClick={() => consulta.atualizar()}
        >
          Atualizar
        </button>
      </CabecalhoPagina>
      <Aviso
        erro={consulta.erro || operacao.erro}
        carregando={consulta.carregando}
      />
      {consulta.dados?.length === 0 && (
        <EstadoVazio
          titulo="Nenhuma notificação"
          texto="As atualizações aparecerão aqui."
        />
      )}
      {consulta.dados?.map((item) => (
        <article
          className={`panel notification ${item.lida_em ? "" : "unread"}`}
          key={item.id}
        >
          <h2>{item.titulo}</h2>
          <p>{item.mensagem}</p>
          {item.tipo === "URGENCIA" && (
            <Link className="text-link" to="/urgencias">
              Ver solicitações da região
            </Link>
          )}
          <small>{dataHora(item.criada_em)}</small>
          {!item.lida_em && (
            <button
              disabled={operacao.executando}
              className="btn btn-secondary"
              onClick={() => ler(item)}
            >
              Marcar como lida
            </button>
          )}
        </article>
      ))}
    </>
  );
}
