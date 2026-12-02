# Atualização e recuperação

[Índice](README.md) · [Configuração](configuracao.md) · [Versionamento](versionamento.md)

## Princípios

Código vem do Git; usuários, chamados, uploads e configuração pertencem à instalação. Atualize uma revisão aprovada, faça backup conforme o backend e preserve os arquivos locais. Execute um comando por vez e pare se houver erro.

| Ambiente | Procedimento |
| --- | --- |
| PostgreSQL de testes, porta 8001 | Preservar `.env` e volumes; atualizar Git; reconstruir a imagem pelo inicializador |
| Desenvolvimento SQLite, porta 8000 | Parar portal/alertas; backup de banco + uploads; atualizar dependências/código; migrar; validar; reiniciar |
| Homologação HTTPS SQLite | Procedimento de [homologação](homologacao.md), com todos os escritores parados e backup completo |

## Trocar um ZIP por um clone

O Git exige uma pasta de destino nova ou vazia. Não execute `git clone` sobre a pasta extraída do ZIP.

No exemplo abaixo, a pasta antiga chama-se `nexaltri-postgres-teste` e o novo clone `nexaltri-git`; ambas ficam na mesma pasta pai. Ajuste os nomes se necessário. Para reutilizar o mesmo PostgreSQL de testes:

```powershell
git clone --branch main https://github.com/sonmook/portal-chamados.git nexaltri-git
cd .\nexaltri-git
Copy-Item "..\nexaltri-postgres-teste\deploy\postgres-teste\.env" ".\deploy\postgres-teste\.env"
```

Confira a cópia antes de iniciar. Se ela falhar, não deixe o inicializador gerar outra configuração sobre volumes que já existem. O Compose usa o nome fixo `nexaltri-postgres-teste`, compartilhando esses volumes entre os checkouts: outra pasta não cria uma instalação independente.

Depois de preservar a configuração:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1
```

O build recebe o código do novo clone; dados e uploads permanecem nos volumes do mesmo projeto. Para um banco SQLite localizado na pasta antiga, apenas copiar esse `.env` não transfere os dados: use o procedimento de backup/recuperação SQLite antes de substituir a instalação.

## Atualizar PostgreSQL de testes

Com Docker Desktop pronto, na pasta do clone:

```powershell
git status --short
git switch main
git pull --ff-only
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1
```

Revise qualquer alteração local mostrada pelo primeiro comando. Se o Git recusar a troca/atualização por modificações, preserve o trabalho e resolva o conflito; não use reset destrutivo para contornar a mensagem. A opção `--ff-only` evita criar um merge local inesperado.

O inicializador reconstrói e aguarda banco/aplicação saudáveis. Migrações de testes são aplicadas na inicialização do app. A senha já configurada e os volumes são preservados. Após o sucesso, abra a porta 8001 e valide o cenário necessário:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1 -Validar
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1 -EnsaiarMigracao
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1 -ValidarBackup
```

Execute as suítes **separadamente e em sequência**; usam o mesmo banco temporário. Não execute duas ao mesmo tempo. Os ensaios usam origem fictícia e não substituem os dados digitados no portal de testes. `-Parar` encerra sem remover volumes. A exclusão de volumes é uma operação diferente e não faz parte da atualização.

Para uma validação ampla, use `-ValidarCompleto` no lugar desses três grupos: ele executa toda a suíte Django, que já inclui ambiente, migração e recuperação, e publica o resumo da regressão. [Execução e limites](postgresql-testes.md#regressão-django-completa).

## Atualizar SQLite local

Pare o inicializador com Ctrl+C e aguarde o encerramento do portal/alertas. Pare também outros processos que gravem banco/uploads. Antes de atualizar, crie uma cópia completa com o Python da venv e um destino novo:

```powershell
$backupNexaltri = Join-Path (Get-Location).Path ("backups\antes-atualizacao-" + (Get-Date -Format 'yyyyMMdd-HHmmss'))
.\.venv\Scripts\python.exe manage.py backup_homologacao $backupNexaltri --confirmar-escritores-parados
```

Esse comando é para SQLite. A confirmação é uma declaração do operador, não uma detecção automática de todos os escritores. Preserve o backup fora do ambiente que está sendo atualizado quando preparar a operação real.

Após conferir o backup:

```powershell
git status --short
git switch main
git pull --ff-only
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe scripts/validar_atualizacao.py
.\iniciar-portal.cmd
```

No Linux, use `.venv/bin/python` e `scripts/iniciar_local.py`. Não recrie a conta administrativa, o banco, a chave local ou os uploads para aplicar uma atualização. Para homologação/produção também existem coleta de estáticos, proxy e processos próprios; siga [o procedimento HTTPS](homologacao.md).

## Se a inicialização falhar

No PostgreSQL, o inicializador exibe logs de app/banco. Também é possível consultá-los:

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml logs --no-color --tail 100 app banco
```

`set: Illegal option -` indica CRLF no script Linux em revisões antigas. A correção está integrada: `.gitattributes` define LF e o build normaliza o arquivo. Atualize a revisão e reconstrua. Erros de autenticação após trocar de pasta exigem conferir a configuração anterior; não remova o volume como primeiro passo. Outros erros devem ser avaliados pelo log.

## Recuperação e retorno de versão

Voltar somente o código não desfaz migrações nem recupera dados. Use código compatível com o schema e um backup completo conhecido; restaure em destino novo, confira dados/acesso e só então planeje a troca da instalação.

- PostgreSQL de testes: [guia de criação, integridade e recuperação](backup-postgresql.md).
- SQLite/Compose HTTPS: [backup e restauração](homologacao.md#backup-e-restauração).

A recuperação automatizada já validada usa dados fictícios. Uma cópia externa, agendamento, retenção e recuperação operacional precisam ser preparados para a instalação escolhida. [Progresso](progresso.md).
