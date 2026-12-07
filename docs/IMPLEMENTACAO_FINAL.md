# Implementação final do sistema

Versão 1.0.0, preparada em 3 de novembro de 2026. A cobertura abaixo descreve funcionalidades; não representa comprovação automática dos requisitos acadêmicos de usabilidade ou disponibilidade.

## Funcionalidades e código

| Requisito | Implementação |
| --- | --- |
| RF001, RF017 | Cadastro validando CPF/CNPJ, autenticação por perfil e sessão; `servicos/autenticacao.py`. |
| RF002 | Recuperação por e-mail SMTP, token de uso único, expiração e revogação de sessões. O ambiente de demonstração padrão entrega mensagens no Mailpit local; o arquivo opcional de Gmail habilita envio externo. |
| RF003 | Cadastro, edição, consulta, exclusão sem histórico e inativação de pets. |
| RF004, RF005 | GPS e busca por CEP/endereço, com coordenadas mantidas apenas internamente; geocodificação no servidor com BrasilAPI e Photon/OpenStreetMap, timeout, cache e limite de consultas. Resultados ordenados por distância. |
| RF006 | Busca por serviço/categoria, preço, avaliação, disponibilidade e localização. |
| RF007, RF014 | Vários estabelecimentos, perfil/endereço, catálogo, horários semanais e bloqueios. |
| RF008, RF009, RF010 | Horários livres, reserva idempotente, confirmação, recusa/cancelamento, remarcação e andamento. Bloqueios transacionais impedem sobreposição concorrente. |
| RF011 | Confirmações, atualizações e lembretes internos, com contador e atualização automática a cada cinco segundos enquanto a página está visível. |
| RF012 | Alertas de novos pedidos/cancelamentos e solicitações regionais de urgência. Tutor escolhe pet, descrição, contato, localização e raio; prestadores próximos são notificados uma vez por conta. A solicitação pode ser encerrada e expira após duas horas. |
| RF013 | Avaliação única de atendimento concluído com repetição idempotente. |
| RF015 | Indicadores reais por estabelecimento/período, preservando o preço contratado. |
| RF016 | Checkout Pro/Preferences, confirmação por consulta e webhook assinado, cancelamento e processamento de estorno. Dados de cartão permanecem no provedor. |

## Arquitetura e banco

A organização em rotas, esquemas, serviços, repositórios, modelos e integrações foi mantida. A interface continua separada por páginas, formulários e contextos.

A migração `0003_urgencias` acrescenta `solicitacoes_urgencia`, com identificadores inteiros e chaves estrangeiras para usuários e pets. Não remove nem converte colunas existentes. O banco passa a ter 16 tabelas do domínio, além de `alembic_version`.

Campos antigos de endereço e alergias continuam preservados por compatibilidade; esta entrega não faz uma reorganização destrutiva do banco. A documentação acadêmica precisará incluir a nova tabela, o fluxo de urgência e os novos controles de localização/notificações.

## Executar para demonstração

Na raiz do projeto, no WSL:

```bash
unset DOCKER_HOST
docker context use default
docker compose -f docker-compose.yml -f docker-compose.demonstracao.yml up -d --build --renew-anon-volumes
```

Aplicação: http://localhost:5173. API: http://localhost:8000/docs. Caixa local de e-mail: http://localhost:8025.

O arquivo de demonstração cria/usa somente `pet_marketplace_demonstracao`, com dados do seed, e configura SMTP exclusivamente no Mailpit; abra sua caixa local para obter os links de redefinição. Não entrega mensagens em Gmail/Outlook. O banco principal `pet_marketplace` permanece sem alterações; não há cópia de seus registros. Para envio pelo Gmail mantendo o banco de demonstração, use o terceiro arquivo `docker-compose.gmail.yml` e siga `docs/EMAIL_GMAIL.md`. Omitir esse terceiro arquivo volta a direcionar os e-mails ao Mailpit.

As credenciais Mercado Pago existentes são mantidas em `.env`, fora do controle de versão. Os testes automatizados do pagamento simulam respostas do provedor e não realizam compras nem estornos externos. Para o vídeo, valide o fluxo com contas de teste do Mercado Pago; notificações externas exigem a URL HTTPS pública e segredo de webhook.

## Resultado dos testes

- 45 testes do backend aprovados, incluindo quatro cenários concorrentes no PostgreSQL.
- 13 testes de navegador aprovados em uma execução completa, cobrindo os dois perfis, manutenção, reservas, atendimento, indicadores, notificações, urgências, recuperação e pagamentos simulados.
- Compilação do frontend e análise estática do Python aprovadas.
- Auditoria de dependências JavaScript: nenhuma vulnerabilidade conhecida reportada nesta execução.
- Recuperação de senha exercitada com envio SMTP local real e revogação da sessão anterior. A configuração de Gmail em uso também teve a autenticação conferida, sem enviar mensagens adicionais.
- Consulta real de CEP e endereço retornou localizações válidas.
- Nenhuma diferença pendente entre modelos e migrações na base de validação.
- Relatório detalhado e limites: `docs/RELATORIO_TESTES_GERAIS.md`.

## Verificar

```bash
cd backend
TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5433/pet_marketplace_validacao_final_20261103 .venv/bin/python -m pytest -q
.venv/bin/python -m ruff check app tests
cd ../frontend
npm run build
npm run test:e2e
```

Os testes de navegador exigem uma API isolada na porta 8010, frontend permitido em http://localhost:5180, banco com `validacao` no nome, seed demonstrativo e SMTP local em localhost:1025. Não execute os testes de navegador contra o banco principal.

Preparação inicial do banco de testes (somente na primeira execução):

```bash
docker compose exec banco createdb -U postgres pet_marketplace_validacao_final_20261103
cd backend
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5433/pet_marketplace_validacao_final_20261103 .venv/bin/alembic upgrade head
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5433/pet_marketplace_validacao_final_20261103 .venv/bin/python -m app.seed
```

Em um terminal separado, mantenha a API de testes ativa enquanto executa os testes do frontend:

```bash
cd backend
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5433/pet_marketplace_validacao_final_20261103 FRONTEND_URL=http://localhost:5180 SMTP_HOST=localhost SMTP_PORT=1025 SMTP_TLS=false SMTP_USER= SMTP_PASSWORD= SMTP_FROM=nao-responda@petmarketplace.test .venv/bin/uvicorn app.main:app --port 8010 --no-access-log
```


## Limites que não devem ser omitidos na banca

- As notificações são internas à plataforma; não há entrega por SMS ou push do sistema operacional.
- O alerta de urgência divulga o pedido e o contato aos prestadores da região; não equivale à confirmação de um atendimento. Seu agendamento continua no fluxo próprio.
- O pagamento usa uma conta recebedora única, conforme a integração existente. Repasse automático/OAuth não foi acrescentado ao RF016.
- E-mail externo, acesso HTTPS público e webhooks dependem da configuração de hospedagem e das contas do usuário.
- RNF001 exige avaliação com participantes; testes automatizados não substituem essa avaliação.
- RNF002 exige observação durante 30 dias. `scripts/monitorar_disponibilidade.py` registra amostras reais a cada cinco minutos; não há alegação de 99% sem essa medição.

## Fontes das integrações novas

- BrasilAPI: https://brasilapi.com.br/docs
- Photon: https://github.com/komoot/photon/blob/master/docs/api-v1.md
- Mailpit: https://mailpit.axllent.org/docs/install/docker/
