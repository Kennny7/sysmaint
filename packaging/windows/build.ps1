<#
.SYNOPSIS
    Build and locally verify the standalone Windows release artifacts for SysMaint.
#>
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"

$RepoRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")
Set-Location $RepoRoot

$InitFile = Join-Path $RepoRoot "src\sysmaint\__init__.py"
$VersionMatch = Select-String -Path $InitFile -Pattern '__version__\s*=\s*"([^"]+)"'
if (-not $VersionMatch) {
    throw "Could not determine __version__ from $InitFile"
}
$Version = $VersionMatch.Matches[0].Groups[1].Value
Write-Host "Building SysMaint v$Version Windows artifacts..." -ForegroundColor Cyan

# 1. Build standalone executable with explicit --paths src so sysmaint namespace is bundled
$VenvPyInstaller = Join-Path $RepoRoot ".venv\Scripts\pyinstaller.exe"
if (Test-Path $VenvPyInstaller) {
    & $VenvPyInstaller --noconfirm --clean --onefile --paths src --name sysmaint --icon assets/sysmaint-icon.ico src/sysmaint/__main__.py
}
else {
    uv run --no-sync pyinstaller --noconfirm --clean --onefile --paths src --name sysmaint --icon assets/sysmaint-icon.ico src/sysmaint/__main__.py
}
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller build failed with exit code $LASTEXITCODE"
}

$ExePath = Join-Path $RepoRoot "dist\sysmaint.exe"
if (-not (Test-Path $ExePath)) {
    throw "Expected binary not found at $ExePath"
}

# 2. Smoke-test compiled binary before packaging
Write-Host "Verifying compiled sysmaint.exe..." -ForegroundColor Cyan
& $ExePath --version
if ($LASTEXITCODE -ne 0) {
    throw "sysmaint.exe --version failed with exit code $LASTEXITCODE"
}
& $ExePath --help | Out-Null
if ($LASTEXITCODE -ne 0) {
    throw "sysmaint.exe --help failed with exit code $LASTEXITCODE"
}

# 3. Create portable zip archive (for Scoop and Chocolatey)
$ZipPath = Join-Path $RepoRoot "dist\sysmaint-v$Version-windows-x64.zip"
if (Test-Path $ZipPath) {
    Remove-Item $ZipPath -Force
}
Compress-Archive -Path $ExePath -DestinationPath $ZipPath

# 4. Build Inno Setup installer (for direct download and Winget)
$Iscc = Get-Command iscc -ErrorAction SilentlyContinue
if (-not $Iscc) {
    $DefaultIscc = Join-Path $env:LOCALAPPDATA "Programs\Inno Setup 6\ISCC.exe"
    if (Test-Path $DefaultIscc) {
        $Iscc = $DefaultIscc
    }
    elseif (Test-Path "C:\Program Files (x86)\Inno Setup 6\ISCC.exe") {
        $Iscc = "C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
    }
}
else {
    $Iscc = $Iscc.Source
}

if (-not $Iscc) {
    throw "Inno Setup compiler (ISCC.exe) not found."
}

$IssPath = Join-Path $RepoRoot "packaging\windows\sysmaint.iss"
& $Iscc $IssPath
if ($LASTEXITCODE -ne 0) {
    throw "Inno Setup build failed with exit code $LASTEXITCODE"
}

$SetupPath = Join-Path $RepoRoot "dist\SysMaint-Setup-v$Version.exe"

Write-Host "`nBuild & verification complete!" -ForegroundColor Green
Get-FileHash $ExePath, $ZipPath, $SetupPath -Algorithm SHA256 | Format-Table -AutoSize
