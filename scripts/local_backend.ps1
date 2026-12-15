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
$root = $state.data_path
$address = 'http://' + $state.bind
$launchPid = $null
if (-not $state.owned_backend_running) {
    $launch = & $python -m scripts.backend_server launch
    if ($LASTEXITCODE -ne 0) { throw "Backend failed to launch. See logs in $root" }
    $launchPid = ($launch | ConvertFrom-Json).pid
}
$deadline = [DateTime]::UtcNow.AddSeconds(25)
do {
    try {
        $health = Invoke-RestMethod -Uri "$address/health/ready" -TimeoutSec 2
        $owner = Get-Content -LiteralPath (Join-Path $root 'launcher.json') -Raw | ConvertFrom-Json
        if ($health.status -eq 'READY' -and $health.pid -eq $owner.pid -and
            $owner.port -eq ([uri]$address).Port) {
            Write-Output "Backend READY at $address"
            if ($state.lan) {
                Write-Output "Mang noi bo (LAN): may khac trong cung mang mo mot trong cac dia chi sau:"
                foreach ($url in $state.lan_urls) { Write-Output "  $url" }
                Write-Output "Neu Windows hoi tuong lua, chon cho phep mang Private (Rieng tu)."
            }
            if (-not $NoBrowser) { Start-Process "$address/ui/" }
            exit 0
        }
    } catch {
        if ($launchPid -and -not (Get-Process -Id $launchPid -ErrorAction SilentlyContinue)) {
            throw "Backend exited. See logs in $root"
        }
    }
    Start-Sleep -Milliseconds 300
} while ([DateTime]::UtcNow -lt $deadline)
throw "Backend did not become ready. See logs in $root"
