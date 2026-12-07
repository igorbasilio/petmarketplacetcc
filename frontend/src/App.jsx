import { Navigate, Route, Routes } from "react-router-dom";
import Estrutura from "./componentes/Estrutura";
import RotaProtegida from "./componentes/RotaProtegida";
import { usarAutenticacao } from "./contexto/ContextoAutenticacao";
import PaginaLogin from "./paginas/PaginaLogin";
import PaginaCadastro from "./paginas/PaginaCadastro";
import RecuperarSenha from "./paginas/RecuperarSenha";
import RedefinirSenha from "./paginas/RedefinirSenha";
import InicioTutor from "./paginas/tutor/InicioTutor";
import Pets from "./paginas/tutor/Pets";
import BuscarServicos from "./paginas/tutor/BuscarServicos";
import InicioPrestador from "./paginas/prestador/InicioPrestador";
import Estabelecimento from "./paginas/prestador/Estabelecimento";
import Servicos from "./paginas/prestador/Servicos";
import Disponibilidade from "./paginas/prestador/Disponibilidade";
import Agendamentos from "./paginas/Agendamentos";
import Avaliacoes from "./paginas/Avaliacoes";
import Pagamentos from "./paginas/Pagamentos";
import Notificacoes from "./paginas/Notificacoes";
import Urgencias from "./paginas/Urgencias";

function RedirecionarInicio() {
  const { usuario, carregando } = usarAutenticacao();
  if (carregando) return <div className="center-screen">Carregando…</div>;
  return (
    <Navigate
      to={
        usuario
          ? usuario.tipo === "TUTOR"
            ? "/tutor"
            : "/prestador"
          : "/login"
      }
      replace
    />
  );
}
const protegido = (tipo, elemento) => (
  <RotaProtegida tipo={tipo}>{elemento}</RotaProtegida>
);
export default function App() {
  return (
    <Routes>
      <Route path="/" element={<RedirecionarInicio />} />
      <Route path="/login" element={<PaginaLogin />} />
      <Route path="/cadastro" element={<PaginaCadastro />} />
      <Route path="/recuperar-senha" element={<RecuperarSenha />} />
      <Route path="/redefinir-senha" element={<RedefinirSenha />} />
      <Route
        element={
          <RotaProtegida>
            <Estrutura />
          </RotaProtegida>
        }
      >
        <Route path="/tutor" element={protegido("TUTOR", <InicioTutor />)} />
        <Route path="/tutor/pets" element={protegido("TUTOR", <Pets />)} />
        <Route
          path="/tutor/buscar"
          element={protegido("TUTOR", <BuscarServicos />)}
        />
        <Route
          path="/tutor/agendamentos"
          element={protegido("TUTOR", <Agendamentos />)}
        />
        <Route
          path="/tutor/avaliacoes"
          element={protegido("TUTOR", <Avaliacoes />)}
        />
        <Route
          path="/tutor/pagamentos"
          element={protegido("TUTOR", <Pagamentos />)}
        />
        <Route
          path="/prestador"
          element={protegido("PRESTADOR", <InicioPrestador />)}
        />
        <Route
          path="/prestador/estabelecimento"
          element={protegido("PRESTADOR", <Estabelecimento />)}
        />
        <Route
          path="/prestador/servicos"
          element={protegido("PRESTADOR", <Servicos />)}
        />
        <Route
          path="/prestador/disponibilidade"
          element={protegido("PRESTADOR", <Disponibilidade />)}
        />
        <Route
          path="/prestador/agendamentos"
          element={protegido("PRESTADOR", <Agendamentos />)}
        />
        <Route
          path="/prestador/avaliacoes"
          element={protegido("PRESTADOR", <Avaliacoes />)}
        />
        <Route path="/urgencias" element={<Urgencias />} />
        <Route path="/notificacoes" element={<Notificacoes />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
