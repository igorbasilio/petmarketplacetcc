export default function Aviso({ erro, mensagem, carregando }) {
  return (
    <>
      {erro && (
        <div role="alert" className="alert">
          {erro}
        </div>
      )}
      {mensagem && (
        <div role="status" className="alert success">
          {mensagem}
        </div>
      )}
      {carregando && <p role="status">Carregando…</p>}
    </>
  );
}
