$ErrorActionPreference = 'Stop'
$pidFile = Join-Path $PSScriptRoot '.lab.pid'
if (-not (Test-Path -LiteralPath $pidFile)) { Write-Output 'No recorded lab process.'; return }
$labProcessId = [int](Get-Content -LiteralPath $pidFile)
$entryPath = Join-Path $PSScriptRoot 'src/server.mjs'
$labProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $labProcessId" -ErrorAction SilentlyContinue
if ($labProcess -and $labProcess.Name -eq 'node.exe' -and $labProcess.CommandLine.Contains($entryPath)) {
    Stop-Process -Id $labProcessId
    Write-Output "Stopped editorial lab PID $labProcessId"
} else {
    Write-Output 'Recorded process is absent or does not match this lab; nothing stopped.'
}
