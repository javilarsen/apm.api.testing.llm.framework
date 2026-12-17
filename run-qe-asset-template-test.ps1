$ErrorActionPreference = "Stop"

$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$requirementsFile = Join-Path $PSScriptRoot "requirements.txt"

Write-Host "APM_TEST_AVA_ASSET_TEMPLATE"
Write-Host "Searching for project..."
Set-Location -Path $PSScriptRoot
Write-Host "Project initialized at: $PSScriptRoot"

Write-Host "Checking if virtual environment exists..."
[bool]$envExist = Test-Path $venvPython
if ($envExist) {
    Write-Host ".venv exists"
}
else {
    Write-Host "Creating .venv..."
    python -m venv .venv
}

if (-not (Test-Path $requirementsFile)) {
    throw "requirements.txt not found at: $requirementsFile"
}

Write-Host "Installing requirements.txt..."
& $venvPython -m pip install --disable-pip-version-check -r $requirementsFile
if ($LASTEXITCODE -ne 0) {
    throw "pip install failed with exit code $LASTEXITCODE"
}

Write-Host "Running tests..."
& $venvPython -m pytest tests/test_deterministic.py -v
$exitCode = $LASTEXITCODE

$resultsPath = Join-Path $PSScriptRoot "test_document.json"
Write-Host "Results location: $resultsPath"

exit $exitCode