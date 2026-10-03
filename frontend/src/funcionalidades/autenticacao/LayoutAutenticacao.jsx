export default function LayoutAutenticacao({ titulo, descricao, children }) {
  return (
    <div className="auth-page">
      <div className="auth-hero">
        <span className="hero-paw">🐾</span>
        <h1>Cuidados para seu pet, em um só lugar.</h1>
        <p>Encontre serviços e acompanhe seus atendimentos.</p>
      </div>
      <div className="auth-card">
        <div className="auth-title">
          <h2>{titulo}</h2>
          <p>{descricao}</p>
        </div>
        {children}
      </div>
    </div>
  );
}
