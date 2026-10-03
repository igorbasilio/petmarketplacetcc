export default function EstadoVazio({ titulo, texto }) {
  return (
    <div className="empty-state">
      <div className="empty-icon">🐶</div>
      <h3>{titulo}</h3>
      <p>{texto}</p>
    </div>
  );
}
