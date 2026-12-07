# Relatório de testes gerais

Revisão realizada em 3 de novembro de 2026, sobre a versão 1.0.0 presente no workspace.

## Resultado

- 45 testes do backend aprovados em uma execução completa (11,91 s), incluindo quatro cenários concorrentes no PostgreSQL.
- 13 testes de navegador aprovados em uma execução completa (57,8 s).
- Compilação do frontend e verificação estática do Python aprovadas.
- Auditoria npm: zero vulnerabilidades conhecidas reportadas nesta execução.
- Alembic: nenhuma diferença pendente entre os modelos e as migrações na base de validação.

## Funcionalidades exercitadas

| Área | Cenários verificados |
| --- | --- |
| Cadastro e autenticação | Tutor e prestador; CPF/CNPJ inválidos e válidos; login; senha acima de 72 caracteres e preservação de espaços; usuário inativo; sessão expirada/adulterada; revogação após troca de senha; limite de tentativas. |
| Recuperação de senha | Envio SMTP local, leitura do link no navegador, troca efetiva, rejeição da senha antiga, token de uso único, resposta genérica para contas inexistentes e falhas de SMTP. Autenticação do Gmail em uso conferida separadamente, sem envio adicional. |
| Pets | Cadastro completo, edição, persistência de alergias e nascimento, inativação, exclusão sem histórico e preservação quando há histórico. |
| Estabelecimentos | Cadastro de múltiplas unidades, troca da unidade selecionada, edição e persistência do endereço, consulta de CEP e localização sem campos manuais de coordenadas. |
| Catálogo | Cadastro, edição de preço, exclusão sem histórico e inativação com histórico; categorias disponíveis por seleção, sem nomes repetidos e sem categorias exclusivas de serviços ou lojas inativos. |
| Busca e localização | Filtro por categoria, localização por endereço/GPS, distância, raio, campos inválidos e limites; limpeza da localização ao alterar a consulta. CEP e endereço públicos consultados também nos serviços externos reais. |
| Agenda | Disponibilidade, bloqueios, remoção de bloqueio, intervalos adjacentes, conflito, horários passados, fuso, reserva, repetição idempotente, remarcação e cancelamento. |
| Atendimento | Confirmação, andamento, aguardando retirada, conclusão e rejeição de transições inválidas ou realizadas pelo perfil incorreto. |
| Avaliações | Atendimento concluído, nota válida, avaliação única, repetição idempotente e acesso às telas dos dois perfis. |
| Indicadores | Contagens por período/unidade, atendimento concluído, avaliação e preservação do preço contratado após alteração no catálogo. |
| Notificações | Atualização automática, contador, lembretes sem duplicação, leitura individual e coletiva, isolamento entre usuários. |
| Urgências | Pedido por pet, localização obrigatória, alcance regional, aviso ao prestador, telefone de contato, encerramento, expiração, privacidade e concorrência. |
| Pagamentos | Checkout, recuperação de tentativa indeterminada, consulta, confirmação idempotente, validação de valor/conta/ambiente, webhook assinado, cancelamento e estorno. No navegador: redirecionamento e estados pendente/aprovado/estornado com respostas simuladas. |
| Acesso e layout | Rotas protegidas, separação tutor/prestador e telas em larguras de 360, 768 e 1366 pixels; os cenários novos também verificam exceções JavaScript não tratadas. |

## Isolamento

A rodada de navegador utilizou pet_marketplace_validacao_geral_20261103, criado apenas com dados demonstrativos, API temporária na porta 8010 e frontend de testes na porta 5180. O SMTP dessa API apontou exclusivamente para o Mailpit local e as credenciais externas de pagamento foram desativadas nela.

Os testes de unidade/integração usaram SQLite em memória; os testes de concorrência usaram esquemas temporários próprios no PostgreSQL de validação. Não foram copiados registros do banco principal. Sua versão de migração foi conferida como 0002_escopo_completo antes da conclusão.

O sistema em uso permaneceu no banco de demonstração, com Gmail ativo. A autenticação SMTP do Gmail e a consulta somente de leitura da conta recebedora do Mercado Pago foram bem-sucedidas; a conta recebedora é de teste e coincide com o modo de teste configurado. Não foram enviados e-mails externos, criadas cobranças ou realizados estornos nesta rodada.

## Limites da conclusão

Não foram encontradas falhas funcionais nos cenários que concluíram a rodada consolidada. Os ajustes desta revisão foram nos testes e na documentação técnica; não houve necessidade de alterar a implementação do sistema para obter os resultados finais.

Estes resultados não comprovam ausência de todos os defeitos, disponibilidade prolongada, desempenho sob grande carga ou usabilidade com participantes. Foram observados avisos de depreciação das ferramentas de teste e um aviso do SQLAlchemy na inspeção das migrações; nenhum impediu os testes ou indicou uma migração pendente.

As operações financeiras foram simuladas. Para confirmar a experiência externa completa da versão atual, ainda é necessário percorrer o checkout com uma conta compradora de teste e conferir o retorno/status no sistema. O teste automatizado não substitui esse percurso. O usuário confirmou o recebimento real de e-mail pelo Gmail antes desta revisão; nesta rodada apenas a autenticação externa foi reconferida.

## Reproduzir

Veja os comandos de preparação de API/base isoladas em IMPLEMENTACAO_FINAL.md. Para esta rodada foi usado pet_marketplace_validacao_geral_20261103.

```bash
cd backend
TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5433/pet_marketplace_validacao_geral_20261103 .venv/bin/python -m pytest -q
.venv/bin/python -m ruff check app tests
cd ../frontend
npm run build
npm run test:e2e
```

A API temporária deve estar configurada com SMTP local, credenciais de pagamento vazias e FRONTEND_URL=http://localhost:5180. Se repetir muitas rodadas em sequência, os limites de login/recuperação da API de testes precisam ser respeitados; reiniciar somente essa API limpa seus contadores em memória. Os testes adicionais criam pets e estabelecimentos próprios para evitar conflitos entre cenários.
