import { test, expect } from "@playwright/test";

const sufixo = Date.now();
const loja = `Loja QA ${sufixo}`;
const servico = `Banho QA ${sufixo}`;
const categoria = `Cuidados QA ${sufixo}`;
function segundaFutura() {
  const data = new Date();
  data.setDate(data.getDate() + ((8 - data.getDay()) % 7 || 7));
  return [
    data.getFullYear(),
    String(data.getMonth() + 1).padStart(2, "0"),
    String(data.getDate()).padStart(2, "0"),
  ].join("-");
}
const dia = segundaFutura();
async function entrar(page, perfil) {
  await page.goto("/login");
  await page.getByLabel("E-mail", { exact: true }).fill(`${perfil}@demo.com`);
  await page.getByLabel("Senha", { exact: true }).fill("12345678");
  await page.getByRole("button", { name: "Entrar", exact: true }).click();
  await expect(page).toHaveURL(
    new RegExp(`/${perfil === "tutor" ? "tutor" : "prestador"}$`),
  );
}
async function sair(page) {
  await page.getByRole("button", { name: "Sair", exact: true }).click();
  await expect(page).toHaveURL(/\/login$/);
}

async function localizarDispositivo(page) {
  await page.context().grantPermissions(["geolocation"]);
  await page.context().setGeolocation({ latitude: -15.83, longitude: -48.05 });
  await page
    .getByRole("button", { name: "Usar minha localização", exact: true })
    .click();
  await expect(
    page.getByText("Localização do dispositivo definida.", { exact: true }),
  ).toBeVisible();
  await expect(page.getByLabel(/Latitude|Longitude/)).toHaveCount(0);
}

test("prestador configura unidade e tutor reserva, acompanha e avalia", async ({
  page,
}) => {
  await entrar(page, "prestador");
  await page
    .getByRole("link", { name: "Estabelecimentos", exact: true })
    .first()
    .click();
  await page.getByRole("button", { name: "+ Novo estabelecimento" }).click();
  await page.getByLabel("Nome fantasia", { exact: true }).fill(loja);
  await page
    .getByLabel("Telefone comercial", { exact: true })
    .fill("61999999999");
  await page.getByLabel("CEP", { exact: true }).fill("72000000");
  await page.getByLabel("Logradouro", { exact: true }).fill("Rua de teste");
  await page.getByLabel("Número", { exact: true }).fill("10");
  await page.getByLabel("Bairro", { exact: true }).fill("Centro");
  await page.getByLabel("Cidade", { exact: true }).fill("Brasília");
  await page.getByLabel("UF", { exact: true }).fill("DF");
  await localizarDispositivo(page);
  await page.getByRole("button", { name: "Salvar estabelecimento" }).click();
  await expect(page.locator(".alert.success")).toContainText(
    "Estabelecimento salvo",
  );
  await expect(
    page.getByRole("combobox", { name: "Estabelecimento", exact: true }),
  ).toContainText(loja);

  await page.getByRole("link", { name: "Serviços", exact: true }).click();
  await page.getByRole("button", { name: "+ Novo serviço" }).click();
  await page.getByLabel("Nome", { exact: true }).fill(servico);
  await page.getByLabel("Categoria", { exact: true }).fill(categoria);
  await page.getByLabel("Preço (R$)", { exact: true }).fill("75");
  await page.getByRole("button", { name: "Salvar serviço" }).click();
  await expect(
    page.getByRole("cell", { name: new RegExp(servico) }),
  ).toBeVisible();

  await page
    .getByRole("link", { name: "Disponibilidade", exact: true })
    .click();
  await page.getByRole("button", { name: "+ Período" }).click();
  await page.getByRole("button", { name: "Salvar horários" }).click();
  await expect(page.locator(".alert.success")).toContainText("Horários salvos");
  await page
    .getByLabel("Início do bloqueio", { exact: true })
    .fill(`${dia}T15:00`);
  await page
    .getByLabel("Fim do bloqueio", { exact: true })
    .fill(`${dia}T16:00`);
  await page.getByLabel("Motivo", { exact: true }).fill("Bloqueio QA");
  await page.getByRole("button", { name: "Bloquear período" }).click();
  await expect(page.getByRole("cell", { name: "Bloqueio QA" })).toBeVisible();
  await sair(page);

  await entrar(page, "tutor");
  await page
    .getByRole("link", { name: "Buscar serviços", exact: true })
    .first()
    .click();
  const categorias = page.getByRole("combobox", {
    name: "Categoria",
    exact: true,
  });
  await expect(categorias).toContainText(categoria);
  await expect(
    page.getByRole("textbox", { name: "Categoria", exact: true }),
  ).toHaveCount(0);
  await categorias.selectOption(categoria);
  await page.getByLabel("Serviço", { exact: true }).fill(servico);
  await page.getByLabel("Disponível no dia", { exact: true }).fill(dia);
  await page
    .getByRole("button", { name: "Buscar serviços", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: servico, exact: true }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Escolher horário" }).click();
  await page.getByLabel("Dia", { exact: true }).fill(dia);
  const opcoes = page.getByLabel("Horário disponível").locator("option");
  await expect(opcoes).not.toHaveCount(1);
  const valores = await opcoes.evaluateAll((itens) =>
    itens.map((item) => ({ valor: item.value, texto: item.textContent })),
  );
  const escolhido = valores.find((item) => item.valor !== "");
  expect(escolhido).toBeTruthy();
  await page.getByLabel("Horário disponível").selectOption(escolhido.valor);
  await page.getByRole("button", { name: "Confirmar agendamento" }).click();
  await expect(page.locator(".alert.success")).toContainText(
    "Agendamento registrado",
  );
  await page.getByRole("link", { name: "Agendamentos", exact: true }).click();
  await expect(
    page.getByRole("row").filter({ hasText: servico }),
  ).toContainText("Pendente");
  await sair(page);

  await entrar(page, "prestador");
  await page.getByRole("link", { name: "Agenda", exact: true }).click();
  const linha = page.getByRole("row").filter({ hasText: servico });
  for (const acao of ["Confirmado", "Em andamento", "Concluído"]) {
    await linha.getByRole("button", { name: acao, exact: true }).click();
    await expect(linha.getByText(acao, { exact: true }).first()).toBeVisible();
  }
  await sair(page);

  await entrar(page, "tutor");
  await page.getByRole("link", { name: "Avaliações", exact: true }).click();
  await page
    .locator(".review-row")
    .filter({ hasText: servico })
    .getByRole("button", { name: "Avaliar", exact: true })
    .click();
  await page
    .getByLabel("Comentário (opcional)", { exact: true })
    .fill(`Avaliação de validação ${sufixo}`);
  await page.getByRole("button", { name: "Enviar avaliação" }).click();
  await expect(
    page
      .locator("article")
      .getByText(`Avaliação de validação ${sufixo}`, { exact: true }),
  ).toBeVisible();
  await page.getByRole("link", { name: "Notificações", exact: true }).click();
  await expect(
    page
      .getByRole("heading", { name: "Novo agendamento", exact: true })
      .first(),
  ).toBeVisible();
  await page.getByRole("button", { name: "Marcar como lida" }).first().click();
  await expect(page.getByRole("alert")).toHaveCount(0);
  await page
    .getByRole("button", { name: "Marcar todas como lidas", exact: true })
    .click();
  await expect(
    page.getByRole("button", { name: "Marcar como lida", exact: true }),
  ).toHaveCount(0);
});

test("layout cabe em telas de 360, 768 e 1366 pixels", async ({ page }) => {
  await entrar(page, "tutor");
  for (const largura of [360, 768, 1366]) {
    await page.setViewportSize({ width: largura, height: 900 });
    for (const caminho of [
      "/tutor/pets",
      "/tutor/buscar",
      "/tutor/agendamentos",
      "/tutor/pagamentos",
      "/urgencias",
    ]) {
      await page.goto(caminho);
      await expect(page.locator(".page-content")).toBeVisible();
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= window.innerWidth,
        ),
      ).toBeTruthy();
    }
  }
});

test("cadastro rejeita CPF inválido e recuperação comunica solicitação", async ({
  page,
}) => {
  await page.goto("/cadastro");
  await page.getByLabel("Nome", { exact: true }).fill("Usuário de teste");
  await page
    .getByLabel("E-mail", { exact: true })
    .fill(`cadastro-${sufixo}@teste.com`);
  await page.getByLabel("CPF", { exact: true }).fill("11111111111");
  await page
    .getByLabel("Senha (mínimo de 8 caracteres)", { exact: true })
    .fill("12345678");
  await page.getByRole("button", { name: "Criar conta" }).click();
  await expect(page.getByRole("alert")).toContainText("válido");
  await page.goto("/recuperar-senha");
  await page.getByLabel("E-mail").fill("tutor@demo.com");
  await page.getByRole("button", { name: "Enviar instruções" }).click();
  await expect(page.locator(".alert.success")).toContainText("instruções");
});

test("urgência alerta prestador automaticamente e encerramento retira o pedido", async ({
  page,
  browser,
}) => {
  const prestador = await browser.newPage();
  await entrar(prestador, "prestador");
  await prestador.goto("/urgencias");
  await entrar(page, "tutor");
  await page.goto("/urgencias");
  await page
    .getByRole("button", { name: "Nova solicitação", exact: true })
    .click();
  const descricao = `Solicitação regional QA ${sufixo}`;
  await page
    .getByLabel("Telefone para contato", { exact: true })
    .fill("61999999999");
  await page
    .getByLabel("Descrição da solicitação", { exact: true })
    .fill(descricao);
  await page
    .getByRole("button", { name: "Enviar solicitação", exact: true })
    .click();
  await expect(page.getByRole("dialog").getByRole("alert")).toContainText(
    "Localize o endereço",
  );
  await localizarDispositivo(page);
  await page
    .getByRole("button", { name: "Enviar solicitação", exact: true })
    .click();
  await expect(page.locator(".alert.success")).toContainText(
    "Solicitação registrada",
  );
  await expect(prestador.getByText(descricao, { exact: true })).toBeVisible({
    timeout: 15000,
  });
  await expect(prestador.getByText("Contato do tutor:")).toBeVisible();
  await expect(
    prestador
      .getByRole("link", { name: "Notificações", exact: true })
      .locator(".nav-count"),
  ).toBeVisible();
  page.once("dialog", (dialog) => dialog.accept());
  await page
    .locator("article")
    .filter({ hasText: descricao })
    .getByRole("button", { name: "Encerrar solicitação" })
    .click();
  await expect(prestador.getByText(descricao, { exact: true })).toHaveCount(0, {
    timeout: 15000,
  });
  await prestador.close();
});

function cpfDeTeste() {
  let d = Array.from({ length: 9 }, () => Math.floor(Math.random() * 10));
  for (const n of [9, 10]) {
    const r = (d.reduce((s, v, i) => s + v * (n + 1 - i), 0) * 10) % 11;
    d.push(r === 10 ? 0 : r);
  }
  return d.join("");
}

test("recuperação entrega e-mail por SMTP e link redefine a senha", async ({
  page,
  request,
}) => {
  const email = `recuperacao-${sufixo}@demo.com`;
  const antiga = "SenhaAnterior123",
    nova = "NovaSenha456".repeat(8);
  const cadastro = await request.post(
    "http://localhost:8010/autenticacao/cadastro",
    {
      data: {
        nome: "Validação de recuperação",
        email,
        senha: antiga,
        documento: cpfDeTeste(),
        tipo: "TUTOR",
      },
    },
  );
  expect(cadastro.status()).toBe(201);
  const login = await request.post("http://localhost:8010/autenticacao/login", {
    data: { email, senha: antiga },
  });
  const sessaoAntiga = (await login.json()).token_acesso;
  await page.goto("/recuperar-senha");
  await page.getByLabel("E-mail", { exact: true }).fill(email);
  await page
    .getByRole("button", { name: "Enviar instruções", exact: true })
    .click();
  await expect(page.locator(".alert.success")).toContainText("instruções");
  let mensagem;
  await expect
    .poll(async () => {
      const busca = await request.get("http://localhost:8025/api/v1/search", {
        params: { query: `to:${email}` },
      });
      const itens = (await busca.json()).messages || [];
      mensagem = itens[0];
      return itens.length;
    })
    .toBeGreaterThan(0);
  const conteudo = await request.get(
    `http://localhost:8025/api/v1/message/${mensagem.ID}`,
  );
  const link = (await conteudo.json()).Text.match(
    /http[^\s]+redefinir-senha\?token=[^\s]+/,
  )[0];
  await page.goto(link);
  await page.getByLabel("Nova senha", { exact: true }).fill(nova);
  await page.getByLabel("Confirmar senha", { exact: true }).fill(nova);
  await page.getByRole("button", { name: "Salvar senha", exact: true }).click();
  await expect(page).toHaveURL(/\/login$/);
  const antigaRejeitada = await request.post(
    "http://localhost:8010/autenticacao/login",
    { data: { email, senha: antiga } },
  );
  expect(antigaRejeitada.status()).toBe(401);
  const sessaoRevogada = await request.get(
    "http://localhost:8010/autenticacao/eu",
    { headers: { Authorization: `Bearer ${sessaoAntiga}` } },
  );
  expect(sessaoRevogada.status()).toBe(401);
  await page.getByLabel("E-mail", { exact: true }).fill(email);
  await page.getByLabel("Senha", { exact: true }).fill(nova);
  await page.getByRole("button", { name: "Entrar", exact: true }).click();
  await expect(page).toHaveURL(/\/tutor$/);
  await page.goto(link);
  await page.getByLabel("Nova senha", { exact: true }).fill("OutraSenha789");
  await page
    .getByLabel("Confirmar senha", { exact: true })
    .fill("OutraSenha789");
  await page.getByRole("button", { name: "Salvar senha", exact: true }).click();
  await expect(page.getByRole("alert")).toContainText("inválido ou expirado");
});

test("localização por endereço envia localização internamente e modal de urgência cabe no celular", async ({
  page,
}, testInfo) => {
  await entrar(page, "tutor");
  await page.goto("/tutor/buscar");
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
  await page.getByLabel("CEP ou endereço", { exact: true }).fill("01001-000");
  await page
    .getByRole("button", { name: "Localizar endereço", exact: true })
    .click();
  await expect(
    page.getByText("Praça da Sé, São Paulo", { exact: true }),
  ).toBeVisible();
  await expect(page.getByLabel(/Latitude|Longitude/)).toHaveCount(0);
  const buscaLocalizada = page.waitForRequest((req) => {
    const url = new URL(req.url());
    return (
      url.pathname === "/servicos" &&
      url.searchParams.get("latitude") === "-23.55"
    );
  });
  await page
    .getByRole("button", { name: "Buscar serviços", exact: true })
    .click();
  const urlBusca = new URL((await buscaLocalizada).url());
  expect(urlBusca.searchParams.get("longitude")).toBe("-46.63");
  await page
    .getByLabel("CEP ou endereço", { exact: true })
    .fill("Outro endereço");
  const buscaSemLocalizacao = page.waitForRequest((req) => {
    const url = new URL(req.url());
    return url.pathname === "/servicos" && !url.searchParams.has("latitude");
  });
  await page
    .getByRole("button", { name: "Buscar serviços", exact: true })
    .click();
  expect(
    new URL((await buscaSemLocalizacao).url()).searchParams.has("longitude"),
  ).toBe(false);
  await page.screenshot({
    path: testInfo.outputPath("localizacao.png"),
    fullPage: true,
  });
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto("/urgencias");
  await page
    .getByRole("button", { name: "Nova solicitação", exact: true })
    .click();
  const modal = page.getByRole("dialog");
  await expect(modal).toBeVisible();
  expect(
    await modal.evaluate((e) => e.scrollWidth <= e.clientWidth),
  ).toBeTruthy();
  await modal
    .getByRole("button", { name: "Enviar solicitação", exact: true })
    .scrollIntoViewIfNeeded();
  await expect(
    modal.getByRole("button", { name: "Enviar solicitação", exact: true }),
  ).toBeVisible();
  await page.screenshot({
    path: testInfo.outputPath("urgencia-mobile.png"),
    fullPage: true,
  });
});

test("cadastro informa somente o mínimo e aceita senha acima de 72 caracteres", async ({
  page,
}) => {
  const email = `senha-longa-${sufixo}@demo.com`;
  const senha = "SenhaLonga123".repeat(8);
  await page.goto("/cadastro");
  await page
    .getByLabel("Nome", { exact: true })
    .fill("Cadastro com senha longa");
  await page.getByLabel("E-mail", { exact: true }).fill(email);
  await page.getByLabel("CPF", { exact: true }).fill(cpfDeTeste());
  const campoSenha = page.getByLabel("Senha (mínimo de 8 caracteres)", {
    exact: true,
  });
  await expect(campoSenha).not.toHaveAttribute("maxlength");
  await campoSenha.fill(senha);
  await page.getByRole("button", { name: "Criar conta", exact: true }).click();
  await expect(page).toHaveURL(/\/login$/);
  await page.getByLabel("E-mail", { exact: true }).fill(email);
  await page.getByLabel("Senha", { exact: true }).fill(senha);
  await page.getByRole("button", { name: "Entrar", exact: true }).click();
  await expect(page).toHaveURL(/\/tutor$/);
});
