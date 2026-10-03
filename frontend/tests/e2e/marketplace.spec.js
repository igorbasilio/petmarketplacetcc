import { test, expect } from "@playwright/test";

const sufixo = Date.now();
const loja = `Loja QA ${sufixo}`;
const servico = `Banho QA ${sufixo}`;
function segundaFutura() {
  const data = new Date();
  data.setDate(data.getDate() + ((8 - data.getDay()) % 7 || 7));
  return data.toISOString().slice(0, 10);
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
  await page.getByLabel("Latitude (opcional)", { exact: true }).fill("-15.83");
  await page.getByLabel("Longitude (opcional)", { exact: true }).fill("-48.05");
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
    .fill("Avaliação de validação da interface.");
  await page.getByRole("button", { name: "Enviar avaliação" }).click();
  await expect(
    page.getByText("Avaliação de validação da interface."),
  ).toBeVisible();
  await page.getByRole("link", { name: "Notificações", exact: true }).click();
  await expect(
    page
      .getByRole("heading", { name: "Novo agendamento", exact: true })
      .first(),
  ).toBeVisible();
  await page.getByRole("button", { name: "Marcar como lida" }).first().click();
  await expect(page.getByRole("alert")).toHaveCount(0);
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

test("cadastro rejeita CPF inválido e recuperação sem SMTP informa indisponibilidade", async ({
  page,
}) => {
  await page.goto("/cadastro");
  await page.getByLabel("Nome", { exact: true }).fill("Usuário de teste");
  await page
    .getByLabel("E-mail", { exact: true })
    .fill(`cadastro-${sufixo}@teste.com`);
  await page.getByLabel("CPF", { exact: true }).fill("11111111111");
  await page
    .getByLabel("Senha (8 a 72 caracteres)", { exact: true })
    .fill("12345678");
  await page.getByRole("button", { name: "Criar conta" }).click();
  await expect(page.getByRole("alert")).toContainText("válido");
  await page.goto("/recuperar-senha");
  await page.getByLabel("E-mail").fill("tutor@demo.com");
  await page.getByRole("button", { name: "Enviar instruções" }).click();
  await expect(page.getByRole("alert")).toContainText("configuração");
});
