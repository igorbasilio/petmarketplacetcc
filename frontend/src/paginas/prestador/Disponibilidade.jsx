import { useCallback } from "react";
import { usarEstabelecimento } from "../../contexto/ContextoEstabelecimento";
import {
  listarHorarios,
  salvarHorarios,
  listarBloqueios,
  criarBloqueio,
  removerBloqueio,
} from "../../servicos/estabelecimentos";
import usarConsulta from "../../hooks/usarConsulta";
import usarOperacao from "../../hooks/usarOperacao";
import Aviso from "../../componentes/Aviso";
import CabecalhoPagina from "../../componentes/CabecalhoPagina";
import SeletorEstabelecimento from "../../componentes/SeletorEstabelecimento";
import FormularioHorarios from "../../funcionalidades/agenda/FormularioHorarios";
import FormularioBloqueio from "../../funcionalidades/agenda/FormularioBloqueio";
import { dataHora } from "../../utilitarios";

export default function Disponibilidade() {
  const { selecionado } = usarEstabelecimento();
  const id = selecionado?.id;
  const consultarHorarios = useCallback(() => listarHorarios(id), [id]);
  const consultarBloqueios = useCallback(() => listarBloqueios(id), [id]);
  const horarios = usarConsulta(consultarHorarios, {}, !!id);
  const bloqueios = usarConsulta(consultarBloqueios, {}, !!id);
  const operacao = usarOperacao();
  async function salvar(itens) {
    if (
      await operacao.executar(
        () => salvarHorarios(id, itens),
        "Horários salvos.",
      )
    )
      horarios.atualizar();
  }
  async function bloquear(dados) {
    if (
      await operacao.executar(
        () => criarBloqueio(id, dados),
        "Período bloqueado.",
      )
    )
      bloqueios.atualizar();
  }
  async function remover(item) {
    if (
      await operacao.executar(
        () => removerBloqueio(id, item.id),
        "Bloqueio removido.",
      )
    )
      bloqueios.atualizar();
  }
  return (
    <>
      <CabecalhoPagina
        titulo="Disponibilidade"
        descricao="Expediente semanal e períodos sem atendimento."
      />
      <SeletorEstabelecimento />
      <Aviso
        erro={horarios.erro || bloqueios.erro || operacao.erro}
        mensagem={operacao.mensagem}
        carregando={horarios.carregando || bloqueios.carregando}
      />
      {id && (
        <>
          <section className="panel">
            <h2>Horários de atendimento</h2>
            {horarios.dados && (
              <FormularioHorarios
                key={id + JSON.stringify(horarios.dados)}
                inicial={horarios.dados}
                aoSalvar={salvar}
                executando={operacao.executando}
              />
            )}
          </section>
          <section className="panel">
            <h2>Bloquear um período</h2>
            <FormularioBloqueio
              key={id}
              aoSalvar={bloquear}
              executando={operacao.executando}
            />
          </section>
          <div className="table-card">
            <table>
              <thead>
                <tr>
                  <th>Início</th>
                  <th>Fim</th>
                  <th>Motivo</th>
                  <th>Ação</th>
                </tr>
              </thead>
              <tbody>
                {bloqueios.dados?.map((item) => (
                  <tr key={item.id}>
                    <td>{dataHora(item.inicio_em)}</td>
                    <td>{dataHora(item.fim_em)}</td>
                    <td>{item.motivo || "—"}</td>
                    <td>
                      <button
                        disabled={operacao.executando}
                        className="btn btn-secondary"
                        onClick={() => remover(item)}
                      >
                        Remover bloqueio
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </>
  );
}
