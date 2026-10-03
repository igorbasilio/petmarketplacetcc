import { useState } from "react";
import { usarEstabelecimento } from "../../contexto/ContextoEstabelecimento";
import {
  listarMeusServicos,
  salvarServico,
  removerServico,
} from "../../servicos/catalogo";
import usarConsulta from "../../hooks/usarConsulta";
import usarOperacao from "../../hooks/usarOperacao";
import Aviso from "../../componentes/Aviso";
import CabecalhoPagina from "../../componentes/CabecalhoPagina";
import SeletorEstabelecimento from "../../componentes/SeletorEstabelecimento";
import Modal from "../../componentes/Modal";
import EstadoVazio from "../../componentes/EstadoVazio";
import FormularioServico from "../../funcionalidades/catalogo/FormularioServico";
import { moeda } from "../../utilitarios";

export default function Servicos() {
  const { selecionado } = usarEstabelecimento();
  const consulta = usarConsulta(
    listarMeusServicos,
    { estabelecimento_id: selecionado?.id },
    !!selecionado,
  );
  const operacao = usarOperacao();
  const [edicao, setEdicao] = useState(undefined);
  async function salvar(dados) {
    const payload = edicao
      ? dados
      : { ...dados, estabelecimento_id: selecionado.id };
    if (
      await operacao.executar(
        () => salvarServico(payload, edicao?.id),
        "Serviço salvo.",
      )
    ) {
      setEdicao(undefined);
      consulta.atualizar();
    }
  }
  async function excluir(item) {
    if (!confirm("Remover o serviço? Se houver histórico, ele será inativado."))
      return;
    if (
      await operacao.executar(
        () => removerServico(item.id),
        "Catálogo atualizado.",
      )
    )
      consulta.atualizar();
  }
  return (
    <>
      <CabecalhoPagina
        titulo="Catálogo de serviços"
        descricao="Defina preços, duração e categorias."
      >
        <button
          disabled={!selecionado}
          className="btn btn-primary"
          onClick={() => {
            operacao.setErro("");
            setEdicao(null);
          }}
        >
          + Novo serviço
        </button>
      </CabecalhoPagina>
      <SeletorEstabelecimento />
      <Aviso
        erro={consulta.erro || operacao.erro}
        mensagem={operacao.mensagem}
        carregando={consulta.carregando}
      />
      {consulta.dados?.length === 0 && (
        <EstadoVazio
          titulo="Nenhum serviço cadastrado"
          texto="Adicione um serviço ao estabelecimento selecionado."
        />
      )}
      {!!consulta.dados?.length && (
        <div className="table-card">
          <table>
            <thead>
              <tr>
                <th>Serviço</th>
                <th>Preço</th>
                <th>Duração</th>
                <th>Situação</th>
                <th>Ações</th>
              </tr>
            </thead>
            <tbody>
              {consulta.dados.map((item) => (
                <tr key={item.id}>
                  <td>
                    {item.nome}
                    <small className="table-sub">{item.categoria}</small>
                  </td>
                  <td>{moeda(item.preco)}</td>
                  <td>{item.duracao_minutos} min</td>
                  <td>{item.ativo ? "Ativo" : "Inativo"}</td>
                  <td className="row-actions">
                    <button
                      className="btn btn-secondary"
                      onClick={() => {
                        operacao.setErro("");
                        setEdicao(item);
                      }}
                    >
                      Editar
                    </button>
                    <button
                      disabled={operacao.executando}
                      className="btn btn-danger-ghost"
                      onClick={() => excluir(item)}
                    >
                      Remover
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <Modal
        aberto={edicao !== undefined}
        titulo={edicao ? "Editar serviço" : "Novo serviço"}
        aoFechar={() => !operacao.executando && setEdicao(undefined)}
      >
        <Aviso erro={operacao.erro} />
        <FormularioServico
          key={edicao?.id || "novo"}
          inicial={edicao}
          aoSalvar={salvar}
          executando={operacao.executando}
        />
      </Modal>
    </>
  );
}
