param(
    [Parameter(Mandatory=$true)][ValidateSet('start','stop','check')][string]$Action,
    [switch]$NoBrowser
)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$python = if ($env:HCMC_PYTHON) { $env:HCMC_PYTHON } else {
    Join-Path (Get-Location) '.runtime/phase03c-dl/Scripts/python.exe'
}
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { throw 'Project Python runtime missing. See reports/phase04/LOCAL_LAUNCHER_GUIDE.md.' }
$env:OMP_NUM_THREADS = '2'
$env:OPENBLAS_NUM_THREADS = '2'
if ($Action -eq 'stop') { & $python -m scripts.backend_server stop; exit $LASTEXITCODE }
$check = & $python -m scripts.backend_server check
$result = $LASTEXITCODE
if ($result -ne 0) { Write-Output $check; exit $result }
if ($Action -eq 'check') { Write-Output $check; exit 0 }
$state = $check | ConvertFrom-Json
$root = if ($env:HCMC_DATA) { $env:HCMC_DATA } else { Join-Path (Get-Location) 'outputs/phase04-backend' }
$address = 'http://' + $state.bind
$proc = $null
if (-not $state.owned_backend_running) {
    $id = Get-Date -Format 'yyyyMMdd-HHmmss-fff'
    $launch = @{
        FilePath=$python; ArgumentList=@('-m','scripts.backend_server','serve')
        WorkingDirectory=(Get-Location).Path; WindowStyle='Hidden'; PassThru=$true
        RedirectStandardOutput=(Join-Path $root "server-$id.out.log")
        RedirectStandardError=(Join-Path $root "server-$id.err.log")
    }
    $proc = Start-Process @launch
}
$deadline = [DateTime]::UtcNow.AddSeconds(25)
do {
    try {
        $health = Invoke-RestMethod -Uri "$address/health/ready" -TimeoutSec 2
        if ($health.status -eq 'READY') {
            Write-Output "Backend READY at $address"
            if (-not $NoBrowser) { Start-Process $address }
            exit 0
        }
    } catch {
        if ($proc -and $proc.HasExited) { throw "Backend exited. See logs in $root" }
    }
    Start-Sleep -Milliseconds 300
} while ([DateTime]::UtcNow -lt $deadline)
throw "Backend did not become ready. See logs in $root"
