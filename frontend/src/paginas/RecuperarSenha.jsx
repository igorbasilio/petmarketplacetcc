import { useState } from "react";
import { Link } from "react-router-dom";
import { solicitarRecuperacao } from "../servicos/autenticacao";
import usarOperacao from "../hooks/usarOperacao";
import Aviso from "../componentes/Aviso";
import Campo from "../componentes/Campo";
import LayoutAutenticacao from "../funcionalidades/autenticacao/LayoutAutenticacao";

export default function RecuperarSenha() {
  const [email, setEmail] = useState("");
  const operacao = usarOperacao();
  async function enviar(evento) {
    evento.preventDefault();
    await operacao.executar(
      () => solicitarRecuperacao(email),
      "Se houver uma conta ativa, você receberá as instruções por e-mail.",
    );
  }
  return (
    <LayoutAutenticacao
      titulo="Recuperar senha"
      descricao="Informe o e-mail da sua conta"
    >
      <Aviso erro={operacao.erro} mensagem={operacao.mensagem} />
      <form onSubmit={enviar}>
        <Campo
          rotulo="E-mail"
          tipo="email"
          valor={email}
          aoAlterar={setEmail}
          required
        />
        <button
          disabled={operacao.executando}
          className="btn btn-primary btn-block"
        >
          Enviar instruções
        </button>
      </form>
      <p className="auth-footer">
        <Link to="/login">Voltar para o login</Link>
      </p>
    </LayoutAutenticacao>
  );
}
