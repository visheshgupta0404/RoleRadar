param([switch]$Demo, [int]$Port = 8765)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $projectRoot
try {
    $python = Join-Path $projectRoot '.venv\Scripts\python.exe'
    if ($Demo) { & $python -m jsi.web --demo --production --port $Port }
    else { & $python -m jsi.web --database data/roleradar-india.sqlite --production --annotations data/annotations/india-development-pilot.json --port $Port }
} finally { Pop-Location }
