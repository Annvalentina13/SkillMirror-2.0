$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$state = Join-Path $root '.skillmirror-processes.json'
$python = Join-Path $root 'backend\.venv\Scripts\python.exe'
$node = (Get-Command node.exe -ErrorAction Stop).Source
$vite = Join-Path $root 'frontend\node_modules\vite\bin\vite.js'
if (Test-Path $state) { throw 'Process state exists. Run stop_skillmirror.ps1 first.' }
foreach ($path in @($python, $vite, (Join-Path $root '.env'))) {
    if (-not (Test-Path $path)) { throw "Missing prerequisite: $path" }
}
foreach ($port in @(8000,5173)) {
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) { throw "Port $port is already occupied." }
}
if (-not (Test-NetConnection localhost -Port 5433 -InformationLevel Quiet -WarningAction SilentlyContinue)) { throw 'PostgreSQL is not reachable on port 5433.' }
$started = @()
try {
    $backend = Start-Process -FilePath $python -ArgumentList '-m uvicorn app.main:app --host 127.0.0.1 --port 8000' -WorkingDirectory (Join-Path $root 'backend') -PassThru
    $started += $backend
    $frontend = Start-Process -FilePath $node -ArgumentList ('"' + $vite + '" --host 127.0.0.1 --port 5173 --strictPort') -WorkingDirectory (Join-Path $root 'frontend') -PassThru
    $started += $frontend
    $records = @($started | ForEach-Object { @{ id = $_.Id; started = $_.StartTime.ToUniversalTime().Ticks.ToString(); name = $_.ProcessName } })
    ConvertTo-Json -InputObject $records | Set-Content -LiteralPath $state -Encoding utf8
    Write-Host 'Processes launched. Check both windows for startup errors.'
    Write-Host 'Frontend: http://127.0.0.1:5173'
    Write-Host 'API docs: http://127.0.0.1:8000/docs'
    Write-Host 'Stop with .\stop_skillmirror.ps1'
} catch {
    foreach ($p in $started) { if (-not $p.HasExited) { Stop-Process -Id $p.Id -ErrorAction SilentlyContinue } }
    Remove-Item -LiteralPath $state -ErrorAction SilentlyContinue
    throw
}
