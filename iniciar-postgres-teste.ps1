param([switch]$Parar, [switch]$Validar, [switch]$EnsaiarMigracao, [switch]$ValidarBackup, [switch]$ValidarCompleto, [switch]$HomologarNavegador)
$ErrorActionPreference = 'Stop'
if (([int]$Parar.IsPresent + [int]$Validar.IsPresent + [int]$EnsaiarMigracao.IsPresent + [int]$ValidarBackup.IsPresent + [int]$ValidarCompleto.IsPresent + [int]$HomologarNavegador.IsPresent) -gt 1) {
    throw 'Use -Parar, -Validar, -EnsaiarMigracao, -ValidarBackup, -ValidarCompleto ou -HomologarNavegador, separadamente.'
}
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw 'Instale e abra o Docker Desktop com WSL 2. Consulte docs/postgresql-testes.md.'
}
& docker info --format '{{.OSType}}' | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Abra o Docker Desktop e aguarde o mecanismo Linux ficar pronto.' }
& docker compose version | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Docker Compose indisponivel. Atualize o Docker Desktop.' }

$nexaltriEnv = Join-Path $PSScriptRoot 'deploy/postgres-teste/.env'
if (-not (Test-Path $nexaltriEnv)) {
    if ($Parar -or $Validar -or $EnsaiarMigracao -or $ValidarBackup -or $ValidarCompleto -or $HomologarNavegador) { throw 'Inicie primeiro o ambiente com .\iniciar-postgres-teste.ps1.' }
    $nexaltriRng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try {
        $nexaltriBytes = New-Object byte[] 48
        $nexaltriRng.GetBytes($nexaltriBytes)
        $nexaltriPassword = [Convert]::ToBase64String($nexaltriBytes)
        $nexaltriRng.GetBytes($nexaltriBytes)
        $nexaltriSecret = [Convert]::ToBase64String($nexaltriBytes)
        $nexaltriText = "NEXALTRI_PG_PASSWORD=$nexaltriPassword`nNEXALTRI_TEST_SECRET=$nexaltriSecret`n"
        # CreateNew preserva uma configuracao existente em inicializacoes concorrentes.
        $nexaltriStream = [IO.File]::Open($nexaltriEnv, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
        try {
            $nexaltriUtf8 = [Text.UTF8Encoding]::new($false)
            $nexaltriEncoded = $nexaltriUtf8.GetBytes($nexaltriText)
            $nexaltriStream.Write($nexaltriEncoded, 0, $nexaltriEncoded.Length)
        } finally { $nexaltriStream.Dispose() }
    } finally { $nexaltriRng.Dispose() }
}
$nexaltriCompose = @('compose', '--env-file', $nexaltriEnv, '-f', (Join-Path $PSScriptRoot 'deploy/postgres-teste/compose.yml'))
if ($Parar) {
    & docker @nexaltriCompose down
} elseif ($Validar) {
    & docker @nexaltriCompose exec -T app python manage.py test helpdesk.test_postgres_ambiente helpdesk.test_reabertura.ReaberturaTests --verbosity 2
} elseif ($HomologarNavegador) {
    & docker @nexaltriCompose exec -T banco pg_isready -U nexaltri_test -d postgres
    if ($LASTEXITCODE -ne 0) { throw 'Inicie primeiro o ambiente PostgreSQL com o inicializador normal.' }
    $nexaltriEmExecucao = & docker @nexaltriCompose --profile homologacao ps --status running -q navegador
    if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel conferir o servico de homologacao.' }
    if ($nexaltriEmExecucao) { throw 'Ja existe uma homologacao no navegador em execucao. Aguarde sua conclusao.' }
    $nexaltriContainerAnterior = & docker @nexaltriCompose --profile homologacao ps -a -q navegador
    if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel identificar a execucao anterior.' }
    $nexaltriCommitAnterior = $env:NEXALTRI_VALIDACAO_COMMIT
    try {
        $env:NEXALTRI_VALIDACAO_COMMIT = ''
        if (Get-Command git -ErrorAction SilentlyContinue) {
            $nexaltriRevisao = & git -C $PSScriptRoot rev-parse HEAD 2>$null
            if ($LASTEXITCODE -eq 0) { $env:NEXALTRI_VALIDACAO_COMMIT = $nexaltriRevisao }
        }
        & docker @nexaltriCompose --profile homologacao up --build --no-deps --force-recreate --abort-on-container-exit --exit-code-from navegador navegador
        $nexaltriResultado = $LASTEXITCODE
    } finally {
        $env:NEXALTRI_VALIDACAO_COMMIT = $nexaltriCommitAnterior
    }
    $nexaltriContainerAtual = & docker @nexaltriCompose --profile homologacao ps -a -q navegador
    if ($LASTEXITCODE -ne 0 -or -not $nexaltriContainerAtual -or $nexaltriContainerAtual -eq $nexaltriContainerAnterior) {
        throw 'A nova execucao nao foi criada. Confira o build; evidencias antigas nao serao copiadas.'
    }
    $nexaltriPasta = 'artifacts/homologacao-postgresql/' + (Get-Date -Format 'yyyyMMdd-HHmmss-fff')
    $nexaltriRelatorio = Join-Path $PSScriptRoot $nexaltriPasta
    New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot 'artifacts/homologacao-postgresql') | Out-Null
    New-Item -ItemType Directory -Path $nexaltriRelatorio | Out-Null
    & docker @nexaltriCompose --profile homologacao cp navegador:/app/artifacts/homologacao-postgresql/. $nexaltriRelatorio
    if ($LASTEXITCODE -ne 0) { throw 'A homologacao nao produziu evidencias copiaveis. Confira o build e os logs acima.' }
    Write-Host "Evidencias do navegador: $nexaltriRelatorio"
    Write-Host ('Resumo conjunto: ' + (Join-Path $nexaltriRelatorio 'resumo.json'))
    if ($nexaltriResultado -ne 0) { throw 'A homologacao no navegador falhou. Confira os logs, resumo.json e os resultados de cada roteiro (raiz e prbs/).' }
} elseif ($ValidarCompleto) {
    & docker @nexaltriCompose exec -T app python manage.py check --fail-level WARNING
    if ($LASTEXITCODE -ne 0) { throw 'A configuracao falhou; a suite completa nao foi iniciada.' }
    & docker @nexaltriCompose exec -T app python manage.py makemigrations --check --dry-run
    if ($LASTEXITCODE -ne 0) { throw 'Ha inconsistencias de migracao; a suite completa nao foi iniciada.' }
    $nexaltriCommit = ''
    if (Get-Command git -ErrorAction SilentlyContinue) {
        $nexaltriRevisao = & git -C $PSScriptRoot rev-parse HEAD 2>$null
        if ($LASTEXITCODE -eq 0) { $nexaltriCommit = $nexaltriRevisao }
    }
    & docker @nexaltriCompose exec -T -e "NEXALTRI_VALIDACAO_COMMIT=$nexaltriCommit" app python manage.py test --testrunner core.runner_postgresql.RunnerPostgresql --noinput --verbosity 2
    $nexaltriResultado = $LASTEXITCODE
    $nexaltriRelatorio = Join-Path $PSScriptRoot 'artifacts/postgresql-completo'
    New-Item -ItemType Directory -Force -Path $nexaltriRelatorio | Out-Null
    & docker @nexaltriCompose cp app:/app/artifacts/postgresql-completo/relatorio.json (Join-Path $nexaltriRelatorio 'relatorio.json')
    if ($LASTEXITCODE -ne 0) { throw 'Nao foi possivel copiar o relatorio da suite completa. Confira a saida dos testes.' }
    Write-Host "Relatorio da regressao: $nexaltriRelatorio\relatorio.json"
    if ($nexaltriResultado -ne 0) { throw 'A regressao PostgreSQL falhou. Confira os testes e o relatorio.' }
} elseif ($ValidarBackup) {
    & docker @nexaltriCompose exec -T app python manage.py test helpdesk.test_backup_postgres --verbosity 2
    if ($LASTEXITCODE -ne 0) { throw 'A validacao do backup falhou. Confira a mensagem acima.' }
    $nexaltriRelatorio = Join-Path $PSScriptRoot 'artifacts/backup-postgresql'
    New-Item -ItemType Directory -Force -Path $nexaltriRelatorio | Out-Null
    & docker @nexaltriCompose cp app:/app/artifacts/backup-postgresql/relatorio.json (Join-Path $nexaltriRelatorio 'relatorio.json')
    if ($LASTEXITCODE -eq 0) { Write-Host "Relatorio da recuperacao: $nexaltriRelatorio\relatorio.json" }
} elseif ($EnsaiarMigracao) {
    & docker @nexaltriCompose exec -T app python manage.py test helpdesk.test_migracao_postgres --verbosity 2
    if ($LASTEXITCODE -ne 0) { throw 'O ensaio de migracao falhou. Confira a mensagem acima.' }
    $nexaltriRelatorio = Join-Path $PSScriptRoot 'artifacts/ensaio-migracao'
    New-Item -ItemType Directory -Force -Path $nexaltriRelatorio | Out-Null
    & docker @nexaltriCompose cp app:/app/artifacts/ensaio-migracao/relatorio.json (Join-Path $nexaltriRelatorio 'relatorio.json')
    if ($LASTEXITCODE -eq 0) { Write-Host "Relatorio do ensaio: $nexaltriRelatorio\relatorio.json" }
} else {
    & docker @nexaltriCompose up -d --build --wait --wait-timeout 180
    if ($LASTEXITCODE -ne 0) {
        Write-Host 'Falha ao iniciar. Ultimas mensagens da aplicacao e do banco:'
        & docker @nexaltriCompose logs --no-color --tail 100 app banco
        throw 'O ambiente nao iniciou. Confira os logs acima.'
    }
    if ($LASTEXITCODE -eq 0) {
        Write-Host 'Nexaltri de testes: http://127.0.0.1:8001/'
        Write-Host 'Crie seu administrador e os dados ficticios conforme docs/postgresql-testes.md.'
    }
}
if ($LASTEXITCODE -ne 0) { throw 'A operacao falhou. Confira a mensagem do Docker acima.' }

