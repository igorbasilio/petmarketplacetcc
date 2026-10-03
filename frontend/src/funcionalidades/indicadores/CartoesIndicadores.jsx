import { moeda } from "../../utilitarios";

export default function CartoesIndicadores({ dados }) {
  const itens = [
    ["Agendamentos no período", dados.total_agendamentos],
    ["Atendimentos concluídos", dados.concluidos],
    [
      "Avaliação média",
      dados.nota_media === null
        ? "Sem avaliações"
        : `${dados.nota_media.toFixed(1)} ★`,
    ],
    ["Valor dos serviços concluídos", moeda(dados.valor_servicos_concluidos)],
  ];
  return (
    <div className="metric-grid">
      {itens.map(([rotulo, valor]) => (
        <article className="metric-card" key={rotulo}>
          <span>{rotulo}</span>
          <strong>{valor}</strong>
        </article>
      ))}
    </div>
  );
}
