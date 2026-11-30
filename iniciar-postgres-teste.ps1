param([switch]$Parar, [switch]$Validar)
$ErrorActionPreference = 'Stop'
if ($Parar -and $Validar) { throw 'Use -Parar ou -Validar, separadamente.' }
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    throw 'Instale e abra o Docker Desktop com WSL 2. Consulte docs/postgresql-testes.md.'
}
& docker info --format '{{.OSType}}' | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Abra o Docker Desktop e aguarde o mecanismo Linux ficar pronto.' }
& docker compose version | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Docker Compose indisponivel. Atualize o Docker Desktop.' }

$nexaltriEnv = Join-Path $PSScriptRoot 'deploy/postgres-teste/.env'
if (-not (Test-Path $nexaltriEnv)) {
    if ($Parar -or $Validar) { throw 'Inicie primeiro o ambiente com .\iniciar-postgres-teste.ps1.' }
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
} else {
    & docker @nexaltriCompose up -d --build --wait --wait-timeout 180
    if ($LASTEXITCODE -eq 0) {
        Write-Host 'Nexaltri de testes: http://127.0.0.1:8001/'
        Write-Host 'Crie seu administrador e os dados ficticios conforme docs/postgresql-testes.md.'
    }
}
if ($LASTEXITCODE -ne 0) { throw 'A operacao falhou. Confira a mensagem do Docker acima.' }

