import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { usarAutenticacao } from "../contexto/ContextoAutenticacao";
import usarOperacao from "../hooks/usarOperacao";
import Aviso from "../componentes/Aviso";
import Campo from "../componentes/Campo";
import LayoutAutenticacao from "../funcionalidades/autenticacao/LayoutAutenticacao";

export default function PaginaCadastro() {
  const { cadastrar } = usarAutenticacao();
  const navegar = useNavigate();
  const operacao = usarOperacao();
  const [form, setForm] = useState({
    nome: "",
    email: "",
    documento: "",
    senha: "",
    tipo: "TUTOR",
  });
  const campo = (nome, valor) =>
    setForm((atual) => ({ ...atual, [nome]: valor }));
  async function enviar(evento) {
    evento.preventDefault();
    await operacao.executar(async () => {
      await cadastrar(form);
      navegar("/login", {
        state: { mensagem: "Conta criada. Entre para continuar." },
      });
    });
  }
  return (
    <LayoutAutenticacao titulo="Criar conta" descricao="Escolha seu perfil">
      <Aviso erro={operacao.erro} />
      <form onSubmit={enviar}>
        <label>
          Perfil
          <select
            value={form.tipo}
            onChange={(e) => campo("tipo", e.target.value)}
          >
            <option value="TUTOR">Tutor</option>
            <option value="PRESTADOR">Prestador</option>
          </select>
        </label>
        <Campo
          rotulo="Nome"
          valor={form.nome}
          aoAlterar={(v) => campo("nome", v)}
          minLength={3}
          maxLength={120}
          required
          autoComplete="name"
        />
        <Campo
          rotulo="E-mail"
          tipo="email"
          valor={form.email}
          aoAlterar={(v) => campo("email", v)}
          required
          autoComplete="email"
        />
        <Campo
          rotulo={form.tipo === "TUTOR" ? "CPF" : "CPF ou CNPJ"}
          valor={form.documento}
          aoAlterar={(v) => campo("documento", v)}
          required
          maxLength={18}
        />
        <Campo
          rotulo="Senha (8 a 72 caracteres)"
          tipo="password"
          valor={form.senha}
          aoAlterar={(v) => campo("senha", v)}
          minLength={8}
          maxLength={72}
          required
          autoComplete="new-password"
        />
        <button
          className="btn btn-primary btn-block"
          disabled={operacao.executando}
        >
          Criar conta
        </button>
      </form>
      <p className="auth-footer">
        <Link to="/login">Voltar para o login</Link>
      </p>
    </LayoutAutenticacao>
  );
}
