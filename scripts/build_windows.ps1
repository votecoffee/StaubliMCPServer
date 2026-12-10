param(
    [Parameter(Mandatory)][string]$Python,
    [Parameter(Mandatory)][string]$BuildDirectory,
    [switch]$PackageExisting
)
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Python = (Resolve-Path -LiteralPath $Python).Path
if ((& $Python -c 'import platform,sys; print(platform.machine() if sys.platform=="win32" else "")') -ne 'AMD64') {
    throw 'Use an x64 Windows Python environment.'
}
if ($PackageExisting) {
    $build = (Resolve-Path -LiteralPath $BuildDirectory).Path
} else {
    if (Test-Path -LiteralPath $BuildDirectory) { throw 'Choose a new, empty build path.' }
    $build = (New-Item -ItemType Directory -Path $BuildDirectory).FullName
}
$dist = Join-Path $build 'dist'
$version = & $Python -c "import sys; sys.path.insert(0, sys.argv[1]); from staubli_workbench import __version__; print(__version__)" $repo
function Freeze-App([string]$Name, [string]$Entry, [string]$ConsoleMode) {
    & $Python -m PyInstaller --noconfirm --noupx $ConsoleMode --name $Name `
        --paths $repo --distpath $dist --workpath (Join-Path $build 'work') `
        --specpath $build --icon (Join-Path $repo 'docs/media/logo.ico') (Join-Path $repo $Entry)
    if ($LASTEXITCODE -ne 0) { throw "Packaging failed for $Name." }
}
if (-not $PackageExisting) {
    Freeze-App 'StaubliWorkbench' 'scripts/windows_gui.py' '--windowed'
    Freeze-App 'staubli' 'scripts/windows_cli.py' '--console'
}
$frozenGui = Join-Path $dist 'StaubliWorkbench'
$cli = Join-Path $dist 'staubli'
foreach ($exe in (Join-Path $frozenGui 'StaubliWorkbench.exe'), (Join-Path $cli 'staubli.exe')) {
    if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) {
        throw "Missing frozen executable at $exe"
    }
}
$stage = Join-Path $build 'package-stage'
if (Test-Path -LiteralPath $stage) { throw 'Package staging directory already exists.' }
New-Item -ItemType Directory -Path $stage | Out-Null
$desktop = Join-Path $stage 'StaubliWorkbench'
Copy-Item -LiteralPath $frozenGui -Destination $desktop -Recurse
# PyInstaller can produce different standard-library archives for each entry point.
Copy-Item -LiteralPath $cli -Destination (Join-Path $desktop 'cli') -Recurse
Copy-Item -LiteralPath (Join-Path $repo 'examples/demo-cell') -Destination (Join-Path $desktop 'demo-cell') -Recurse
Copy-Item -LiteralPath (Join-Path $repo 'LICENSE') -Destination $desktop
Copy-Item -LiteralPath (Join-Path $repo 'scripts/WINDOWS-README.txt') -Destination (Join-Path $desktop 'README.txt')
$licenses = New-Item -ItemType Directory -Path (Join-Path $desktop 'third-party-licenses')
$pythonVersion = & $Python -c 'import platform; print(platform.python_version())'
$qtVersion = & $Python -c 'from PySide6.QtCore import qVersion; print(qVersion())'
Invoke-WebRequest -Uri "https://raw.githubusercontent.com/python/cpython/v$pythonVersion/LICENSE" `
    -OutFile (Join-Path $licenses.FullName 'CPython.txt') -TimeoutSec 30
foreach ($licenseName in 'LGPL-3.0-only.txt','GPL-3.0-only.txt') {
    Invoke-WebRequest -Uri "https://raw.githubusercontent.com/qt/qtbase/v$qtVersion/LICENSES/$licenseName" `
        -OutFile (Join-Path $licenses.FullName $licenseName) -TimeoutSec 30
}
$site = & $Python -c 'import sysconfig; print(sysconfig.get_path("purelib"))'
foreach ($package in 'pyside6_essentials','shiboken6','defusedxml','pyinstaller') {
    $metadata = @(Get-ChildItem -LiteralPath $site -Directory -Filter "$package-*.dist-info")
    if ($metadata.Count -ne 1) { throw "Missing or ambiguous metadata for $package" }
    $notice = New-Item -ItemType Directory -Path (Join-Path $licenses.FullName $package)
    $files = @(Get-ChildItem -LiteralPath $metadata[0].FullName -File | Where-Object Name -Match 'LICENSE|COPYING|NOTICE')
    $nested = Join-Path $metadata[0].FullName 'licenses'
    if (Test-Path -LiteralPath $nested) { Copy-Item -LiteralPath $nested -Destination $notice.FullName -Recurse }
    foreach ($file in $files) { Copy-Item -LiteralPath $file.FullName -Destination $notice.FullName }
    if (-not $files.Count -and -not (Test-Path -LiteralPath $nested)) { throw "Missing license files for $package" }
}
& $Python -m pip freeze | Set-Content -Encoding utf8 (Join-Path $desktop 'build-versions.txt')
$archive = Join-Path $build "StaubliWorkbench-$version-windows-x64.zip"
Compress-Archive -LiteralPath $desktop -DestinationPath $archive -CompressionLevel Optimal
$hash = (Get-FileHash -LiteralPath $archive).Hash.ToLowerInvariant()
"$hash *$([IO.Path]::GetFileName($archive))" | Set-Content -Encoding ascii (Join-Path $build 'SHA256SUMS.txt')
Get-Item -LiteralPath $archive
