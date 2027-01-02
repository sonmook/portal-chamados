# Ambiente local de testes com PostgreSQL

**Instalação v1.26.0 confirmada em 02/01/2027:** `.env` e volumes existentes reutilizados; backup verificado pela imagem v1.25.0 antes da troca; igualdade integral após atualização e 911 testes PostgreSQL/59 cenários. **Auditoria do Pillow bloqueada pela exceção expirada, sem renovação.** [Evidências e limites](relatorios/v1.26.0-windows-2027-01-02.md). O registro abaixo da implementação é histórico.

**Implementação v1.26.0 em 26/12/2026:** 911 testes PostgreSQL e 59 cenários por backend em QA próprio; ensaio fictício e recuperação. [Registro funcional](relatorios/v1.26.0-2026-12-26.md), integrado no PR #102. A atualização da instalação em 02/01 tem evidências próprias acima.

**Instalação local confirmada em 19/12/2026:** v1.25.0, com `.env`/volumes existentes, backup verificado pela imagem anterior antes da troca do código e igualdade integral de tabelas/metadados/sequências/arquivos. 855 testes PostgreSQL sem ignorados e 55 cenários Chromium aprovados. [Registro e evidências](relatorios/v1.25.0-windows-2026-12-19.md). Os resultados anteriores abaixo permanecem históricos.

[Índice](README.md) · [Configuração](configuracao.md) · [Atualização e troca de pasta](atualizacao.md)

Esta preparação corresponde à etapa 0 do plano de evolução. O perfil `core.settings_postgres_test` usa um banco novo chamado `nexaltri_test`, arquivos próprios e servidor local em **http://127.0.0.1:8001/**. O ensaio fictício de migração e a [recuperação PostgreSQL com arquivos privados](backup-postgresql.md) possuem validações próprias; a instalação operacional e a importação de uma base existente continuam como próximas etapas.

## Recomendação para o Windows

**Instalação local confirmada em 11/12/2026:** v1.24.0 atualizada a partir da v1.23.0, com `.env` existente mantido, mesmos volumes, backup íntegro criado com a imagem anterior antes da troca de código e 54 tabelas/53 sequências/um arquivo privado preservados. Aprovados 826 testes PostgreSQL sem ignorados e 51 cenários Chromium, incluindo as quatro melhorias de relatos/consulta e recuperação isolada. [Registro, origem e limites](relatorios/v1.24.0-windows-2026-12-11.md). O [registro da v1.23.0](relatorios/v1.23.0-windows-2026-12-11.md) permanece histórico.

Use **Docker Desktop com WSL 2 e contêineres Linux**. O Compose inicia PostgreSQL 18.7 e o Nexaltri com Python 3.12; não é necessário instalar PostgreSQL ou as dependências Python diretamente no Windows para este caminho.

Confira a versão de Windows suportada, WSL 2, virtualização habilitada e pelo menos 8 GB de RAM na [documentação oficial do Docker](https://docs.docker.com/desktop/setup/install/windows-install/). A licença do Docker Desktop permite uso pessoal gratuito; uso profissional depende das condições da organização, conforme a [licença oficial](https://docs.docker.com/subscription-billing/desktop-license/).

Após instalar, abra o Docker Desktop e aguarde o mecanismo Linux ficar pronto. No PowerShell, confira:

```powershell
docker version
docker compose version
wsl --version
```

## Iniciar o Nexaltri de testes

Clone a main em uma pasta nova conforme o [README](../README.md#iniciar-no-windows-com-postgresql). Se já usava um pacote ZIP ou outro checkout, preserve o arquivo `deploy/postgres-teste/.env` antes de iniciar o clone: o projeto Compose tem nome fixo e reutiliza os mesmos volumes. [Trocar um ZIP por um clone](atualizacao.md#trocar-um-zip-por-um-clone).

No PowerShell, na pasta deste checkout do projeto:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1
```

O parâmetro de execução vale somente para esse processo; não altera a política permanente do Windows. A primeira execução gera senha e chave locais aleatórias em `deploy/postgres-teste/.env`, arquivo ignorado pelo Git e pelo build. O banco aplica as migrações em um volume novo; repetir a inicialização preserva esse volume. Não apague o `.env` enquanto quiser reutilizar os dados: uma senha nova não altera automaticamente a senha de um volume PostgreSQL existente.

Abra **http://127.0.0.1:8001/**. Para criar seu primeiro administrador de teste:

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml exec app python manage.py createsuperuser
```

Informe usuário, e-mail e senha de teste. Para acrescentar as seis contas e os doze chamados fictícios já disponíveis no projeto:

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml exec app python manage.py criar_dados_demo
```

O comando apresenta as senhas das novas contas no seu terminal. Repeti-lo preserva contas, senhas e chamados existentes. Ele não cria um administrador; use a conta criada no passo anterior para a visão administrativa.

## Falha do script ao iniciar

Se o build terminar, mas a aplicação encerrar com `start.sh: 2: set: Illegal option -`, o script Linux recebeu finais de linha CRLF no clone Windows. O repositório define LF para `.sh` e o build normaliza o inicializador, inclusive em checkouts antigos que ainda tenham CRLF. Não é necessário alterar a configuração global do Git.

Após integrar a correção à `main`, execute na pasta do clone:

```powershell
git pull --ff-only
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1
```

O inicializador reconstrói a imagem e preserva os volumes e o `.env` existentes. Se a inicialização falhar, exibe as últimas mensagens da aplicação e do banco. Para consultar o diagnóstico manualmente:

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml logs --no-color --tail 100 app banco
```

## Validar e parar

Para executar toda a suíte Django, veja [regressão completa](#regressão-django-completa). O comando `-Validar` abaixo mantém o conjunto inicial de ambiente/reabertura para verificações direcionadas.

Com o ambiente iniciado:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1 -Validar
```

Essa validação cria o banco temporário `test_nexaltri_test`. Confere conexão PostgreSQL real, autenticação, restrição de acesso, duas conexões disputando a mesma transição e os cenários existentes da classe de reabertura. O banco temporário é removido pelo Django ao final. Isso não representa ainda a homologação de todos os módulos nem a validação da migração de dados existentes.

Para encerrar preservando os dados fictícios:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1 -Parar
```

O banco não publica porta no Windows. Para consultá-lo pelo terminal do próprio contêiner:

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml exec banco psql -U nexaltri_test -d nexaltri_test
```

## Regressão Django completa

Após atualizar o código e reconstruir a imagem com o inicializador normal, execute:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1 -ValidarCompleto
```

O comando confere configuração/modelos e executa `manage.py test` com `core.runner_postgresql.RunnerPostgresql`. Não seleciona apenas os três grupos iniciais: descobre todos os testes Django do projeto, incluindo os ensaios de migração/recuperação e as verificações de acesso, administração, equipes, SLA, indicadores, perfil, conquistas e auditoria.

O banco padrão da execução é PostgreSQL. Alguns testes de helpers SQLite continuam criando arquivos SQLite temporários próprios; isso não muda o backend dos cenários Django. O relatório lista explicitamente casos ignorados. Aprovação não transforma um caso ignorado em cenário executado.

O runner só aceita `core.settings_postgres_test`, origem `nexaltri_test` e banco temporário `test_nexaltri_test`. Recusa outros perfis/nomes, filtros de casos/tags/padrão, keepdb, paralelismo e execução sem testes. O Django cria/migra e remove seu banco temporário; os ensaios criam/remove seus destinos próprios. Não execute essa suíte ao mesmo tempo que `-Validar`, `-EnsaiarMigracao` ou `-ValidarBackup`: compartilham o mesmo banco temporário.

O JSON é copiado para `artifacts/postgresql-completo/relatorio.json`, inclusive quando os testes retornam falha e produziram relatório. Registra versão, revisão do clone quando disponível, tempo, contagens e identificação de falhas/erros/ignorados. Não inclui mensagens de exceção, tracebacks, conexão ou dados de fixtures. Uma execução nova não reutiliza o status aprovado de uma tentativa antiga.

Essa entrega amplia a regressão automatizada com PostgreSQL. O [roteiro Chromium também pode usar PostgreSQL](homologacao-postgresql.md) com `-HomologarNavegador`. OAuth/SMTP reais, carga, cópia externa e operação da instalação continuam validações separadas. Consulte [progresso](progresso.md).

## Navegador com PostgreSQL

Com o ambiente iniciado, execute `powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1 -HomologarNavegador`. O serviço opcional executa dois roteiros independentes: 21 cenários de atendimento/inventário e oito de PRBs, com navegação nas cópias recuperadas e resumo dos 29 em `resumo.json`. Consulte [pré-requisitos, isolamento, evidências e limites](homologacao-postgresql.md).

## O que fica separado

| Item | Ambiente de testes |
| --- | --- |
| Configuração Django | `core.settings_postgres_test` |
| Banco do portal | PostgreSQL `nexaltri_test` |
| Banco da suíte | PostgreSQL temporário `test_nexaltri_test` |
| Dados e arquivos | Volumes próprios do projeto `nexaltri-postgres-teste` |
| Acesso ao portal | Loopback do Windows, porta 8001 |
| Dependências | Complemento `requirements-postgres-test.txt`, com versões e hashes |
| E-mail | Backend de memória; não envia mensagens reais |

Os perfis SQLite existentes não passam a usar PostgreSQL com esta preparação. Não use os comandos de backup SQLite como cópia do novo banco. O PostgreSQL do contêiner e seu usuário administrador são exclusivos de testes; o perfil e o servidor de desenvolvimento não são uma implantação de produção.

## Validação no GitHub

O workflow **Ambiente PostgreSQL de testes** constrói o mesmo Compose, aguarda banco e portal, confere as migrações e executa toda a suíte Django uma vez. Os ensaios de migração e backup fazem parte dessa execução e mantêm seus relatórios próprios, sem repetir os três grupos separadamente. O resumo da regressão é publicado como `nexaltri-regressao-postgresql`, com retenção de 14 dias. O mesmo workflow também executa os 43 cenários Chromium com PostgreSQL (21 de atendimento/inventário, oito de PRBs e 14 de mudanças) e valida os dois downloads Excel com Open XML SDK; publica as evidências como `nexaltri-navegador-postgresql`. A CI normal continua validando o produto atual com SQLite. O workflow de PostgreSQL só remove os volumes efêmeros criados pelo seu próprio job; o inicializador Windows não remove volumes.

Antes do build, a CI converte deliberadamente o script de início para CRLF, como pode ocorrer no clone Windows. Confere a normalização para LF dentro da imagem e executa as suítes nesse ambiente iniciado; assim o teste cobre a inicialização real após essa conversão.

O parser PowerShell verifica a sintaxe do inicializador na CI. A instalação real do Docker Desktop/WSL no Windows precisa ser conferida na máquina do operador.

## Escopo validado e próximas entregas

O ambiente, o ensaio fictício e a [recuperação automatizada com arquivos](backup-postgresql.md) estão integrados. A suíte de backup também foi aprovada no Docker Desktop do operador. Consulte as evidências no [progresso](progresso.md).

O [roteiro funcional PostgreSQL foi aprovado no Windows do operador](relatorios/homologacao-postgresql-windows-2026-12-02.md). Em 02/12/2026, o operador confirmou que continuará testando sozinho no próprio computador. Fechamento estruturado, inventário, PRBs e mudanças estão implementados; a instalação local foi atualizada até a [v1.22.0](relatorios/v1.22.0-windows-2026-12-07.md). A entrada de outros testadores, a instalação operacional, a recuperação externa e uma eventual janela de troca serão preparadas em uma etapa futura. O ensaio não importa a base já digitada pelo operador.

## Ensaio de migração com dados fictícios

A preparação agora inclui um ensaio repetível em banco temporário. O gerador cria uma origem SQLite nova, com quatro usuários fictícios, grupos/permissões, vínculos sociais sem credenciais reais, foto, anexos públicos/internos, notificações e dois ciclos de resolução do mesmo chamado. Também inclui os catálogos criados pelas migrações do produto.

Após atualizar os arquivos do checkout, reconstrua o contêiner com o inicializador normal. Em seguida:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1 -EnsaiarMigracao
```

O ensaio cria e remove `test_nexaltri_test`, como a suíte anterior. Não abre o SQLite da sua instalação e não importa sobre `nexaltri_test`. Não execute duas suítes simultaneamente contra o mesmo banco temporário.

São comparados todos os modelos gerenciados da aplicação, incluindo IDs, campos, relações e associações de grupos/permissões. Listas de JSON mantêm sua ordem; as datas preservam microssegundos. Na carga do ensaio, a restauração das associações não gera eventos administrativos adicionais: o histórico original é comparado integralmente.

Depois da carga, a suíte verifica login, acesso autorizado, recusa a usuário alheio, sigilo de nota/anexo interno, dois ciclos, indicadores, CSV e integridade ZIP do Excel. Também cria novos usuários, chamados, comentários e ciclos para conferir as sequências de IDs. Essa verificação do arquivo Excel não substitui a validação Open XML completa já existente na CI principal.

O resultado é copiado para `artifacts/ensaio-migracao/relatorio.json`, com contagens e verificações, sem senhas, tokens ou conteúdo de chamados. A origem e os arquivos temporários são conferidos e descartados ao final. A CI executa o mesmo ensaio e publica somente esse relatório como artefato.

Este ensaio demonstra a transferência de uma origem fictícia na revisão atual do schema. Não é um importador de bases arbitrárias ou antigas e não transfere os dados que você digitou no portal. A recuperação PostgreSQL é validada pela [suíte de backup](backup-postgresql.md), separadamente deste ensaio de importação.

