<#
AUTO_INSTALL_AND_PUSH.ps1
Attempts to install Git for Windows (downloads installer) and then runs APPLY_AND_PUSH.ps1
This script does not run the installer silently without user consent; it downloads and launches the installer,
then waits for it to finish and proceeds to run APPLY_AND_PUSH.ps1 if Git is found.

Run from repository root with PowerShell elevated if you want installer to succeed without UAC issues.
Usage:
  .\AUTO_INSTALL_AND_PUSH.ps1
#>

$ErrorActionPreference = 'Stop'

function Note($s){ Write-Host "[INFO] $s" }

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $repoRoot
Note "Working dir: $repoRoot"

# Check for git
$gitOk = $false
try { & git --version > $null 2>&1; $gitOk = $true } catch { $gitOk = $false }

if ($gitOk) {
    Note "Git already installed. Executing APPLY_AND_PUSH.ps1"
    & powershell -ExecutionPolicy Bypass -File .\APPLY_AND_PUSH.ps1
    exit 0
}

# Download installer to temp
$tmp = [IO.Path]::GetTempPath()
$installer = Join-Path $tmp "Git-Installer.exe"
$downloadUrl = 'https://github.com/git-for-windows/git/releases/latest/download/Git-64-bit.exe'

Note "Git non trovato. Scarico installer in $installer"
try {
    Invoke-WebRequest -Uri $downloadUrl -OutFile $installer -UseBasicParsing -TimeoutSec 300
    Note "Download completato. Lancio l'installer (richiederà conferma UAC)."
    Start-Process -FilePath $installer -Wait
} catch {
    Write-Host "Download o lancio installer fallito: $_"
    Write-Host "Apri https://git-scm.com/download/win per scaricare Git manualmente."
    exit 1
}

# Re-check git
try { & git --version > $null 2>&1; $gitOk = $true } catch { $gitOk = $false }
if (-not $gitOk) {
    Write-Host "Dopo installazione Git non è risultato disponibile nel PATH. Riavvia la shell e riprova manualmente."
    exit 1
}

Note "Git rilevato. Eseguo APPLY_AND_PUSH.ps1"
& powershell -ExecutionPolicy Bypass -File .\APPLY_AND_PUSH.ps1
