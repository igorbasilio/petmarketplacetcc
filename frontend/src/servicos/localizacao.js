import api from "../api";
export const consultarLocalizacao = (consulta) =>
  api.get("/localizacao", { params: { consulta } });
export async function consultarCep(cep) {
  const digitos = cep.replace(/\D/g, "");
  if (digitos.length !== 8) throw new Error("Informe um CEP com oito dígitos.");
  const resposta = await fetch(`https://viacep.com.br/ws/${digitos}/json/`, {
    signal: AbortSignal.timeout(10000),
  });
  if (!resposta.ok) throw new Error("Não foi possível consultar o CEP.");
  const dados = await resposta.json();
  if (dados.erro) throw new Error("CEP não encontrado.");
  return {
    cep: digitos,
    logradouro: dados.logradouro,
    bairro: dados.bairro,
    cidade: dados.localidade,
    uf: dados.uf,
  };
}
export function obterLocalizacao() {
  return new Promise((resolver, rejeitar) => {
    if (!navigator.geolocation) {
      rejeitar(new Error("Seu navegador não oferece localização."));
      return;
    }
    navigator.geolocation.getCurrentPosition(
      ({ coords }) =>
        resolver({ latitude: coords.latitude, longitude: coords.longitude }),
      () =>
        rejeitar(
          new Error(
            "Não foi possível obter sua localização. Permita o acesso no navegador ou localize pelo endereço.",
          ),
        ),
      { timeout: 10000, maximumAge: 60000 },
    );
  });
}
