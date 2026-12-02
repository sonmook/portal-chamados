# Perfis e configuração

[Índice](README.md) · [Desenvolvimento](desenvolvimento.md) · [Operação](operacao.md)

## Perfis existentes

| Perfil | Banco e finalidade | Seleção |
| --- | --- | --- |
| `core.settings` | SQLite local, DEBUG ativo, porta 8000 no inicializador | Padrão de `manage.py`, WSGI/ASGI e inicializador local quando a variável não foi definida |
| `core.settings_production` | SQLite persistente, DEBUG desativado, HTTPS e diretórios explícitos | `DJANGO_SETTINGS_MODULE` no servidor; usado pelo Compose HTTPS |
| `core.settings_postgres_test` | PostgreSQL `nexaltri_test`, banco da suíte `test_nexaltri_test`, porta 8001 no Compose | Inicializador/Compose de PostgreSQL de testes |
| `core.settings_postgres_restore_test` | Cópia recuperada com nome `nexaltri_restore_*` e diretório próprio | Processo de verificação ou execução manual da cópia |
| `core.settings_ensaio_sqlite` | Origem SQLite fictícia temporária | Gerador do ensaio, com diretório próprio |

Selecionar o perfil PostgreSQL de testes não é uma migração de produção. O perfil operacional existente continua com SQLite. Evite deixar `DJANGO_SETTINGS_MODULE` de outro ambiente definido no terminal de desenvolvimento.

## Origem das variáveis

Os settings leem variáveis do **processo**. Um `.env` não é carregado automaticamente pelo Django. O Compose recebe os arquivos específicos com `--env-file` e injeta as variáveis da configuração. Os comandos manuais precisam usar o perfil e as variáveis correspondentes.

| Arquivo local | Criação e preservação |
| --- | --- |
| `.django-secret-key` | Gerado pelo perfil de desenvolvimento quando `DJANGO_SECRET_KEY` não foi fornecida; ignorado pelo Git |
| `deploy/postgres-teste/.env` | Gerado pelo inicializador PostgreSQL com senha e chave aleatórias; preservar ao reutilizar os volumes |
| `.env.homologacao` | Preparado pelo operador a partir de `deploy/.env.example`; preenchido na infraestrutura de homologação |

Nunca substitua um `.env` existente para tentar corrigir autenticação de um volume antigo: a senha de um banco PostgreSQL já criado não muda porque o arquivo foi recriado. [Troca de pasta e atualização](atualizacao.md).

## Configuração compartilhada

| Variável | Padrão / comportamento |
| --- | --- |
| `DJANGO_SECRET_KEY` | Chave do processo; desenvolvimento gera arquivo local se ausente. Produção exige chave explícita aleatória, pelo menos 50 caracteres e diversidade validada pelo código |
| `DJANGO_TIME_ZONE` | `America/Sao_Paulo` |
| `DJANGO_SLA_INICIO` | `00:00` |
| `DJANGO_SLA_FIM` | `24:00` |
| `DJANGO_SLA_DIAS` | `0,1,2,3,4`, segunda a sexta |
| `DJANGO_SLA_FERIADOS` | Lista de datas `YYYY-MM-DD` separadas por vírgula; vazia por padrão |

O calendário padrão conta 24 horas por dia útil. Uma configuração de expediente diferente muda os novos cálculos, sem recalcular automaticamente prazos anteriores. [Calendário de SLA](calendario-sla.md).

## PostgreSQL de testes

| Variável | Uso |
| --- | --- |
| `NEXALTRI_PG_PASSWORD` | Obrigatória; senha gerada no arquivo local de testes e injetada no banco/app |
| `NEXALTRI_TEST_SECRET` | Chave gerada pelo inicializador; o Compose a injeta como `DJANGO_SECRET_KEY` |
| `NEXALTRI_PG_USER` | Obrigatória no perfil; Compose define `nexaltri_test` |
| `NEXALTRI_PG_HOST` | Obrigatória no perfil; Compose define `banco` |
| `NEXALTRI_PG_PORT` | `5432` se omitida |
| `NEXALTRI_PG_MEDIA_ROOT` | Compose define `/data/private`; fora dele o padrão fica em `artifacts/postgres-teste/media` |
| `NEXALTRI_RESTORE_DB` | Apenas recuperação: nome novo com prefixo `nexaltri_restore_` |
| `NEXALTRI_RESTORE_MEDIA` | Apenas recuperação: diretório absoluto da cópia |

O banco não publica porta no Windows. O Compose usa volumes persistentes para banco e arquivos. O e-mail do perfil é em memória e não envia mensagens reais. [Guia de execução](postgresql-testes.md) · [Recuperação](backup-postgresql.md).

O serviço opcional `navegador` reaproveita a conexão do servidor de testes para criar bancos UUID exclusivos, com uploads temporários internos. `NEXALTRI_VALIDACAO_COMMIT` identifica a revisão nas evidências e é preenchido pelo inicializador/CI; não é credencial. [Homologação PostgreSQL](homologacao-postgresql.md).

## Perfil de produção existente (SQLite)

| Variável | Requisito |
| --- | --- |
| `DJANGO_ALLOWED_HOSTS` | Hosts explícitos separados por vírgula, sem esquema, porta ou wildcard |
| `DJANGO_DB_PATH` | Caminho absoluto do SQLite privado |
| `DJANGO_MEDIA_ROOT` | Caminho absoluto dos uploads privados |
| `DJANGO_STATIC_ROOT` | Caminho absoluto de estáticos públicos, separado de uploads e banco |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Opcional: origens HTTPS explícitas, sem caminho |
| `DJANGO_TRUST_PROXY_SSL_HEADER` | `1` apenas quando o proxy confiável substitui `X-Forwarded-Proto` |
| `DJANGO_TRUSTED_PROXY_NETWORKS` | Redes/IPs confiáveis para o middleware que lê `X-Real-IP` |
| `DJANGO_EMAIL_HOST`, `DJANGO_EMAIL_PORT` | Servidor SMTP e porta, padrão 587 |
| `DJANGO_EMAIL_USE_TLS`, `DJANGO_EMAIL_USE_SSL` | STARTTLS ou SSL; nunca ambos. Padrões: `1` e `0` |
| `DJANGO_EMAIL_HOST_USER`, `DJANGO_EMAIL_HOST_PASSWORD` | Credenciais do provedor, conforme a infraestrutura |
| `DJANGO_DEFAULT_FROM_EMAIL` | Remetente explícito exigido quando SMTP é configurado |

`DEBUG=False`, redirecionamento HTTPS e cookies Secure são definidos pelo perfil. HSTS inicial é de uma hora, sem subdomínios/preload. O check de produção mantém visíveis as observações W005/W021 dessa escolha e falha para outros diagnósticos. [Procedimento operacional](operacao.md).

O Compose HTTPS ainda usa `STAGING_DOMAIN`, `HOMOLOGACAO_ENV_FILE`, `HOMOLOGACAO_SUBNET`, `HOMOLOGACAO_PROXY_IP`, `BIND_ADDRESS`, `HTTP_PORT`, `HTTPS_PORT` e `BUILD_CA_BUNDLE` para domínio, arquivos, rede, portas e CA do build. Os padrões e a preparação estão em [deploy/compose.yml](../deploy/compose.yml), [exemplo de ambiente](../deploy/.env.example) e [homologação](homologacao.md).

## Login social e dados sensíveis

O login local funciona sem Google. OAuth depende de Site/SocialApp, cliente e callback do provedor, além de usuários/vínculos autorizados. O cadastro público é fechado pelos adapters. Na configuração efetiva conferida nesta revisão, Allauth usa `EMAIL_AUTHENTICATION=False`, enquanto `EMAIL_AUTHENTICATION_AUTO_CONNECT=True` está definido no arquivo: o segundo ajuste não habilita sozinho a autenticação por e-mail de uma conta social. Os comentários antigos dos settings não devem ser usados como contrato desse comportamento. Valide os cenários de conta vinculada/desconhecida na configuração do provedor. [Google OAuth na homologação](homologacao.md#google-oauth).

Não versione chaves, senhas, tokens, bancos, dumps ou uploads. Exemplos e dados fictícios não devem reutilizar credenciais reais. A escolha de perfil, o segredo persistente e o armazenamento de dados fazem parte da instalação; um `git pull` atualiza código, sem transferir esses dados.
