export default function PaginaPrototipo() {
  const caminho = window.location.pathname;
  const titulo = caminho.includes("pagamentos")
    ? "Pagamentos"
    : caminho.includes("avaliacoes")
      ? "Avaliações"
      : "Funcionalidade";
  return (
    <>
      <div className="page-heading">
        <div>
          <h1>{titulo}</h1>
          <p>Funcionalidade prevista para os próximos incrementos.</p>
        </div>
      </div>
      <div className="prototype-note">
        Esta tela é um protótipo navegável e ainda não possui persistência no
        backend.
      </div>
    </>
  );
}
