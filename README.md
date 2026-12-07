# Pet Marketplace TCC — versão 1.0

Marketplace para tutores e prestadores, com backend FastAPI/Python, PostgreSQL e frontend React.

A implementação final, os fluxos novos e as instruções de demonstração estão em [docs/IMPLEMENTACAO_FINAL.md](docs/IMPLEMENTACAO_FINAL.md). O registro da etapa anterior foi preservado em docs/IMPLEMENTACAO_70.md.

## Demonstração com recuperação de senha funcionando

```bash
unset DOCKER_HOST
docker context use default
docker compose -f docker-compose.yml -f docker-compose.demonstracao.yml up -d --build --renew-anon-volumes
```

Esse modo usa o banco separado `pet_marketplace_demonstracao` e preserva o banco principal. Interface em http://localhost:5173 e caixa local de e-mails em http://localhost:8025. Solicite a recuperação na aplicação e abra o e-mail no painel local. Esse modo não envia e-mails para caixas externas.

## Executar com Docker no WSL usando o banco principal

A opção abaixo executa migrações no banco principal. Para manter esse banco sem alterações, utilize exclusivamente o modo de demonstração acima.


Na raiz do projeto:

```bash
unset DOCKER_HOST
docker context use default
cp -n backend/.env.example backend/.env
docker compose up -d --build --renew-anon-volumes
```

Defina uma SECRET_KEY aleatória com pelo menos 32 caracteres no arquivo backend/.env. Uma chave local já foi gerada neste ambiente. O comando de cópia acima preserva o arquivo existente.

- Interface: http://localhost:5173
- API e documentação interativa: http://localhost:8000/docs
- Saúde da aplicação e banco: http://localhost:8000/saude
- PostgreSQL para DBeaver: host localhost, porta 5433, banco pet_marketplace, usuário postgres, senha postgres (ambiente local).

As migrações são executadas antes da inicialização da API. O volume dados_postgres contém os registros; não use docker compose down -v para atualizar o código. --renew-anon-volumes renova somente o volume descartável de dependências do frontend.

O serviço tarefas verifica lembretes e estornos a cada minuto. Lembretes aparecem dentro da plataforma; o processamento de estornos exige configuração do Mercado Pago.

## Dados demonstrativos

```bash
docker compose exec backend python -m app.seed
```

Contas novas:

| Perfil | E-mail | Senha |
| --- | --- | --- |
| Tutor | tutor@demo.com | 12345678 |
| Prestador | prestador@demo.com | 12345678 |

O seed é idempotente, preserva senhas existentes e acrescenta horários à loja demonstrativa caso não existam. Execute esses dados somente no ambiente de desenvolvimento.

Os outros estabelecimentos precisam cadastrar seus horários em Disponibilidade antes de aceitar novas reservas.

## Desenvolvimento local

Backend:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
alembic upgrade head
uvicorn app.main:app --reload
```

O arquivo .env usa PostgreSQL em localhost:5433 fora do Docker. Dentro dos containers, a configuração aponta para banco:5432.

Frontend, em outro terminal:

```bash
cd frontend
npm ci
npm run dev
```

Use Node 22.12 ou superior. Se node_modules pertencer ao root devido a uma execução anterior com Docker, ajuste a propriedade dessa pasta para seu usuário antes de executar npm ci localmente.

## Arquitetura

```text
backend/
  app/
    rotas/          endpoints HTTP
    esquemas/       validação e contratos
    servicos/       regras do negócio
    repositorios/   acesso autorizado e conflitos
    modelos/        entidades por domínio
    integracoes/    SMTP e Mercado Pago
    tarefas/        lembretes e estornos
    nucleo/         segurança, sessão e tempo
  alembic/versions/ evolução do banco
  tests/            testes de regras e API
frontend/
  src/
    paginas/          composição das telas
    funcionalidades/  formulários e componentes por domínio
    componentes/      elementos compartilhados
    servicos/         chamadas da API
    hooks/            consultas e operações
    contexto/         autenticação e estabelecimento selecionado
  tests/e2e/          testes no navegador
```

## Recuperação de senha

Configure SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, SMTP_FROM e SMTP_TLS em backend/.env e recrie os serviços backend/tarefas.

Sem configuração, a tela informa a indisponibilidade; nenhum token é exibido na resposta da API. O banco armazena somente o hash do token, com validade de 30 minutos e uso único. Alterar a senha revoga as sessões anteriores.

## Mercado Pago

A integração usa **Checkout Pro com Preferences API**, para pagamento opcional antes do início do atendimento. Os valores vêm do agendamento; a aplicação não recebe dados de cartão.

Configure em backend/.env:

```dotenv
MERCADO_PAGO_ACCESS_TOKEN=credencial-da-sua-conta-de-testes
MERCADO_PAGO_WEBHOOK_SECRET=segredo-gerado-na-configuracao-de-webhooks
PUBLIC_API_URL=https://endereco-publico-da-api
PAYMENT_SANDBOX=true
```

Para testar, use o Access Token da conta de teste **Vendedor** e mantenha `PAYMENT_SANDBOX=true`. Abra uma janela anônima e entre no Mercado Pago com a conta de teste **Comprador**, diferente do vendedor, antes de concluir a compra. Para aprovação, use um cartão de teste com titular `APRO` e CPF `12345678909`.

O redirecionamento usa `init_point` também nos testes com essas contas. O campo `sandbox_init_point` não é utilizado; o ambiente é validado pela conta recebedora autenticada (`/users/me`), cuja identidade deve corresponder ao `collector_id` do pagamento. Em testes, a conta deve possuir a marca `test_user`, pois o Checkout Pro dessas contas também pode retornar `live_mode=true`. Em produção, contas de teste são recusadas e `live_mode` deve ser verdadeiro. Links antigos são atualizados a partir da mesma preferência ao clicar em continuar no checkout, sem criar outra cobrança.

Cadastre o webhook de pagamentos no Mercado Pago:

```text
https://endereco-publico-da-api/pagamentos/webhook
```

A integração verifica assinatura HMAC, consulta o pagamento no provedor e confere referência, valor, moeda e ambiente. URLs de retorno não aprovam pagamentos por conta própria. A tela possui consulta de status para conciliar o resultado.

A primeira tentativa de checkout é persistida antes da chamada externa. Uma falha de comunicação mantém o resultado como indeterminado; a próxima tentativa tenta recuperar a mesma preferência, sem criar outra cobrança.

Cancelamentos com pagamento aprovado geram ESTORNO_PENDENTE. O processador solicita estorno integral com chave de idempotência e só registra ESTORNADO após confirmação.

Esta etapa utiliza uma conta recebedora única. Distribuição dos valores entre diferentes prestadores/OAuth ainda pertence à etapa final. Foram testados contratos com simulação do provedor; uma compra real de teste depende das credenciais e do webhook HTTPS.

Documentação de apoio:
- [Preferência de pagamento](https://www.mercadopago.com.br/developers/pt/docs/checkout-pro-preferences/create-payment-preference)
- [Notificações](https://www.mercadopago.com.br/developers/pt/docs/checkout-pro-preferences/payment-notifications)
- [API de pagamentos e preferências](https://www.mercadopago.com.br/developers/pt/reference/online-payments/checkout-pro-preferences/overview)

## Testes

Backend:

```bash
cd backend
source .venv/bin/activate
python -m pytest -q
```

Para os testes de concorrência, crie um banco separado cujo nome contenha validacao:

```bash
docker compose exec banco createdb -U postgres pet_marketplace_validacao70
cd backend
TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5433/pet_marketplace_validacao70 python -m pytest -q
```

A suíte concorrente cria e remove apenas schemas temporários dentro desse banco de validação.

Interface: os testes exigem uma API separada na porta 8010 e dados demonstrativos no banco de validação. Não aponte a suíte para o banco principal.

```bash
cd backend
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5433/pet_marketplace_validacao70 alembic upgrade head
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5433/pet_marketplace_validacao70 python -m app.seed
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5433/pet_marketplace_validacao70 FRONTEND_URL=http://localhost:5180 uvicorn app.main:app --port 8010
```

Em outro terminal:

```bash
cd frontend
npm ci
npx playwright install --with-deps chromium
npm run test:e2e
npm run build
```

O teste de navegador inicia o frontend na porta 5180, percorre o fluxo tutor/prestador e verifica páginas nas larguras 360, 768 e 1366 pixels. Os registros criados ficam exclusivamente no banco de validação.
