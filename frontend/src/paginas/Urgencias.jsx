import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { usarAutenticacao } from "../contexto/ContextoAutenticacao";
import usarConsulta from "../hooks/usarConsulta";
import usarOperacao from "../hooks/usarOperacao";
import {
  listarUrgencias,
  criarUrgencia,
  encerrarUrgencia,
} from "../servicos/urgencias";
import { listarPets } from "../servicos/pets";
import { dataHora } from "../utilitarios";
import CabecalhoPagina from "../componentes/CabecalhoPagina";
import Aviso from "../componentes/Aviso";
import EstadoVazio from "../componentes/EstadoVazio";
import Modal from "../componentes/Modal";
import FormularioUrgencia from "../funcionalidades/urgencias/FormularioUrgencia";
export default function Urgencias() {
  const { usuario } = usarAutenticacao();
  const tutor = usuario.tipo === "TUTOR";
  const consulta = usarConsulta(listarUrgencias);
  const pets = usarConsulta(listarPets, {}, tutor);
  const operacao = usarOperacao();
  const [novo, setNovo] = useState(false);
  useEffect(() => {
    const t = setInterval(() => {
      if (!document.hidden) consulta.atualizar(true);
    }, 5000);
    return () => clearInterval(t);
  }, [consulta.atualizar]);
  async function enviar(dados) {
    if (
      await operacao.executar(
        () => criarUrgencia(dados),
        "Solicitação registrada. Acompanhe os contatos dos prestadores.",
      )
    ) {
      setNovo(false);
      consulta.atualizar();
      return true;
    }
    return false;
  }
  async function encerrar(item) {
    if (
      !confirm(
        "Encerrar esta solicitação? Ela deixará de aparecer para os prestadores.",
      )
    )
      return;
    if (
      await operacao.executar(
        () => encerrarUrgencia(item.id),
        "Solicitação encerrada.",
      )
    )
      consulta.atualizar();
  }
  return (
    <>
      <CabecalhoPagina
        titulo={tutor ? "Solicitações de urgência" : "Urgências da região"}
        descricao={
          tutor
            ? "Avise os prestadores próximos sobre uma necessidade de atendimento."
            : "Solicitações recebidas pelos seus estabelecimentos na região."
        }
      >
        {tutor && (
          <button
            className="btn btn-primary"
            onClick={() => {
              operacao.setErro("");
              setNovo(true);
            }}
          >
            Nova solicitação
          </button>
        )}
      </CabecalhoPagina>
      <Aviso
        erro={consulta.erro || pets.erro || operacao.erro}
        mensagem={operacao.mensagem}
        carregando={consulta.carregando}
      />
      {consulta.dados?.length === 0 && (
        <EstadoVazio
          titulo="Nenhuma solicitação encontrada"
          texto={
            tutor
              ? "Suas solicitações aparecerão aqui."
              : "Novas solicitações da região aparecerão automaticamente."
          }
        />
      )}
      {(consulta.dados || []).map((item) => (
        <article className="panel" key={item.id}>
          <h2>{item.nome_pet}</h2>
          <p>{item.descricao}</p>
          <p>
            Situação:{" "}
            {
              {
                ABERTA: "Aberta",
                ENCERRADA: "Encerrada",
                EXPIRADA: "Expirada",
              }[item.status]
            }
          </p>
          <p>
            Solicitada em {dataHora(item.criada_em)} • Válida até{" "}
            {dataHora(item.expira_em)}
          </p>
          {tutor ? (
            <p>{item.prestadores_notificados} prestador(es) notificado(s).</p>
          ) : (
            <p>
              Contato do tutor:{" "}
              <a href={`tel:${item.telefone_contato.replace(/[^+0-9]/g, "")}`}>
                {item.telefone_contato}
              </a>
            </p>
          )}
          {tutor && item.status === "ABERTA" && (
            <button
              className="btn btn-secondary"
              onClick={() => encerrar(item)}
              disabled={operacao.executando}
            >
              Encerrar solicitação
            </button>
          )}
        </article>
      ))}
      <Modal
        titulo="Nova solicitação de urgência"
        aberto={novo}
        aoFechar={() => !operacao.executando && setNovo(false)}
      >
        <Aviso erro={operacao.erro} />
        {pets.dados?.some((p) => p.ativo) ? (
          <FormularioUrgencia
            pets={pets.dados}
            aoEnviar={enviar}
            executando={operacao.executando}
            telefone={usuario.telefone || ""}
          />
        ) : (
          <p>
            Cadastre um pet ativo em <Link to="/tutor/pets">Meus pets</Link>{" "}
            antes de solicitar.
          </p>
        )}
      </Modal>
    </>
  );
}
