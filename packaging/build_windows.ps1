$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$CliPath = Join-Path $ProjectRoot "arduino-cli.exe"
$Version = $env:INTEGRATED_VERSION
if (-not $Version) {
    $Version = "0.1.0"
}
$InnoCandidates = @(
    (Join-Path ${env:ProgramFiles(x86)} "Inno Setup 6\ISCC.exe"),
    (Join-Path $env:ProgramFiles "Inno Setup 6\ISCC.exe")
)
$InnoCompiler = Get-Command "ISCC.exe" -ErrorAction SilentlyContinue
if (-not $InnoCompiler) {
    $InnoCompiler = $InnoCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1
} else {
    $InnoCompiler = $InnoCompiler.Source
}

if (-not (Test-Path $CliPath)) {
    throw "Falta arduino-cli.exe en la carpeta raíz del proyecto."
}
if (-not $InnoCompiler) {
    throw "Instala Inno Setup 6 o agrega ISCC.exe al PATH."
}

Push-Location $ProjectRoot
try {
    & python -m PyInstaller --noconfirm --clean --onedir --name Integrated `
        --icon "$ProjectRoot\assets\integrated_logo.ico" `
        --collect-all serial `
        --add-data "$ProjectRoot\assets\portada_integrated.png;assets" `
        --add-data "$ProjectRoot\assets\integrated_logo.png;assets" `
        --add-binary "$CliPath;." main.py
    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller terminó con código $LASTEXITCODE."
    }

    $OutputDir = Join-Path $PSScriptRoot "output"
    New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
    & $InnoCompiler "/DAppVersion=$Version" (Join-Path $PSScriptRoot "Integrated.iss")
    if ($LASTEXITCODE -ne 0) {
        throw "Inno Setup terminó con código $LASTEXITCODE."
    }
} finally {
    Pop-Location
}
