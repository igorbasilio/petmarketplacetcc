const campos = {
  nome: "Nome",
  email: "E-mail",
  senha: "Senha",
  documento: "CPF/CNPJ",
  telefone: "Telefone",
  telefone_contato: "Telefone para contato",
  pet_id: "Pet",
  descricao: "Descrição",
  latitude: "Latitude",
  longitude: "Longitude",
  raio_km: "Raio de busca",
  inicio_em: "Início",
  fim_em: "Fim",
  nota: "Nota",
  preco: "Preço",
  duracao_minutos: "Duração",
  nome_fantasia: "Nome fantasia",
  endereco_detalhado: "Endereço",
  logradouro: "Logradouro",
  numero: "Número",
  bairro: "Bairro",
  cidade: "Cidade",
  uf: "UF",
  cep: "CEP",
  email_comercial: "E-mail comercial",
};
export function mensagemValidacao(item) {
  const chave = item.loc?.at(-1);
  const campo = campos[chave] || "Campo";
  const contexto = item.ctx || {};
  const mensagens = {
    missing: "Preenchimento obrigatório.",
    string_too_short: `Informe pelo menos ${contexto.min_length} caracteres.`,
    string_too_long: `Informe no máximo ${contexto.max_length} caracteres.`,
    greater_than: `Informe um valor maior que ${contexto.gt}.`,
    greater_than_equal: `Informe um valor maior ou igual a ${contexto.ge}.`,
    less_than: `Informe um valor menor que ${contexto.lt}.`,
    less_than_equal: `Informe um valor menor ou igual a ${contexto.le}.`,
    int_parsing: "Informe um número inteiro válido.",
    int_from_float: "Informe um número inteiro.",
    decimal_parsing: "Informe um número decimal válido.",
    decimal_max_places: `Informe no máximo ${contexto.decimal_places} casas decimais.`,
    float_parsing: "Informe um número válido.",
    datetime_parsing: "Informe uma data e hora válidas.",
    date_from_datetime_parsing: "Informe uma data válida.",
    string_pattern_mismatch: "Confira o formato informado.",
    enum: "Selecione uma opção válida.",
    extra_forbidden: "Campo não permitido nesta operação.",
  };
  let mensagem = mensagens[item.type];
  if (item.type === "value_error")
    mensagem = chave?.includes("email")
      ? "Informe um e-mail válido."
      : item.msg?.replace(/^Value error, /, "");
  return `${campo}: ${mensagem || "Confira o valor informado."}`;
}
