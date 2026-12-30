# Windows PowerShell 5.1. Bootstrap only the tools needed to launch the Python installer.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$runDir = Join-Path $root 'runs'
$tools = Join-Path $runDir 'bootstrap'
$uv = Join-Path $tools 'uv.exe'
$python = Join-Path $root '.venv\Scripts\python.exe'
$env:UV_PYTHON_INSTALL_DIR = Join-Path $runDir 'py'
$env:UV_PYTHON_BIN_DIR = Join-Path $runDir 'bin'
$env:UV_CACHE_DIR = Join-Path $runDir 'cache'
$env:UV_PROJECT_ENVIRONMENT = Join-Path $root '.venv'
$env:UV_SYSTEM_CERTS = 'true'
$env:UV_LINK_MODE = 'copy'
$env:PYTHONUTF8 = '1'
$env:PYTHONHOME = $null
$env:PYTHONPATH = $null
$env:VIRTUAL_ENV = $null
$env:PYTHONNOUSERSITE = '1'

function Receive-StudioFile([string]$uri, [string]$dest) {
    & "$env:SystemRoot\System32\curl.exe" --fail --location --silent --show-error --retry 3 --connect-timeout 30 --proto '=https' --proto-redir '=https' --output $dest $uri
    if ($LASTEXITCODE -ne 0) { throw "Download failed: $uri" }
}

function Test-StudioHash([string]$file, [string]$expected) {
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $expected) {
        throw "SHA-256 mismatch: $file"
    }
}

function Install-StudioUv {
    $hash = 'c5a583d5f1f6d055fc1c32c87d8eceee90edc69a5b9af5da70811befdfc04880'
    if (-not (Test-Path -LiteralPath $uv)) {
        $wheel = Join-Path $tools 'uv-0.11.16.zip'
        Receive-StudioFile 'https://files.pythonhosted.org/packages/8f/38/99627cb995a03389b227ce4b12b08e770565d0aa7850cd0420973194a638/uv-0.11.16-py3-none-win_amd64.whl' $wheel
        Test-StudioHash $wheel 'e901aafa5007beffafe57bfa44e5e248d99fb5d97036a3718fd65cf9723c5cd3'
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $zip = [IO.Compression.ZipFile]::OpenRead($wheel)
        $temp = Join-Path $tools ([guid]::NewGuid().ToString() + '.tmp')
        try {
            $entry = $zip.GetEntry('uv-0.11.16.data/scripts/uv.exe')
            [IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $temp)
            Test-StudioHash $temp $hash
            [IO.File]::Move($temp, $uv)
        } finally { $zip.Dispose() }
    }
    Test-StudioHash $uv $hash
}

function Install-StudioRuntime {
    foreach ($dll in @('msvcp140.dll','vcruntime140.dll','vcruntime140_1.dll')) {
        if (Test-Path -LiteralPath "$env:SystemRoot\System32\$dll") { continue }
        Write-Host 'Microsoft Visual C++ x64 is required by MySQL. Confirm the Microsoft installer if prompted.'
        $vc = Join-Path $tools 'vc_redist.x64.exe'
        Receive-StudioFile 'https://aka.ms/vc14/vc_redist.x64.exe' $vc
        $sig = Get-AuthenticodeSignature -LiteralPath $vc
        if ($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'O=Microsoft Corporation,') {
            throw 'Invalid Microsoft signature on the runtime installer.'
        }
        $install = Start-Process -FilePath $vc -ArgumentList '/install','/norestart' -PassThru -Wait -WindowStyle Normal
        if ($install.ExitCode -eq 3010) { throw 'Restart Windows and run setup.bat again.' }
        if ($install.ExitCode -ne 0) { throw 'Microsoft Visual C++ runtime setup failed.' }
        break
    }
}

try {
    if (-not [Environment]::Is64BitProcess -or $env:PROCESSOR_ARCHITECTURE -ne 'AMD64') {
        throw 'Use Windows x64 and a 64-bit console.'
    }
    [IO.Directory]::CreateDirectory($tools) | Out-Null
    $lock = [IO.File]::Open((Join-Path $tools 'setup.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
    if ((Test-Path -LiteralPath 'runs\mysqldata\mysql.ibd') -and -not (Test-Path -LiteralPath '.env')) {
        throw 'Existing database detected. Restore the original .env before setup.'
    }
    if (Test-Path -LiteralPath 'apps\web\.next\standalone\server.js') {
        $client = New-Object System.Net.Sockets.TcpClient
        try {
            $task = $client.ConnectAsync('127.0.0.1',8104)
            try { $null = $task.Wait(1500) } catch {}
            if ($client.Connected) { throw 'Stop Studio before updating. For diagnostics use setup.bat --check.' }
        } finally { $client.Dispose() }
    }
    Write-Host '[1/6] Visual C++ runtime, uv, Python 3.12 and Python libraries'
    Install-StudioRuntime
    Install-StudioUv
    if (Test-Path -LiteralPath $python) {
        & $python -c 'import sys; sys.exit(sys.version_info[:2] != (3, 12))'
        if ($LASTEXITCODE -ne 0) { throw 'Existing .venv is not usable with Python 3.12. Preserve it and choose a clean clone.' }
        & $uv sync --frozen --inexact --no-install-project
    } else {
        & $uv sync --frozen --inexact --no-install-project --managed-python --python 3.12.13
    }
    if ($LASTEXITCODE -ne 0) { throw 'uv sync failed. Check network access to GitHub and PyPI.' }
    & $python -u ops\windows_setup.py
    exit $LASTEXITCODE
} catch {
    Write-Host ("Setup failed: " + $_.Exception.Message) -ForegroundColor Red
    exit 1
} finally {
    if ($lock) { $lock.Dispose() }
}
