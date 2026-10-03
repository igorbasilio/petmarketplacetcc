import { useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { redefinirSenha } from "../servicos/autenticacao";
import usarOperacao from "../hooks/usarOperacao";
import Aviso from "../componentes/Aviso";
import Campo from "../componentes/Campo";
import LayoutAutenticacao from "../funcionalidades/autenticacao/LayoutAutenticacao";

export default function RedefinirSenha() {
  const [parametros] = useSearchParams();
  const [senha, setSenha] = useState("");
  const [confirmacao, setConfirmacao] = useState("");
  const navegar = useNavigate();
  const operacao = usarOperacao();
  async function enviar(evento) {
    evento.preventDefault();
    if (senha !== confirmacao) {
      operacao.setErro("As senhas devem ser iguais.");
      return;
    }
    await operacao.executar(async () => {
      await redefinirSenha({ token: parametros.get("token") || "", senha });
      navegar("/login", {
        state: { mensagem: "Senha alterada. Entre novamente." },
      });
    });
  }
  return (
    <LayoutAutenticacao
      titulo="Nova senha"
      descricao="Escolha uma senha de 8 a 72 caracteres"
    >
      <Aviso erro={operacao.erro} />
      <form onSubmit={enviar}>
        <Campo
          rotulo="Nova senha"
          tipo="password"
          valor={senha}
          aoAlterar={setSenha}
          minLength={8}
          maxLength={72}
          required
          autoComplete="new-password"
        />
        <Campo
          rotulo="Confirmar senha"
          tipo="password"
          valor={confirmacao}
          aoAlterar={setConfirmacao}
          required
          autoComplete="new-password"
        />
        <button
          disabled={operacao.executando}
          className="btn btn-primary btn-block"
        >
          Salvar senha
        </button>
      </form>
    </LayoutAutenticacao>
  );
}
