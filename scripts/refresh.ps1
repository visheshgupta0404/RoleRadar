param(
    [string]$Database = 'data/roleradar-india.sqlite',
    [ValidateRange(1, 5)]
    [int]$Pages = 2
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $projectRoot
try {
    $python = Join-Path $projectRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $python)) { throw 'Create .venv and install the project first.' }
    $hadFailure = $false
    foreach ($source in @('himalayas')) {
        & $python -m jsi.cli --database $Database collect --source $source --pages $Pages
        if ($LASTEXITCODE -ne 0) { $hadFailure = $true }
    }
    & $python -m jsi.cli --database $Database health
    if ($hadFailure -or $LASTEXITCODE -ne 0) { exit 1 }
} finally { Pop-Location }
