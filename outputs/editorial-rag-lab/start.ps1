$ErrorActionPreference = 'Stop'
$labRoot = $PSScriptRoot
$nodePath = 'C:/Users/ZEA/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe'
if (-not (Test-Path -LiteralPath $nodePath)) { throw 'Bundled Node.js was not found.' }
if (Get-NetTCPConnection -LocalPort 8777 -State Listen -ErrorAction SilentlyContinue) {
    Write-Output 'Port 8777 is already in use. Check http://127.0.0.1:8777 before starting another process.'
    return
}
$logPath = Join-Path $labRoot 'logs'
New-Item -ItemType Directory -Path $logPath -Force | Out-Null
$entryPath = Join-Path $labRoot 'src/server.mjs'
$labProcess = Start-Process -FilePath $nodePath -ArgumentList @('"' + $entryPath + '"') -WorkingDirectory $labRoot -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logPath 'server.log') -RedirectStandardError (Join-Path $logPath 'server-error.log') -PassThru
$labProcess.Id | Set-Content -LiteralPath (Join-Path $labRoot '.lab.pid')
Write-Output "Started PID $($labProcess.Id): http://127.0.0.1:8777"
