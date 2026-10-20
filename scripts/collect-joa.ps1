param(
    [string]$Database = 'data/roleradar-india.sqlite',
    [ValidateRange(1, 500)][int]$Records = 100,
    [switch]$Resume
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$previousKey = $env:JOA_API_KEY
Push-Location -LiteralPath $projectRoot
try {
    if (-not $env:JOA_API_KEY -and (Test-Path -LiteralPath '.env')) {
        foreach ($line in [System.IO.File]::ReadAllLines((Join-Path $projectRoot '.env'))) {
            if ($line -match '^\s*JOA_API_KEY\s*=\s*(.*?)\s*$') {
                $env:JOA_API_KEY = $Matches[1].Trim().Trim('"').Trim("'")
            }
        }
    }
    if (-not $env:JOA_API_KEY) { throw 'Add your free key to JOA_API_KEY in the local .env file. Do not send it in chat.' }
    $joaArguments = @('-m', 'jsi.cli', '--database', $Database, 'collect-joa', '--records', $Records)
    if ($Resume) { $joaArguments += '--resume' }
    & (Join-Path $projectRoot '.venv\Scripts\python.exe') @joaArguments
    if ($LASTEXITCODE -ne 0) { throw 'Collection failed. Check key/quota/network; existing postings are retained. See fetch-run error type.' }
} finally {
    $env:JOA_API_KEY = $previousKey
    Pop-Location
}
