$ErrorActionPreference = "Stop"

$InstallDir = "C:\ITAssetManager"
$ZipPath = Join-Path $env:TEMP "ITAssetManager.zip"
$ExtractPath = Join-Path $env:TEMP "ITAssetManagerExtract"

# TODO: Replace this with your real GitHub ZIP URL after pushing the repository.
# Example:
# $ZipUrl = "https://github.com/YOUR_USER/ITAssetManager/archive/refs/heads/main.zip"
$ZipUrl = "REPLACE_WITH_YOUR_GITHUB_ZIP_URL"

if ($ZipUrl -eq "REPLACE_WITH_YOUR_GITHUB_ZIP_URL") {
  Write-Host "Installer is not configured yet."
  Write-Host "Edit public\install_agent.ps1 and set `$ZipUrl to your GitHub repository ZIP URL."
  exit 1
}

Write-Host "Downloading ITAssetManager..."
Invoke-WebRequest -Uri $ZipUrl -OutFile $ZipPath

if (Test-Path $ExtractPath) {
  Remove-Item -Recurse -Force $ExtractPath
}
New-Item -ItemType Directory -Force $ExtractPath | Out-Null
Expand-Archive -LiteralPath $ZipPath -DestinationPath $ExtractPath -Force

$SourceDir = Get-ChildItem -Path $ExtractPath -Directory | Select-Object -First 1
if (-not $SourceDir) {
  throw "Could not find extracted source directory."
}

if (-not (Test-Path $InstallDir)) {
  New-Item -ItemType Directory -Force $InstallDir | Out-Null
}

Write-Host "Copying files to $InstallDir..."
Copy-Item -Path (Join-Path $SourceDir.FullName "*") -Destination $InstallDir -Recurse -Force

Set-Location $InstallDir

$PythonCommand = $null
if (Get-Command py -ErrorAction SilentlyContinue) {
  $PythonCommand = "py"
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
  $PythonCommand = "python"
} elseif (Test-Path "C:\Python314\python.exe") {
  $PythonCommand = "C:\Python314\python.exe"
}

if (-not $PythonCommand) {
  throw "Python was not found. Install Python 3 first, then rerun this installer."
}

Write-Host "Creating virtual environment..."
& $PythonCommand -m venv .venv

Write-Host "Installing requirements..."
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

Write-Host "Running local scan..."
.\.venv\Scripts\python.exe main.py

Write-Host "Syncing to Google Sheet..."
.\.venv\Scripts\python.exe sync_to_sheets.py

Write-Host "Complete. Installed at $InstallDir"
