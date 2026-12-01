# Ambiente local de testes com PostgreSQL

[Índice](README.md) · [Configuração](configuracao.md) · [Atualização e troca de pasta](atualizacao.md)

Esta preparação corresponde à etapa 0 do plano de evolução. O perfil `core.settings_postgres_test` usa um banco novo chamado `nexaltri_test`, arquivos próprios e servidor local em **http://127.0.0.1:8001/**. O ensaio fictício de migração e a [recuperação PostgreSQL com arquivos privados](backup-postgresql.md) possuem validações próprias; a instalação operacional e a importação de uma base existente continuam como próximas etapas.

## Recomendação para o Windows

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

O workflow **Ambiente PostgreSQL de testes** constrói o mesmo Compose, aguarda banco e portal, confere as migrações e executa os testes acima. A CI normal continua validando o produto atual. O workflow de PostgreSQL só remove os volumes efêmeros criados pelo seu próprio job; o inicializador Windows não remove volumes.

Antes do build, a CI converte deliberadamente o script de início para CRLF, como pode ocorrer no clone Windows. Confere a normalização para LF dentro da imagem e executa as suítes nesse ambiente iniciado; assim o teste cobre a inicialização real após essa conversão.

O parser PowerShell verifica a sintaxe do inicializador na CI. A instalação real do Docker Desktop/WSL no Windows precisa ser conferida na máquina do operador.

## Escopo validado e próximas entregas

O ambiente, o ensaio fictício e a [recuperação automatizada com arquivos](backup-postgresql.md) estão integrados. A suíte de backup também foi aprovada no Docker Desktop do operador. Consulte as evidências no [progresso](progresso.md).

Permanecem como próximas etapas a ampliação da homologação funcional PostgreSQL, a conferência de recuperação externa/configuração operacional e, depois, a janela de troca da instalação escolhida. O ensaio não importa a base já digitada pelo operador.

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

