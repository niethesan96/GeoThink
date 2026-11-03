param([switch]$Api)
$ErrorActionPreference = 'Stop'
$projectPython = Join-Path $PSScriptRoot 'venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $projectPython)) {
    throw 'Create the environment first: python -m venv venv; then install requirements.txt'
}
$env:PYTHONIOENCODING = 'utf-8'
if ($Api) {
    & $projectPython -m uvicorn main:app --app-dir $PSScriptRoot --host 127.0.0.1 --port 8000
} else {
    & $projectPython (Join-Path $PSScriptRoot 'app.py')
}
