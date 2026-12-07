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
```


