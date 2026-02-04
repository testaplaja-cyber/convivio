<#
APPLY_AND_PUSH.ps1
Helper to apply changes.patch, create branch, commit, push and open PR.
Run from repository root in PowerShell. If git is not installed the script
will offer instructions to download Git for Windows.
Usage:
  .\APPLY_AND_PUSH.ps1 [-Branch refactor/logging-resource-manager]
#>
param(
    [string]$Branch = 'refactor/logging-resource-manager'
)

$ErrorActionPreference = 'Stop'

function Write-Note($s){ Write-Host "[INFO] $s" }

# Ensure running from script directory (repo root)
$scriptPath = $MyInvocation.MyCommand.Definition
$repoRoot = Split-Path -Parent $scriptPath
Set-Location $repoRoot

Write-Note "Working directory: $repoRoot"

# Check git
$gitAvailable = $false
try {
    & git --version > $null 2>&1
    $gitAvailable = $true
} catch {
    $gitAvailable = $false
}

if (-not $gitAvailable) {
    Write-Host "\nGit non trovato sul sistema. Per completare il push/PR è necessario Git."
    Write-Host "Scarica e installa Git for Windows: https://git-scm.com/download/win"
    Write-Host "Vuoi che lo scarichi per te in una cartella temporanea? (y/N)"
    $resp = Read-Host
    if ($resp -match '^[Yy]') {
        $tmp = [IO.Path]::GetTempPath()
        $dest = Join-Path $tmp "Git-Installer.exe"
        Write-Note "Scarico installer in $dest"
        try {
            Invoke-WebRequest -Uri 'https://github.com/git-for-windows/git/releases/latest/download/Git-2.41.0-64-bit.exe' -OutFile $dest -UseBasicParsing
            Write-Host "Installer scaricato in: $dest"
            Write-Host "Avvia il file scaricato manualmente per installare Git, poi riesegui questo script." 
        } catch {
            Write-Host "Download fallito. Apri https://git-scm.com/download/win e scarica/installalo manualmente."
        }
    }
    exit 1
}

# Ensure we have a working tree
Write-Note "Git trovato. Preparazione branch: $Branch"

try {
    # Create branch
    & git checkout -b $Branch
} catch {
    Write-Note "Branch potrebbe già esistere. Provo a switchare..."
    & git checkout $Branch
}

# Apply patch if exists
if (Test-Path .\changes.patch) {
    Write-Note "Trovata changes.patch — provo ad applicarla"
    try {
        # apply to index so changes are staged
        git apply --index .\changes.patch
        Write-Note "Patch applicata con successo."
    } catch {
        Write-Host "Applicazione patch fallita: $_"
        Write-Host "Puoi esaminare changes.patch e applicarla manualmente."
    }
} else {
    Write-Note "Nessuna changes.patch trovata. Commiterò le modifiche correnti nel working tree."
}

# Stage all changes
& git add -A

# Commit
if (Test-Path .\COMMIT_MESSAGE.txt) {
    & git commit -F COMMIT_MESSAGE.txt
} else {
    & git commit -m "Refactor: standardize logging and ResourceManager adoption"
}

# Push
& git push -u origin $Branch

# Try to open PR page
$origin = (& git remote get-url origin) -ne $null ? (& git remote get-url origin) : $null
if ($origin) {
    $prUrl = $null
    if ($origin -match '^git@github\.com:(.+?)/(.+?)(?:\.git)?$') {
        $user = $matches[1]; $repo = $matches[2]
        $prUrl = "https://github.com/$user/$repo/compare/main...$Branch?expand=1"
    } elseif ($origin -match '^https?://github\.com/(.+?)/(.+?)(?:\.git)?') {
        $user = $matches[1]; $repo = $matches[2]
        $prUrl = "https://github.com/$user/$repo/compare/main...$Branch?expand=1"
    }
    if ($prUrl) {
        Write-Note "Apro la pagina PR nel browser: $prUrl"
        Start-Process $prUrl
    } else {
        Write-Host "Impossibile interpretare l'URL di origin. Apri GitHub e crea la PR per il branch $Branch manualmente."
    }
} else {
    Write-Host "Remote origin non trovato. Imposta origin e crea la PR manualmente."
}

Write-Note "Operazione completata. Se qualcosa è fallito, esegui il comando manualmente come indicato in PUSH_AND_PR.md"
