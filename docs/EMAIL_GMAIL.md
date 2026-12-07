# Envio de recuperação de senha pelo Gmail

O modo de demonstração padrão entrega e-mails apenas no Mailpit (http://localhost:8025).
O arquivo docker-compose.gmail.yml troca somente as configurações SMTP; usado depois do
arquivo de demonstração, mantém pet_marketplace_demonstracao e não acessa o banco principal.

## Configurar a conta remetente

1. Ative a verificação em duas etapas na Conta Google.
2. Acesse https://myaccount.google.com/apppasswords e crie uma senha de app, por exemplo "TCC Pet".
3. Preencha backend/.env.gmail, que é ignorado pelo Git:

```dotenv
GMAIL_USER=seuemail@gmail.com
GMAIL_APP_PASSWORD=senha_de_app_sem_espacos
```

Use a senha de app, e não a senha normal da conta. A disponibilidade dessa opção depende
das configurações e políticas da Conta Google. SMTP_FROM usa o mesmo e-mail de GMAIL_USER.

## Ativar no Docker

Na raiz do projeto, no mesmo Docker que já executa o sistema, confira se docker compose ps
mostra os serviços em execução. Se estiver vazio e localhost:5173 continuar funcionando,
há outra instância do Docker usando as portas; resolva esse conflito antes de executar o comando.
Não inicie uma segunda cópia do banco.

```bash
docker compose --env-file backend/.env.gmail -f docker-compose.yml -f docker-compose.demonstracao.yml -f docker-compose.gmail.yml up -d --no-deps backend tarefas
```

Não basta reiniciar um contêiner: a aplicação precisa ser recriada para receber o novo ambiente.
Não é necessário reconstruir as imagens. Com credenciais ausentes, o compose interrompe a operação.

Solicite novamente a recuperação com um e-mail cadastrado. Confira a caixa de entrada e o spam.
O link aponta para http://localhost:5173 e deve ser aberto no computador que executa o projeto.
Não publique a saída de docker compose config, porque ela pode exibir credenciais.

## Voltar ao Mailpit

```bash
docker compose -f docker-compose.yml -f docker-compose.demonstracao.yml up -d --no-deps backend tarefas
```

## Documentação oficial

- https://support.google.com/accounts/answer/185833?hl=pt-br
- https://developers.google.com/workspace/gmail/imap/imap-smtp
