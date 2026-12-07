param(
    [string]$Remote = 'https://rpc.onyx.testnets.gno.land:443',
    [string]$ChainId = 'onyx-1'
)
$ErrorActionPreference = 'Stop'
python (Join-Path $PSScriptRoot 'scripts/deploy.py') --remote $Remote --chain-id $ChainId
if ($LASTEXITCODE -ne 0) { throw 'Deployment stopped; inspect the recorded stage before retrying.' }
