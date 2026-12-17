$ErrorActionPreference = 'Stop'

$state = Join-Path $PSScriptRoot '.skillmirror-processes.json'

if (-not (Test-Path -LiteralPath $state)) {
    Write-Host 'No recorded SkillMirror processes.'
    return
}

$data = ConvertFrom-Json -InputObject (
    Get-Content -LiteralPath $state -Raw
)

$records = @($data)

foreach ($record in $records) {

    if ($null -eq $record.id -or
        @($record.id).Count -ne 1) {
        throw 'Invalid process record.'
    }

    $processId = [int]$record.id

    $p = Get-Process -Id $processId `
        -ErrorAction SilentlyContinue

    if ($null -eq $p) {
        Write-Host "Process $processId already stopped."
        continue
    }

    $sameName = $p.ProcessName -eq $record.name

    $sameTime = (
        $p.StartTime.ToUniversalTime().Ticks.ToString() `
        -eq [string]$record.started
    )

    if (-not ($sameName -and $sameTime)) {
        Write-Warning "Skipped mismatched PID $processId"
        continue
    }

    & taskkill.exe /PID $processId /T /F

    if ($LASTEXITCODE -ne 0) {
        throw "Unable to stop process tree $processId"
    }

    Write-Host "[PASS] Stopped process tree $processId"
}

$remaining = @(
    Get-NetTCPConnection -State Listen `
        -ErrorAction SilentlyContinue |
    Where-Object {
        $_.LocalPort -in 8000,5173
    }
)

if ($remaining.Count -gt 0) {

    $remaining |
        Select-Object LocalPort, OwningProcess |
        Format-Table -AutoSize

    throw 'Application ports remain occupied. State retained for inspection.'
}

Remove-Item -LiteralPath $state

Write-Host '[PASS] Application ports released'
Write-Host '[PASS] Process state removed'
Write-Host 'SkillMirror shutdown completed.'
