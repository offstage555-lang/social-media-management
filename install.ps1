# Thin wrapper for Windows (PowerShell): find (or install with winget) Python 3.10+, then run the real installer, install.py.
#   .\install.ps1 <account> [--yes]
# If scripts are blocked: powershell -ExecutionPolicy Bypass -File .\install.ps1 <account>
param([Parameter(Mandatory = $true, Position = 0)][string]$Account, [Parameter(ValueFromRemainingArguments = $true)][string[]]$Rest)
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot
if ($Account -notmatch '^[A-Za-z0-9_-]{1,40}$') { Write-Host "Account name: letters, digits, _ and - only (1-40)"; exit 2 }

function Test-Py([string]$exe, [string[]]$pre) {
  try { & $exe @pre -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" 2>$null; return ($LASTEXITCODE -eq 0) } catch { return $false }
}

$py = $null; $pre = @()
if ($env:SMM_PYTHON) { $py = $env:SMM_PYTHON }
elseif ((Get-Command py -ErrorAction SilentlyContinue) -and (Test-Py "py" @("-3"))) { $py = "py"; $pre = @("-3") }
elseif ((Get-Command python -ErrorAction SilentlyContinue) -and (Test-Py "python" @())) { $py = "python" }

if (-not $py) {
  if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    Write-Host "NEED PYTHON: install Python 3.12 from https://www.python.org/downloads/windows/ (tick 'Add to PATH'), or the App Installer (winget) from the Microsoft Store, then run again."
    exit 1
  }
  $ans = if ($Rest -contains "--yes") { "n" } else { Read-Host "Python 3.10+ is missing. Install Python 3.12 with winget? (y/N)" }
  if ($ans -notmatch '^[yY]') { Write-Host "NEED PYTHON: winget install -e --id Python.Python.3.12"; exit 1 }
  winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
  $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path", "User")
  if (Test-Py "py" @("-3")) { $py = "py"; $pre = @("-3") } elseif (Test-Py "python" @()) { $py = "python" }
  else { Write-Host "Python installed; open a new PowerShell window and run .\install.ps1 $Account again"; exit 1 }
}
& $py @pre install.py $Account @Rest
exit $LASTEXITCODE
