$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
$env:GNOHOME = Join-Path $projectRoot 'tools/gnohome'
$env:GNOROOT = Join-Path $projectRoot 'tools/gno-src'
Push-Location $PSScriptRoot
try {
    & (Join-Path $projectRoot 'tools/gno.exe') test -v .
    if ($LASTEXITCODE -ne 0) { throw 'Gno tests failed' }
} finally { Pop-Location }
