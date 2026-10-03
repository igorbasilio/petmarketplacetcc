export default function CabecalhoPagina({ titulo, descricao, children }) {
  return (
    <div className="page-heading">
      <div>
        <h1>{titulo}</h1>
        {descricao && <p>{descricao}</p>}
      </div>
      {children}
    </div>
  );
}
