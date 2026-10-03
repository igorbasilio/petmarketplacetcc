import { useState } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { usarAutenticacao } from "../contexto/ContextoAutenticacao";
import usarOperacao from "../hooks/usarOperacao";
import Aviso from "../componentes/Aviso";
import Campo from "../componentes/Campo";
import LayoutAutenticacao from "../funcionalidades/autenticacao/LayoutAutenticacao";

export default function PaginaLogin() {
  const { entrar } = usarAutenticacao();
  const navegar = useNavigate();
  const local = useLocation();
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const operacao = usarOperacao();
  async function enviar(evento) {
    evento.preventDefault();
    await operacao.executar(async () => {
      const usuario = await entrar(email, senha);
      navegar(usuario.tipo === "TUTOR" ? "/tutor" : "/prestador");
    });
  }
  return (
    <LayoutAutenticacao titulo="Entrar" descricao="Acesse sua conta">
      <Aviso erro={operacao.erro} mensagem={local.state?.mensagem} />
      <form onSubmit={enviar}>
        <Campo
          rotulo="E-mail"
          tipo="email"
          valor={email}
          aoAlterar={setEmail}
          required
          autoComplete="email"
        />
        <Campo
          rotulo="Senha"
          tipo="password"
          valor={senha}
          aoAlterar={setSenha}
          required
          autoComplete="current-password"
        />
        <button
          disabled={operacao.executando}
          className="btn btn-primary btn-block"
        >
          {operacao.executando ? "Entrando…" : "Entrar"}
        </button>
      </form>
      <p className="auth-footer">
        <Link to="/recuperar-senha">Esqueci minha senha</Link>
      </p>
      <p className="auth-footer">
        Ainda não possui conta? <Link to="/cadastro">Cadastre-se</Link>
      </p>
    </LayoutAutenticacao>
  );
}
