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

Frontend:

```bash
cd frontend
npm ci
npm run dev
```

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


