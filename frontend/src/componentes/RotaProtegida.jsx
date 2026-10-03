import { Navigate } from "react-router-dom";
import { usarAutenticacao } from "../contexto/ContextoAutenticacao";
export default function RotaProtegida({ children, tipo }) {
  const { usuario, carregando } = usarAutenticacao();
  if (carregando) return <div className="center-screen">Carregando...</div>;
  if (!usuario) return <Navigate to="/login" replace />;
  if (tipo && usuario.tipo !== tipo) return <Navigate to="/" replace />;
  return children;
}
