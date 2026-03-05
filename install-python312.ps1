param(
    [switch]$SkipBootstrap,
    [switch]$RecreateVenv,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"

function Write-Step {
    param([string]$Message)
    Write-Host "`n==> $Message" -ForegroundColor Cyan
}

function Test-Python312Installed {
    try {
        $null = & py -3.12 -c "import sys" 2>$null
        return $LASTEXITCODE -eq 0
    } catch {
        return $false
    }
}

Write-Step "Checking Python 3.12 availability"
$has312 = Test-Python312Installed

if (-not $has312) {
    Write-Step "Python 3.12 not found"
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        throw "winget is not available. Install Python 3.12 manually from python.org, then run .\\bootstrap.ps1 -Recreate"
    }

    $installCmd = "winget install -e --id Python.Python.3.12"
    if ($DryRun) {
        Write-Host "[DRY RUN] Would execute: $installCmd" -ForegroundColor Yellow
    } else {
        Write-Step "Installing Python 3.12 via winget"
        & winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
    }
}

Write-Step "Verifying Python 3.12"
if ($DryRun) {
    Write-Host '[DRY RUN] Would verify with: py -3.12 -c "import sys; print(sys.version)"' -ForegroundColor Yellow
} else {
    $versionOutput = & py -3.12 -c "import sys; print(sys.version)"
    if ($LASTEXITCODE -ne 0) {
        throw "Python 3.12 is still not available. Restart terminal and rerun this script."
    }
    Write-Host "Detected Python: $versionOutput" -ForegroundColor Green
}

if (-not $SkipBootstrap) {
    $bootstrapPath = Join-Path $PSScriptRoot "bootstrap.ps1"
    if (-not (Test-Path $bootstrapPath)) {
        throw "bootstrap.ps1 not found at project root."
    }

    $bootstrapCmd = if ($RecreateVenv) { ".\\bootstrap.ps1 -Recreate" } else { ".\\bootstrap.ps1" }

    if ($DryRun) {
        Write-Host "[DRY RUN] Would execute: $bootstrapCmd" -ForegroundColor Yellow
    } else {
        Write-Step "Running project bootstrap"
        Push-Location $PSScriptRoot
        try {
            if ($RecreateVenv) {
                & $bootstrapPath -Recreate
            } else {
                & $bootstrapPath
            }
        } finally {
            Pop-Location
        }
    }
}

Write-Step "Done"
if ($SkipBootstrap) {
    Write-Host "Next step: run .\\bootstrap.ps1 -Recreate" -ForegroundColor Yellow
} else {
    Write-Host "Environment setup attempted. If needed, activate with .\\venv\\Scripts\\Activate.ps1" -ForegroundColor Yellow
}
