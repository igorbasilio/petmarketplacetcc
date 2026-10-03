import { Link } from "react-router-dom";

export default function InicioTutor() {
  return (
    <>
      <div className="page-heading">
        <div>
          <h1>Início</h1>
          <p>Gerencie seus pets e encontre serviços próximos.</p>
        </div>
      </div>

      <div className="hero-card">
        <div>
          <span className="eyebrow">Marketplace Pet</span>
          <h2>O que seu pet precisa hoje?</h2>
          <p>Banho, tosa, consultas e outros serviços em poucos cliques.</p>
          <Link className="btn btn-primary" to="/tutor/buscar">
            Buscar serviços
          </Link>
        </div>
        <div className="hero-emoji">🐕</div>
      </div>

      <div className="cards-grid">
        <Link className="action-card" to="/tutor/pets">
          <span>🐾</span>
          <h3>Meus Pets</h3>
          <p>Cadastre e atualize os dados dos seus animais.</p>
        </Link>
        <Link className="action-card" to="/tutor/buscar">
          <span>🔎</span>
          <h3>Buscar Serviços</h3>
          <p>Compare serviços e valores disponíveis.</p>
        </Link>
        <Link className="action-card" to="/tutor/agendamentos">
          <span>📅</span>
          <h3>Agendamentos</h3>
          <p>Acompanhe o status dos atendimentos.</p>
        </Link>
      </div>
    </>
  );
}
