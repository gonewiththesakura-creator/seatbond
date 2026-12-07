param(
    [string]$Remote = 'https://rpc.onyx.testnets.gno.land:443',
    [string]$ChainId = 'onyx-1',
    [switch]$Resume
)
$ErrorActionPreference = 'Stop'
$deployArgs = @('--remote', $Remote, '--chain-id', $ChainId)
if ($Resume) { $deployArgs += '--resume' }
python (Join-Path $PSScriptRoot 'scripts/deploy.py') @deployArgs
if ($LASTEXITCODE -ne 0) { throw 'Deployment stopped; inspect the recorded stage before retrying.' }
