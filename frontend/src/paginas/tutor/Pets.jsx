import { useState } from "react";
import { listarPets, salvarPet, removerPet } from "../../servicos/pets";
import usarConsulta from "../../hooks/usarConsulta";
import usarOperacao from "../../hooks/usarOperacao";
import CabecalhoPagina from "../../componentes/CabecalhoPagina";
import Aviso from "../../componentes/Aviso";
import Modal from "../../componentes/Modal";
import EstadoVazio from "../../componentes/EstadoVazio";
import FormularioPet from "../../funcionalidades/pets/FormularioPet";

export default function Pets() {
  const consulta = usarConsulta(listarPets);
  const operacao = usarOperacao();
  const [edicao, setEdicao] = useState(undefined);
  async function salvar(dados) {
    if (
      await operacao.executar(() => salvarPet(dados, edicao?.id), "Pet salvo.")
    ) {
      setEdicao(undefined);
      consulta.atualizar();
    }
  }
  async function excluir(item) {
    if (!confirm(`Excluir o pet ${item.nome}?`)) return;
    if (await operacao.executar(() => removerPet(item.id), "Pet removido."))
      consulta.atualizar();
  }
  return (
    <>
      <CabecalhoPagina
        titulo="Meus pets"
        descricao="Informações utilizadas nos atendimentos."
      >
        <button
          className="btn btn-primary"
          onClick={() => {
            operacao.setErro("");
            setEdicao(null);
          }}
        >
          + Novo pet
        </button>
      </CabecalhoPagina>
      <Aviso
        erro={consulta.erro || operacao.erro}
        mensagem={operacao.mensagem}
        carregando={consulta.carregando}
      />
      {consulta.dados?.length === 0 && (
        <EstadoVazio
          titulo="Nenhum pet cadastrado"
          texto="Cadastre um pet para reservar um serviço."
        />
      )}
      <div className="cards-grid">
        {consulta.dados?.map((item) => (
          <article className="pet-card" key={item.id}>
            <div className="pet-avatar">🐾</div>
            <h3>{item.nome}</h3>
            <p>
              {item.especie} • {item.ativo ? "Ativo" : "Inativo"}
            </p>
            <div className="card-actions">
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
                Excluir
              </button>
            </div>
          </article>
        ))}
      </div>
      <Modal
        titulo={edicao ? "Editar pet" : "Novo pet"}
        aberto={edicao !== undefined}
        aoFechar={() => !operacao.executando && setEdicao(undefined)}
      >
        <Aviso erro={operacao.erro} />
        <FormularioPet
          key={edicao?.id || "novo"}
          inicial={edicao}
          aoSalvar={salvar}
          executando={operacao.executando}
        />
      </Modal>
    </>
  );
}
