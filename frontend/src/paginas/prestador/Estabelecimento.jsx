import { useState } from "react";
import { usarEstabelecimento } from "../../contexto/ContextoEstabelecimento";
import { salvarEstabelecimento } from "../../servicos/estabelecimentos";
import usarOperacao from "../../hooks/usarOperacao";
import CabecalhoPagina from "../../componentes/CabecalhoPagina";
import SeletorEstabelecimento from "../../componentes/SeletorEstabelecimento";
import Aviso from "../../componentes/Aviso";
import FormularioEstabelecimento from "../../funcionalidades/estabelecimentos/FormularioEstabelecimento";

export default function Estabelecimento() {
  const contexto = usarEstabelecimento();
  const operacao = usarOperacao();
  const [novo, setNovo] = useState(false);
  const inicial = novo ? null : contexto.selecionado;
  async function salvar(dados) {
    const confirmado = await operacao.executar(async () => {
      const { data } = await salvarEstabelecimento(dados, inicial?.id);
      contexto.selecionar(data.id);
    }, "Estabelecimento salvo. Confira também os horários de atendimento.");
    if (confirmado) {
      setNovo(false);
      contexto.atualizar();
    }
  }
  return (
    <>
      <CabecalhoPagina
        titulo="Estabelecimentos"
        descricao="Perfil, endereço e informações de contato."
      >
        <button className="btn btn-primary" onClick={() => setNovo(true)}>
          + Novo estabelecimento
        </button>
      </CabecalhoPagina>
      {!novo && <SeletorEstabelecimento />}
      {novo && contexto.selecionado && (
        <button className="btn btn-secondary" onClick={() => setNovo(false)}>
          Voltar para o estabelecimento selecionado
        </button>
      )}
      <Aviso
        erro={contexto.erro || operacao.erro}
        mensagem={operacao.mensagem}
        carregando={contexto.carregando}
      />
      {!contexto.carregando && (
        <section className="panel">
          <FormularioEstabelecimento
            key={inicial?.id || "novo"}
            inicial={inicial}
            aoSalvar={salvar}
            executando={operacao.executando}
          />
        </section>
      )}
    </>
  );
}
