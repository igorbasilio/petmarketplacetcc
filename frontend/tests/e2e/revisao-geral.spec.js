import { test, expect } from "@playwright/test";

const api = "http://localhost:8010";
test.use({ actionTimeout: 10000 });
const rodada = Date.now();
const erros = new WeakMap();
test.beforeEach(async ({ page }) => {
  const lista = [];
  erros.set(page, lista);
  page.on("pageerror", (erro) => lista.push(erro.message));
});
test.afterEach(async ({ page }) => {
  expect(
    erros.get(page),
    "A tela não deve apresentar exceções JavaScript",
  ).toEqual([]);
});
async function entrar(page, perfil) {
  await page.goto("/login");
  await page.getByLabel("E-mail", { exact: true }).fill(`${perfil}@demo.com`);
  await page.getByLabel("Senha", { exact: true }).fill("12345678");
  await page.getByRole("button", { name: "Entrar", exact: true }).click();
  await expect(page).toHaveURL(new RegExp(`/${perfil}$`));
}
async function autenticar(request, perfil) {
  const r = await request.post(`${api}/autenticacao/login`, {
    data: { email: `${perfil}@demo.com`, senha: "12345678" },
  });
  expect(r.status()).toBe(200);
  return { Authorization: `Bearer ${(await r.json()).token_acesso}` };
}
async function preparar(request, nome) {
  const prestador = await autenticar(request, "prestador");
  const tutor = await autenticar(request, "tutor");
  const loja = await request.post(`${api}/estabelecimentos`, {
    headers: prestador,
    data: {
      nome_fantasia: `${nome} ${rodada}`,
      telefone: "61999999999",
      endereco_detalhado: {
        cep: "72000000",
        logradouro: "Rua de teste",
        numero: "10",
        bairro: "Centro",
        cidade: "Brasília",
        uf: "DF",
        latitude: -15.83,
        longitude: -48.05,
      },
    },
  });
  expect(loja.status()).toBe(201);
  const estabelecimento = await loja.json();
  const r = await request.post(`${api}/servicos`, {
    headers: prestador,
    data: {
      estabelecimento_id: estabelecimento.id,
      nome: `${nome} ${rodada}`,
      categoria: "Revisão geral",
      preco: 95,
      duracao_minutos: 30,
    },
  });
  expect(r.status()).toBe(201);
  const servico = await r.json();
  expect(
    (
      await request.put(
        `${api}/estabelecimentos/${estabelecimento.id}/horarios`,
        {
          headers: prestador,
          data: {
            horarios: Array.from({ length: 7 }, (_, dia_semana) => ({
              dia_semana,
              hora_inicio: "08:00",
              hora_fim: "18:00",
              ativo: true,
            })),
          },
        },
      )
    ).ok(),
  ).toBeTruthy();
  const novoPet = await request.post(`${api}/pets`, {
    headers: tutor,
    data: { nome: `${nome} ${rodada}`, especie: "Cachorro" },
  });
  expect(novoPet.status()).toBe(201);
  const pet = await novoPet.json();
  const data = new Date();
  data.setDate(data.getDate() + 3);
  data.setHours(10, 0, 0, 0);
  return {
    prestador,
    tutor,
    estabelecimento,
    servico,
    pet,
    data,
  };
}
function dataLocal(data) {
  return `${data.getFullYear()}-${String(data.getMonth() + 1).padStart(2, "0")}-${String(data.getDate()).padStart(2, "0")}`;
}
async function reservar(request, cenario, data = cenario.data) {
  const r = await request.post(`${api}/agendamentos`, {
    headers: cenario.tutor,
    data: {
      pet_id: cenario.pet.id,
      servico_id: cenario.servico.id,
      inicio_em: data.toISOString(),
      chave_operacao: crypto.randomUUID(),
    },
  });
  expect(r.status()).toBe(201);
  return r.json();
}

test("pets: cadastrar, editar dados e alergias, inativar e excluir sem histórico", async ({
  page,
}) => {
  await entrar(page, "tutor");
  await page.goto("/tutor/pets");
  await page.getByRole("button", { name: "+ Novo pet", exact: true }).click();
  const modal = page.getByRole("dialog");
  const nome = `Pet revisão ${rodada}`;
  await modal.getByLabel("Nome", { exact: true }).fill(nome);
  await modal.getByLabel("Espécie", { exact: true }).fill("Cachorro");
  await modal.getByLabel("Raça", { exact: true }).fill("Sem raça definida");
  await modal.getByLabel("Nascimento", { exact: true }).fill("2020-01-01");
  await modal.getByLabel("Peso (kg)", { exact: true }).fill("12.50");
  await modal.getByRole("combobox", { name: /^Sexo/ }).selectOption("Macho");
  await modal
    .getByLabel("Alergias (separadas por ponto e vírgula)", { exact: true })
    .fill("Frango; pólen");
  await modal
    .getByLabel("Observações médicas", { exact: true })
    .fill("Informação demonstrativa para o atendimento.");
  await modal.getByRole("button", { name: "Salvar pet", exact: true }).click();
  const card = page
    .locator("article")
    .filter({ has: page.getByRole("heading", { name: nome, exact: true }) });
  await expect(card).toBeVisible();
  await card.getByRole("button", { name: "Editar", exact: true }).click();
  await expect(
    modal.getByLabel("Alergias (separadas por ponto e vírgula)"),
  ).toHaveValue("Frango; pólen");
  await expect(modal.getByLabel("Nascimento", { exact: true })).toHaveValue(
    "2020-01-01",
  );
  await modal.getByLabel("Peso (kg)", { exact: true }).fill("13.20");
  await modal.getByLabel("Pet ativo", { exact: true }).uncheck();
  await modal.getByRole("button", { name: "Salvar pet", exact: true }).click();
  await expect(card).toContainText("Inativo");
  page.once("dialog", (d) => d.accept());
  await card.getByRole("button", { name: "Excluir", exact: true }).click();
  await expect(card).toHaveCount(0);
});

test("agenda: remarcar, cancelar, concluir com retirada e conferir indicadores", async ({
  page,
  request,
}) => {
  const c = await preparar(request, "Agenda revisão");
  const ag = await reservar(request, c);
  await entrar(page, "tutor");
  await page.goto("/tutor/agendamentos");
  const linha = page.getByRole("row").filter({ hasText: c.servico.nome });
  await linha.getByRole("button", { name: "Remarcar", exact: true }).click();
  const nova = new Date(c.data);
  nova.setHours(12);
  await page
    .getByLabel("Novo início", { exact: true })
    .fill(`${dataLocal(nova)}T12:00`);
  await page
    .getByRole("button", { name: "Confirmar remarcação", exact: true })
    .click();
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await expect(linha).toContainText("12:00");
  page.once("dialog", (d) => d.accept());
  await linha.getByRole("button", { name: "Cancelar", exact: true }).click();
  await expect(linha).toContainText("Cancelado");
  await expect(
    linha.getByRole("button", { name: "Remarcar", exact: true }),
  ).toHaveCount(0);
  await page
    .getByRole("combobox", { name: /^Status/ })
    .selectOption("PENDENTE");
  await expect(linha).toHaveCount(0);
  const segundo = await reservar(request, c);
  await page.getByRole("button", { name: "Sair", exact: true }).click();
  await entrar(page, "prestador");
  await page.goto("/prestador/agendamentos");
  await page
    .getByRole("combobox", { name: "Estabelecimento", exact: true })
    .selectOption(String(c.estabelecimento.id));
  const pendente = page
    .getByRole("row")
    .filter({ hasText: c.servico.nome })
    .filter({ hasText: "Pendente" });
  await pendente
    .getByRole("button", { name: "Confirmado", exact: true })
    .click();
  const atendimento = page
    .getByRole("row")
    .filter({ hasText: c.servico.nome })
    .filter({ hasText: "Confirmado" });
  await atendimento
    .getByRole("button", { name: "Em andamento", exact: true })
    .click();
  await page
    .getByRole("row")
    .filter({ hasText: c.servico.nome })
    .filter({ hasText: "Em andamento" })
    .getByRole("button", { name: "Aguardando retirada", exact: true })
    .click();
  await page
    .getByRole("row")
    .filter({ hasText: c.servico.nome })
    .filter({ hasText: "Aguardando retirada" })
    .getByRole("button", { name: "Concluído", exact: true })
    .click();
  await expect(
    page
      .getByRole("row")
      .filter({ hasText: c.servico.nome })
      .filter({ hasText: "Concluído" }),
  ).toBeVisible();
  // Uma alteração de preço não pode reescrever o valor histórico do atendimento.
  expect(
    (
      await request.put(`${api}/servicos/${c.servico.id}`, {
        headers: c.prestador,
        data: {
          nome: c.servico.nome,
          categoria: c.servico.categoria,
          preco: 150,
          duracao_minutos: 30,
        },
      })
    ).ok(),
  ).toBeTruthy();
  await page.goto("/prestador");
  await page.getByLabel("Fim", { exact: true }).fill(dataLocal(c.data));
  const cartao = (rotulo) =>
    page.locator(".metric-card").filter({ hasText: rotulo }).locator("strong");
  await expect(cartao("Agendamentos no período")).toHaveText("2");
  await expect(cartao("Atendimentos concluídos")).toHaveText("1");
  await expect(cartao("Valor dos serviços concluídos")).toContainText("95,00");
  expect(ag.id).not.toBe(segundo.id);
});

test("prestador: editar endereço por CEP, catálogo e remover bloqueio", async ({
  page,
  request,
}) => {
  const c = await preparar(request, "Gestão revisão");
  await entrar(page, "prestador");
  await page.goto("/prestador/estabelecimento");
  await page
    .getByRole("combobox", { name: "Estabelecimento", exact: true })
    .selectOption(String(c.estabelecimento.id));
  await page.route("https://viacep.com.br/ws/**", (route) =>
    route.fulfill({
      json: {
        cep: "01001-000",
        logradouro: "Praça da Sé",
        bairro: "Sé",
        localidade: "São Paulo",
        uf: "SP",
      },
    }),
  );
  await page.route("**/localizacao?*", (route) =>
    route.fulfill({
      json: [
        {
          descricao: "Praça da Sé, São Paulo",
          latitude: -23.55,
          longitude: -46.63,
        },
      ],
    }),
  );
  await page.getByLabel("CEP", { exact: true }).fill("01001-000");
  await page
    .getByRole("button", { name: "Consultar CEP", exact: true })
    .click();
  await expect(page.getByLabel("Cidade", { exact: true })).toHaveValue(
    "São Paulo",
  );
  await page
    .getByRole("button", { name: "Localizar endereço", exact: true })
    .click();
  await expect(
    page.getByText("Praça da Sé, São Paulo", { exact: true }),
  ).toBeVisible();
  await page
    .getByRole("button", { name: "Salvar estabelecimento", exact: true })
    .click();
  await expect(page.locator(".alert.success")).toContainText(
    "Estabelecimento salvo",
  );
  await page.reload();
  await expect(page.getByLabel("Cidade", { exact: true })).toHaveValue(
    "São Paulo",
  );
  await page.goto("/prestador/servicos");
  const linha = page.getByRole("row").filter({ hasText: c.servico.nome });
  await linha.getByRole("button", { name: "Editar", exact: true }).click();
  await page.getByLabel("Preço (R$)", { exact: true }).fill("120");
  await page
    .getByRole("button", { name: "Salvar serviço", exact: true })
    .click();
  await expect(linha).toContainText("120,00");
  page.once("dialog", (d) => d.accept());
  await linha.getByRole("button", { name: "Remover", exact: true }).click();
  await expect(linha).toHaveCount(0);
  await page.goto("/prestador/disponibilidade");
  await page
    .getByLabel("Início do bloqueio", { exact: true })
    .fill(`${dataLocal(c.data)}T15:00`);
  await page
    .getByLabel("Fim do bloqueio", { exact: true })
    .fill(`${dataLocal(c.data)}T16:00`);
  const motivo = `Bloqueio removível ${rodada}`;
  await page.getByLabel("Motivo", { exact: true }).fill(motivo);
  await page
    .getByRole("button", { name: "Bloquear período", exact: true })
    .click();
  const bloqueio = page.getByRole("row").filter({ hasText: motivo });
  await expect(bloqueio).toBeVisible();
  await bloqueio
    .getByRole("button", { name: "Remover bloqueio", exact: true })
    .click();
  await expect(bloqueio).toHaveCount(0);
});

test("pagamentos: redirecionamento e consulta de aprovação com provedor simulado", async ({
  page,
}) => {
  await entrar(page, "tutor");
  const futura = new Date(Date.now() + 7 * 86400000).toISOString();
  const ag = {
    id: 999001,
    nome_pet: "Pet QA",
    nome_servico: "Pagamento QA",
    inicio_em: futura,
    valor_contratado: "65.00",
    status: "PENDENTE",
  };
  let pagamento = null;
  const checkout = "http://localhost:5180/checkout-simulado";
  await page.route("**/agendamentos/meus?*", (route) =>
    route.fulfill({ json: [ag] }),
  );
  await page.route(/\/agendamentos\/meus$/, (route) =>
    route.fulfill({ json: [ag] }),
  );
  await page.route(`${api}/pagamentos`, (route) =>
    route.fulfill({ json: pagamento ? [pagamento] : [] }),
  );
  await page.route("**/pagamentos/checkout", (route) => {
    pagamento = {
      id: 999001,
      agendamento_id: ag.id,
      valor: "65.00",
      status: "PENDENTE",
      checkout_url: checkout,
    };
    return route.fulfill({ json: pagamento });
  });
  await page.route("**/checkout-simulado", (route) =>
    route.fulfill({
      contentType: "text/html",
      body: "<h1>Checkout de teste</h1>",
    }),
  );
  await page.goto("/tutor/pagamentos");
  await page.getByRole("button", { name: "Pagar online", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Checkout de teste", exact: true }),
  ).toBeVisible();
  await page.goto("/tutor/pagamentos?status=approved&payment_id=999001");
  const linha = page.getByRole("row").filter({ hasText: "Pagamento QA" });
  await expect(linha).toContainText("Pendente");
  await page.route("**/pagamentos/999001/consultar", (route) => {
    pagamento = { ...pagamento, status: "APROVADO" };
    return route.fulfill({ json: pagamento });
  });
  await linha
    .getByRole("button", { name: "Consultar status", exact: true })
    .click();
  await expect(linha).toContainText("Aprovado");
  await expect(linha.getByRole("button", { name: "Pagar online" })).toHaveCount(
    0,
  );
  pagamento = { ...pagamento, status: "ESTORNADO" };
  await page
    .getByRole("button", { name: "Atualizar lista", exact: true })
    .click();
  await expect(linha).toContainText("Estornado");
});

test("rotas protegidas e telas do prestador em celular, tablet e computador", async ({
  page,
}) => {
  await page.goto("/prestador/servicos");
  await expect(page).toHaveURL(/\/login$/);
  await entrar(page, "tutor");
  await page.goto("/prestador/servicos");
  await expect(page).toHaveURL(/\/tutor$/);
  await page.getByRole("button", { name: "Sair", exact: true }).click();
  await entrar(page, "prestador");
  await page.goto("/tutor/pets");
  await expect(page).toHaveURL(/\/prestador$/);
  for (const width of [360, 768, 1366]) {
    await page.setViewportSize({ width, height: 900 });
    for (const rota of [
      "/prestador",
      "/prestador/estabelecimento",
      "/prestador/servicos",
      "/prestador/disponibilidade",
      "/prestador/agendamentos",
      "/prestador/avaliacoes",
      "/notificacoes",
      "/urgencias",
    ]) {
      await page.goto(rota);
      await expect(page.locator(".page-content")).toBeVisible();
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= window.innerWidth,
        ),
        rota,
      ).toBeTruthy();
      await expect(page.getByRole("alert")).toHaveCount(0);
    }
  }
});

test("cadastro de prestador valida CNPJ e abre o perfil correto", async ({
  page,
}) => {
  const numeros = Array.from({ length: 12 }, () =>
    Math.floor(Math.random() * 10),
  );
  for (const pesos of [
    [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2],
    [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2],
  ]) {
    const resto =
      numeros.reduce((total, digito, i) => total + digito * pesos[i], 0) % 11;
    numeros.push(resto < 2 ? 0 : 11 - resto);
  }
  const email = `prestador-geral-${rodada}@demo.com`;
  await page.goto("/cadastro");
  await page
    .getByRole("combobox", { name: /^Perfil/ })
    .selectOption("PRESTADOR");
  await page.getByLabel("Nome", { exact: true }).fill("Prestador de validação");
  await page.getByLabel("E-mail", { exact: true }).fill(email);
  await page.getByLabel("CPF ou CNPJ", { exact: true }).fill("11111111111111");
  await page
    .getByLabel("Senha (mínimo de 8 caracteres)", { exact: true })
    .fill("SenhaTeste123");
  await page.getByRole("button", { name: "Criar conta", exact: true }).click();
  await expect(page.getByRole("alert")).toContainText("válido");
  await page.getByLabel("CPF ou CNPJ", { exact: true }).fill(numeros.join(""));
  await page.getByRole("button", { name: "Criar conta", exact: true }).click();
  await expect(page).toHaveURL(/\/login$/);
  await page.getByLabel("E-mail", { exact: true }).fill(email);
  await page.getByLabel("Senha", { exact: true }).fill("SenhaTeste123");
  await page.getByRole("button", { name: "Entrar", exact: true }).click();
  await expect(page).toHaveURL(/\/prestador$/);
  await expect(
    page.getByRole("heading", { name: "Indicadores", exact: true }),
  ).toBeVisible();
});
