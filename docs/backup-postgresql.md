# Backup e recuperação do PostgreSQL de testes

Esta entrega acrescenta cópia lógica do PostgreSQL e dos arquivos privados, com recuperação em banco e diretório novos. O procedimento inicial destina-se ao ambiente local de testes da etapa 0. A instalação operacional ainda depende de configuração, dimensionamento e homologação próprios.

O backup contém `database.dump` em formato custom, `media/` com os arquivos privados e `manifest.json`. O manifesto registra formato/backend, versão da aplicação, versão principal do PostgreSQL, hashes dos arquivos e inventário de conteúdo das tabelas e sequências. Credenciais de conexão não são incluídas no manifesto nem na linha de comando. O dump e os arquivos contêm os dados do portal e devem permanecer privados.

## Validar automaticamente

Após atualizar os arquivos desta entrega, reconstrua o ambiente com o inicializador normal. Depois execute no PowerShell:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1 -ValidarBackup
```

A suíte cria uma origem fictícia em PostgreSQL a partir do ensaio SQLite, gera um dump real, recupera em outro banco e outra pasta e compara tabelas, registros, sequências e arquivos. Em processo separado, repete login, acesso a notas/anexos, consulta de ciclos, indicadores, CSV/Excel e criação de novos IDs na cópia recuperada. Também testa recusa de destino existente, corrupção, anexo ausente e falha de recuperação.

O teste usa `test_nexaltri_test` e bancos novos com prefixo `nexaltri_restore_`, que ele próprio cria e remove. O portal `nexaltri_test` não é o destino da suíte. Não execute duas suítes simultaneamente contra o mesmo banco temporário. O resumo é copiado para `artifacts/backup-postgresql/relatorio.json`; somente esse relatório é publicado como artefato da CI.

## Criar uma cópia do portal de testes

Primeiro, pare o contêiner do portal e todos os outros processos que possam gravar nesse banco e nesses uploads. O Compose atual de testes possui `app` e `banco`; o banco permanece disponível para gerar o dump. Se houver outro processo escrevendo, ele também precisa ser parado.

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml stop app
```

Escolha um nome novo para a cópia. O exemplo usa `/data/backups/pg-ensaio-01`, fora de `/data/private`:

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml run --rm --no-deps app python manage.py backup_postgres_teste criar /data/backups/pg-ensaio-01 --confirmar-escritores-parados
```

O comando exige a confirmação dos escritores parados, recusa diretório existente e compara a origem antes/depois. A confirmação é uma declaração do operador; não encerra nem detecta todos os escritores. O `pg_dump` produz uma cópia consistente do banco, mas a pausa também é necessária para manter banco e arquivos do mesmo ponto da operação.

Ao terminar a cópia, reinicie o portal, inclusive se a tentativa falhar:

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml start app
```

Guarde também uma cópia fora do volume do contêiner. Crie a pasta `backups` no checkout e copie para um destino local ainda inexistente:

```powershell
New-Item -ItemType Directory -Force .\backups | Out-Null
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml cp app:/data/backups/pg-ensaio-01 .\backups\pg-ensaio-01
```

A pasta `backups/` é ignorada pelo Git e pelo build. A política de retenção, cópia externa e objetivos de recuperação serão definidos para a instalação operacional.

## Verificar a cópia

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml run --rm --no-deps app python manage.py backup_postgres_teste verificar /data/backups/pg-ensaio-01
```

Essa etapa confere formato, lista de arquivos, hashes e completude das referências de anexos e fotos. Recusa links simbólicos, arquivos especiais, caminhos inválidos, arquivos adicionais e componentes ausentes. A recuperação efetiva abaixo é a verificação de que o dump reconstrói o banco.

## Recuperar em um destino separado

O usuário PostgreSQL configurado precisa ter permissão para criar um banco novo. A versão principal deve ser a mesma da cópia; esta entrega usa PostgreSQL 18. O código deve ser compatível com a versão da aplicação registrada no manifesto.

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml run --rm --no-deps app python manage.py backup_postgres_teste restaurar /data/backups/pg-ensaio-01 --banco-novo nexaltri_restore_ensaio01 --destino /data/recuperacoes/ensaio01
```

O banco deve começar com `nexaltri_restore_` e ter nome novo. O comando recusa banco e diretório existentes. Usa `pg_restore --single-transaction --exit-on-error`, sem sobrescrever o banco do portal, e confere conteúdo/sequências e arquivos recuperados. Em caso de erro, tenta remover somente o banco e a pasta que a própria tentativa criou; a origem e a cópia não são substituídas. Se a infraestrutura impedir a limpeza, verifique o erro e os destinos da tentativa antes de repetir.

Para usar uma cópia salva fora do contêiner em uma instalação de testes nova, primeiro inicie o ambiente vazio e importe para um diretório novo. O exemplo abaixo assume que `backups/pg-ensaio-01` está completo no computador. A preparação recusa um diretório importado já existente; o ajuste de proprietário aplica-se somente a essa nova cópia:

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml exec -u root app sh -c 'mkdir -p /data/backups && mkdir /data/backups/importado-01'
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml cp .\backups\pg-ensaio-01\. app:/data/backups/importado-01/
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml exec -u root app chown -R 10001:10001 /data/backups/importado-01
```

Confira o código de saída de cada comando antes do seguinte. Depois use `/data/backups/importado-01` como origem do comando de verificar/restaurar, sempre com banco e pasta de recuperação novos. O servidor e o usuário de conexão precisam ser configurados antes. Esse caminho manual de transferência externa ainda precisa ser conferido na instalação escolhida.

`pg_dump` não copia usuários/roles globais do PostgreSQL: o destino é criado para o usuário configurado; `--no-owner --no-privileges` não reproduz grants de infraestrutura externos ao portal. As permissões de negócio do Django fazem parte das tabelas e são conferidas na recuperação.

Restaure somente cópias da sua própria instalação ou de origem confiável. O arquivo de dump contém instruções executadas no PostgreSQL; hashes detectam alterações em relação ao manifesto e não autenticam a origem de uma cópia recebida.

## Abrir o portal recuperado

Para uma conferência manual separada na porta 8002:

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml run --rm --no-deps -p 127.0.0.1:8002:8000 -e DJANGO_SETTINGS_MODULE=core.settings_postgres_restore_test -e NEXALTRI_RESTORE_DB=nexaltri_restore_ensaio01 -e NEXALTRI_RESTORE_MEDIA=/data/recuperacoes/ensaio01/media app python manage.py runserver 0.0.0.0:8000 --noreload
```

Abra `http://127.0.0.1:8002/` e use uma conta que já existia no backup. Ctrl+C encerra somente esse servidor de conferência. A validação automática utiliza o mesmo perfil em um processo próprio, com sua base fictícia.

Este backup é uma cópia lógica completa com arquivos. Replicação, recuperação ponto no tempo (PITR), agendamento, retenção e restauração operacional em infraestrutura externa permanecem fora desta entrega. O procedimento SQLite continua separado.

Referências: [PostgreSQL — pg_dump](https://www.postgresql.org/docs/18/app-pgdump.html), [pg_restore](https://www.postgresql.org/docs/18/app-pgrestore.html) e [estratégias de backup](https://www.postgresql.org/docs/18/backup.html).
