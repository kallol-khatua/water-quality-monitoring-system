$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (!(Test-Path -LiteralPath '.env')) { throw 'Create .env using the README setup instructions first.' }
$pythonExe = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
if (!(Test-Path -LiteralPath $pythonExe)) {
    python -m venv .venv
    if ($LASTEXITCODE) { throw 'Virtual environment creation failed.' }
}
& $pythonExe -m pip install -r requirements.txt
if ($LASTEXITCODE) { throw 'Backend dependency installation failed.' }
Push-Location frontend
try {
    npm.cmd ci
    if ($LASTEXITCODE) { throw 'Frontend dependency installation failed.' }
    npm.cmd run build
    if ($LASTEXITCODE) { throw 'Frontend build failed.' }
} finally { Pop-Location }
# An optional workspace-local cluster can be restarted after a Windows reboot.
$localCluster = Join-Path $PSScriptRoot '.local-postgres.json'
if (Test-Path -LiteralPath $localCluster) {
    $cluster = Get-Content -Raw -LiteralPath $localCluster | ConvertFrom-Json
    & (Join-Path $cluster.bin 'pg_ctl.exe') -D $cluster.data status | Out-Null
    if ($LASTEXITCODE -ne 0) {
        & (Join-Path $cluster.bin 'pg_ctl.exe') -D $cluster.data -l $cluster.log -o "-h 127.0.0.1 -p $($cluster.port)" start
        if ($LASTEXITCODE) { throw 'The local PostgreSQL cluster could not start.' }
    }
}
& $pythonExe -m backend.cli migrate
if ($LASTEXITCODE) { throw 'Database setup failed. Check DATABASE_URL.' }
Write-Host 'Current is available at http://127.0.0.1:8000 while this process is running.'
& $pythonExe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

