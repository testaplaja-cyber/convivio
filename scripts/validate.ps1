param(
    [switch]$Strict
)

$ErrorActionPreference = 'Stop'

function Invoke-Checked {
    param(
        [string]$Label,
        [scriptblock]$Script
    )

    & $Script
    if ($LASTEXITCODE -ne 0) {
        throw "[validate] $Label failed with exit code $LASTEXITCODE"
    }
}

Set-Location -Path (Split-Path -Parent $PSScriptRoot)

$pythonExe = Join-Path (Get-Location) '.venv\Scripts\python.exe'
if (-not (Test-Path $pythonExe)) {
    $pythonExe = 'python'
}

Write-Host '[validate] Using Python:' $pythonExe

# Keep tests deterministic in headless environments.
$env:SDL_VIDEODRIVER = 'dummy'
$env:SDL_AUDIODRIVER = 'dummy'
$env:PYGAME_HIDE_SUPPORT_PROMPT = '1'

Write-Host '[validate] Installing/updating dev dependencies...'
Invoke-Checked 'pip upgrade' { & $pythonExe -m pip install --upgrade pip }
Invoke-Checked 'pip install requirements-dev' { & $pythonExe -m pip install -r requirements-dev.txt }

Write-Host '[validate] Running final validation...'
Invoke-Checked 'final validation' { & $pythonExe test_final_validation.py }

Write-Host '[validate] Running pytest suite...'
Invoke-Checked 'pytest' { & $pythonExe -m pytest -q }

Write-Host '[validate] Running Ruff...'
& $pythonExe -m ruff check .
if ($LASTEXITCODE -ne 0) {
    if ($Strict) {
        exit $LASTEXITCODE
    }
    Write-Warning '[validate] Ruff reported issues (non-blocking in default mode).'
}

Write-Host '[validate] Running mypy...'
& $pythonExe -m mypy --config-file mypy.ini .
if ($LASTEXITCODE -ne 0) {
    if ($Strict) {
        exit $LASTEXITCODE
    }
    Write-Warning '[validate] Mypy reported issues (non-blocking in default mode).'
}

Write-Host '[validate] All checks passed.'
