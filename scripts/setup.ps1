$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $projectRoot
try {
    $previousCache = $env:UV_CACHE_DIR
    $previousPythonInstall = $env:UV_PYTHON_INSTALL_DIR
    $env:UV_CACHE_DIR = Join-Path $projectRoot '.uv-cache'
    $env:UV_PYTHON_INSTALL_DIR = Join-Path $projectRoot '.runtime/python'
    $version = (Get-Content -LiteralPath '.python-version' -Raw).Trim()
    uv --no-config python install $version --no-bin --no-registry
    if ($LASTEXITCODE -ne 0) { throw 'uv could not install the project Python runtime.' }
    uv --no-config sync --locked --group simulation --managed-python --no-python-downloads
    if ($LASTEXITCODE -ne 0) { throw 'uv could not sync the project lockfile.' }
} finally {
    $env:UV_CACHE_DIR = $previousCache
    $env:UV_PYTHON_INSTALL_DIR = $previousPythonInstall
    Pop-Location
}
