export const transicoes = {
  PENDENTE: ["CONFIRMADO", "CANCELADO"],
  CONFIRMADO: ["EM_ANDAMENTO", "CANCELADO"],
  EM_ANDAMENTO: ["AGUARDANDO_RETIRADA", "CONCLUIDO"],
  AGUARDANDO_RETIRADA: ["CONCLUIDO"],
  CONCLUIDO: [],
  CANCELADO: [],
};
export function podeRemarcar(item) {
  return (
    ["PENDENTE", "CONFIRMADO"].includes(item.status) &&
    new Date(item.inicio_em) > new Date()
  );
}
export function acoesStatus(item, tutor) {
  const acoes = tutor
    ? podeRemarcar(item)
      ? ["CANCELADO"]
      : []
    : transicoes[item.status] || [];
  return acoes.filter((status) => status !== "CANCELADO" || podeRemarcar(item));
}
