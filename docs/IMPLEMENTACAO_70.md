# Entrega de desenvolvimento — versão 0.7

Esta versão reúne os fluxos principais para a etapa de aproximadamente 70% do desenvolvimento. O percentual não é uma medição automática de cobertura: deve ser conferido com os critérios da disciplina. A documentação continua descrevendo o escopo completo.

## Organização

O backend segue uma arquitetura em camadas:

- **rotas**: endpoints, autenticação, entrada e saída HTTP;
- **esquemas**: contratos e validação dos dados;
- **servicos**: regras do negócio e transações;
- **repositorios**: consultas de autorização e conflitos;
- **modelos**: entidades SQLAlchemy separadas por domínio;
- **integracoes**: adaptadores SMTP e Mercado Pago;
- **tarefas**: lembretes e processamento de estornos;
- **nucleo**: sessão, segurança, tempo e limite de tentativas.

O frontend separa páginas, componentes reutilizáveis, formulários por funcionalidade, contexto de autenticação/estabelecimento, hooks de consulta/operação e serviços da API. As páginas não concentram as regras de negócio; o backend sempre as verifica.

## Requisitos e evidências

| Requisito | Entrega nesta versão |
| --- | --- |
| RF001 / RF017 | Cadastro com CPF/CNPJ, login, sessão de 60 minutos e papéis de tutor/prestador. Cadastro direciona para o login. |
| RF002 | Solicitação e redefinição de senha, token aleatório com hash, expiração de 30 minutos, uso único e revogação das sessões anteriores. Envio exige SMTP configurado. |
| RF003 | Cadastro, edição, exclusão sem histórico e inativação de pets; alergias registradas separadamente. |
| RF004 | Consulta de CEP, endereço manual e localização do dispositivo. Coordenadas do estabelecimento podem ser informadas manualmente. |
| RF005 / RF006 | Proximidade, categoria, preços, avaliação mínima e dia com disponibilidade. |
| RF007 | Catálogo por estabelecimento, preço/duração e inativação para preservar histórico. |
| RF008 / RF009 / RF010 | Reserva, confirmação, cancelamento, remarcação e progressão de status. Validação de expediente, bloqueios e conflito do pet/estabelecimento. |
| RF011 / RF012 | Notificações dentro da plataforma e lembretes de atendimentos nas próximas 24 horas. Envio por push/SMS não está implementado. |
| RF013 | Uma avaliação por atendimento concluído, nota inteira de 1 a 5 e comentário opcional. |
| RF014 | Múltiplos estabelecimentos por prestador, endereço, horários semanais e bloqueios. |
| RF015 | Indicadores por estabelecimento e período; preço contratado preservado; média sem avaliação aparece como ausência de dados. |
| RF016 | Adaptador Mercado Pago Checkout Pro, consulta de status, webhook assinado e solicitação/processamento de estorno. Validado com simulação do provedor; uma compra sandbox real exige credenciais. |

## Banco de dados

A migração 0002 mantém usuários, pets e agendamentos existentes e amplia o modelo para 15 tabelas do domínio, além de alembic_version:

usuarios, tutores, prestadores_servico, estabelecimentos, enderecos, pets, alergias_pet, catalogo_servicos, agenda_disponibilidade, bloqueios_agenda, agendamentos, pagamentos, avaliacoes, notificacoes e recuperacoes_senha.

- Os identificadores físicos permanecem **inteiros**, como na primeira implementação. Os diagramas e o dicionário que apresentam UUID precisam refletir essa decisão.
- Algumas colunas de endereço e alergias da primeira versão são mantidas para compatibilidade. Novas gravações também atualizam as entidades normalizadas.
- Há campos técnicos adicionais para revogar sessões e evitar duplicação de reservas, cobranças e lembretes.
- Endereço incompleto legado é preservado; o formulário novo orienta o preenchimento. Falta exigir um perfil completo antes da publicação em produção.
- O sistema agenda **um atendimento por vez por estabelecimento**, conforme RN003. Capacidade por profissional/equipe é uma evolução futura.
- Nos agendamentos antigos, o preço histórico não existia: a migração usa o preço do serviço disponível no momento da atualização. Para novas reservas, o valor é fixado na contratação.
- A criação de horários das contas demonstrativas é explícita no seed. Os horários dos outros estabelecimentos precisam ser cadastrados pelo prestador.
- Banco e código antigos foram copiados para a pasta de artefatos local antes da atualização.

## Verificação

A suíte do backend cobre cadastro, login, permissões, horários, idempotência, estados, cancelamento, remarcação, avaliações, indicadores, recuperação e respostas do pagamento. Testes adicionais no PostgreSQL verificam concorrência real. A migração foi exercitada em banco vazio e em banco da primeira versão contendo registros.

Os testes do frontend percorrem formulários, reserva, acompanhamento e avaliação, além de verificar a largura de páginas em 360, 768 e 1366 pixels. Esses testes não substituem a avaliação de usabilidade com participantes descrita no TCC.

## Etapa final

1. Configurar as credenciais de teste do Mercado Pago e validar uma compra, webhook e estorno reais no sandbox.
2. Definir o recebimento financeiro dos prestadores: a integração atual usa uma conta recebedora única; OAuth e divisão de pagamentos entre vendedores ainda não foram implementados.
3. Configurar SMTP e verificar entrega real, spam e validade dos links.
4. Validar acessibilidade e usabilidade com participantes; medir desempenho, disponibilidade e carga. Não há evidência de disponibilidade de 99% apenas por existir uma rota de saúde.
5. Preparar hospedagem, HTTPS, backups periódicos, política de retenção de dados e limitação de tentativas compartilhada entre processos.
6. Conciliar o modelo físico, requisitos e diagramas da documentação.

## Resultado da verificação nesta entrega

Verificado em 2 de outubro de 2026:

- 18 testes do backend aprovados, incluindo duas verificações concorrentes no PostgreSQL.
- 3 testes de navegador aprovados: fluxo completo, largura das telas e tratamento de erro de cadastro/recuperação.
- Compilação do frontend concluída e verificação estática do Python aprovada.
- Migração preservou registros em teste com dados legados; o banco principal foi atualizado após backup.
- Alembic confirmou ausência de alterações pendentes entre os modelos e o esquema físico.
- Auditoria das dependências JavaScript não apontou vulnerabilidades conhecidas no momento da verificação.
- Backend, frontend, PostgreSQL e processador de tarefas iniciados; rota de saúde respondeu com sucesso.
- Não foram efetuadas compras, estornos ou envios de e-mail em serviços externos reais. Os contratos dessas integrações foram testados com respostas simuladas.