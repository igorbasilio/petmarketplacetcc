import {
  listarNotificacoes,
  marcarNotificacaoLida,
} from "../servicos/notificacoes";
import usarConsulta from "../hooks/usarConsulta";
import usarOperacao from "../hooks/usarOperacao";
import Aviso from "../componentes/Aviso";
import CabecalhoPagina from "../componentes/CabecalhoPagina";
import EstadoVazio from "../componentes/EstadoVazio";
import { dataHora } from "../utilitarios";

export default function Notificacoes() {
  const consulta = usarConsulta(listarNotificacoes);
  const operacao = usarOperacao();
  async function ler(item) {
    if (await operacao.executar(() => marcarNotificacaoLida(item.id)))
      consulta.atualizar();
  }
  return (
    <>
      <CabecalhoPagina
        titulo="Notificações"
        descricao="Atualizações de atendimentos, pagamentos e avaliações."
      >
        <button className="btn btn-secondary" onClick={consulta.atualizar}>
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
