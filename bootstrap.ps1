param(
    [string]$PythonVersion = "3.12",
    [string]$VenvName = "venv",
    [switch]$Recreate,
    [switch]$SkipPipeline
)

$ErrorActionPreference = "Stop"

function Write-Step {
    param([string]$Message)
    Write-Host "`n==> $Message" -ForegroundColor Cyan
}

function Assert-Command {
    param([string]$CommandName)
    if (-not (Get-Command $CommandName -ErrorAction SilentlyContinue)) {
        throw "Required command '$CommandName' was not found. Install it and try again."
    }
}

Write-Step "Checking prerequisites"
Assert-Command "py"

try {
    & py "-$PythonVersion" -c "import sys; print(sys.version)" | Out-Null
    if ($LASTEXITCODE -ne 0) {
        throw "Python launcher returned exit code $LASTEXITCODE"
    }
} catch {
    throw "Python $PythonVersion is not installed. Install Python $PythonVersion and rerun this script."
}

$projectRoot = $PSScriptRoot
$venvPath = Join-Path $projectRoot $VenvName
$pythonExe = Join-Path $venvPath "Scripts\python.exe"

if ($Recreate -and (Test-Path $venvPath)) {
    Write-Step "Removing existing virtual environment at $venvPath"
    Remove-Item -Recurse -Force $venvPath
}

if (Test-Path $pythonExe) {
    $currentVenvVersion = (& $pythonExe -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')").Trim()
    if ($currentVenvVersion -ne $PythonVersion) {
        if (-not $Recreate) {
            throw "Existing '$VenvName' uses Python $currentVenvVersion but Python $PythonVersion is required. Rerun with -Recreate after installing Python $PythonVersion."
        }
    }
}

if (-not (Test-Path $pythonExe)) {
    Write-Step "Creating virtual environment ($VenvName) with Python $PythonVersion"
    & py "-$PythonVersion" -m venv $venvPath
}

Write-Step "Upgrading pip"
& $pythonExe -m pip install --upgrade pip

Write-Step "Installing dependencies from requirements.txt"
& $pythonExe -m pip install -r (Join-Path $projectRoot "requirements.txt")

if (-not $SkipPipeline) {
    Write-Step "Running pipeline build"
    Push-Location $projectRoot
    try {
        & $pythonExe -m pipeline.build_pipeline
    } finally {
        Pop-Location
    }
}

Write-Step "Bootstrap complete"
Write-Host "Activate your environment with:" -ForegroundColor Green
Write-Host ".\$VenvName\Scripts\Activate.ps1" -ForegroundColor Yellow
