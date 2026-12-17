$ErrorActionPreference = 'Stop'
$state = Join-Path $PSScriptRoot '.skillmirror-processes.json'
if (-not (Test-Path $state)) { Write-Host 'No recorded SkillMirror processes.'; return }
$records = @(Get-Content -LiteralPath $state -Raw | ConvertFrom-Json)
foreach ($record in $records) {
    $p = Get-Process -Id ([int]$record.id) -ErrorAction SilentlyContinue
    if ($null -eq $p) { continue }
    if ($p.ProcessName -eq $record.name -and $p.StartTime.ToUniversalTime().Ticks.ToString() -eq $record.started) {
        Stop-Process -Id $p.Id -ErrorAction Stop
        Write-Host "Stopped recorded process $($p.Id)"
    } else { Write-Warning "Skipped reused or mismatched PID $($record.id)" }
}
Remove-Item -LiteralPath $state
Write-Host 'Recorded SkillMirror processes stopped or already absent.'
