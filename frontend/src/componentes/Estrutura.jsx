import { NavLink, Outlet } from "react-router-dom";
import { usarAutenticacao } from "../contexto/ContextoAutenticacao";
import { ProvedorEstabelecimento } from "../contexto/ContextoEstabelecimento";
import Aviso from "./Aviso";
import {
  ProvedorNotificacoes,
  usarNotificacoes,
} from "../contexto/ContextoNotificacoes";

const linksTutor = [
  ["/tutor", "Início"],
  ["/tutor/pets", "Meus pets"],
  ["/tutor/buscar", "Buscar serviços"],
  ["/tutor/agendamentos", "Agendamentos"],
  ["/tutor/avaliacoes", "Avaliações"],
  ["/tutor/pagamentos", "Pagamentos"],
  ["/urgencias", "Urgências"],
  ["/notificacoes", "Notificações"],
];
const linksPrestador = [
  ["/prestador", "Indicadores"],
  ["/prestador/estabelecimento", "Estabelecimentos"],
  ["/prestador/servicos", "Serviços"],
  ["/prestador/disponibilidade", "Disponibilidade"],
  ["/prestador/agendamentos", "Agenda"],
  ["/prestador/avaliacoes", "Avaliações"],
  ["/urgencias", "Urgências da região"],
  ["/notificacoes", "Notificações"],
];
function ConteudoEstrutura() {
  const { naoLidas } = usarNotificacoes();
  const { usuario, sair, erroSessao } = usarAutenticacao();
  const links = usuario.tipo === "TUTOR" ? linksTutor : linksPrestador;
  return (
    <ProvedorEstabelecimento>
      <div className="app-shell">
        <aside className="sidebar">
          <div className="brand">
            <span className="brand-icon">🐾</span>
            <div>
              <strong>Pet Marketplace</strong>
              <small>Cuidados e serviços</small>
            </div>
          </div>
          <nav aria-label="Menu principal">
            {links.map(([destino, rotulo]) => (
              <NavLink
                key={destino}
                to={destino}
                end={destino === "/tutor" || destino === "/prestador"}
                aria-label={rotulo}
                className={({ isActive }) =>
                  isActive ? "nav-link active" : "nav-link"
                }
              >
                {rotulo}
                {destino === "/notificacoes" && naoLidas > 0 && (
                  <span className="nav-count" aria-hidden="true">
                    {naoLidas}
                  </span>
                )}
              </NavLink>
            ))}
          </nav>
          <button className="btn btn-ghost sidebar-logout" onClick={sair}>
            Sair
          </button>
        </aside>
        <main className="main-area">
          <header className="topbar">
            <div>
              <small>Bem-vindo(a)</small>
              <strong>{usuario.nome}</strong>
            </div>
            <span className="role-badge">
              {usuario.tipo === "TUTOR" ? "Tutor" : "Prestador"}
            </span>
          </header>
          <section className="page-content">
            <Aviso erro={erroSessao} />
            <Outlet />
          </section>
        </main>
      </div>
    </ProvedorEstabelecimento>
  );
}

export default function Estrutura() {
  return (
    <ProvedorNotificacoes>
      <ConteudoEstrutura />
    </ProvedorNotificacoes>
  );
}
