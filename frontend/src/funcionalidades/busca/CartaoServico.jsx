import { moeda } from "../../utilitarios";

export default function CartaoServico({ servico, aoAgendar }) {
  return (
    <article className="service-card">
      <div className="service-photo" aria-hidden="true">
        🐾
      </div>
      <div className="service-body">
        <small>
          {servico.nome_estabelecimento} •{" "}
          {servico.cidade || "Cidade não informada"}
        </small>
        <h3>{servico.nome}</h3>
        <p>{servico.descricao || servico.categoria}</p>
        <p>
          {servico.nota_media === null
            ? "Sem avaliações"
            : `${servico.nota_media.toFixed(1)} ★ (${servico.total_avaliacoes})`}
          {servico.distancia_km !== null && ` • ${servico.distancia_km} km`}
        </p>
        <div className="service-bottom">
          <strong>{moeda(servico.preco)}</strong>
          <span>{servico.duracao_minutos} min</span>
        </div>
        <button
          className="btn btn-primary btn-block"
          onClick={() => aoAgendar(servico)}
        >
          Escolher horário
        </button>
      </div>
    </article>
  );
}
