import { mensagemValidacao } from "./utilitarios/validacaoApi";
export function erroApi(erro) {
  const detalhe = erro?.response?.data?.detail;
  if (Array.isArray(detalhe)) {
    return detalhe.map(mensagemValidacao).join(" • ");
  }
  return typeof detalhe === "string"
    ? detalhe
    : "Não foi possível confirmar a operação. Confira a lista antes de tentar novamente.";
}
export function moeda(valor) {
  return Number(valor || 0).toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
  });
}
export function dataHora(valor) {
  return valor ? new Date(valor).toLocaleString("pt-BR") : "—";
}
export function dataLocal(valor = new Date()) {
  const data = new Date(valor);
  return `${data.getFullYear()}-${String(data.getMonth() + 1).padStart(2, "0")}-${String(data.getDate()).padStart(2, "0")}`;
}
export const rotuloStatus = {
  PENDENTE: "Pendente",
  CONFIRMADO: "Confirmado",
  EM_ANDAMENTO: "Em andamento",
  AGUARDANDO_RETIRADA: "Aguardando retirada",
  CONCLUIDO: "Concluído",
  CANCELADO: "Cancelado",
};
