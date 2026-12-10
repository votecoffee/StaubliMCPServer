# Windows release build

Use PowerShell 7 and x64 Windows Python. Build in a separate virtual environment
under an owned temporary directory. The initial release used Python 3.14.3.

```powershell
python -m venv (Join-Path $buildRoot 'venv')
$python = Join-Path $buildRoot 'venv\Scripts\python.exe'
& $python -m pip install PyInstaller==6.22.3 PySide6-Essentials==6.12.0 defusedxml==0.7.1
.\scripts\build_windows.ps1 -Python $python -BuildDirectory (Join-Path $buildRoot 'package')
```

Set `$buildRoot` to an existing, owned temporary directory before running the
example. The script downloads the upstream Python and Qt license texts and creates
a portable ZIP and `SHA256SUMS.txt`. Qt and Python bindings remain as separate
libraries in the bundle. The ZIP includes the synthetic example, credits and
source links. The build does not sign the executables.

Extract the ZIP in a fresh folder. Launch the GUI and check `.\cli\staubli.exe catalog`,
`project.inspect` and `val3.analyze` against the bundled `demo-cell`. Validate the
archive checksum before publishing it with the corresponding Git tag.

To regenerate the artwork and captures, install Pillow 13.0.0 alongside the build
dependencies and run `scripts/capture_media.py --scratch <owned-directory>` with
the same Python. The script exercises the workbench's Qt controls using the
synthetic project. The GitHub social image in `docs/media/social-preview.png` is
1280 × 640. GitHub configures the preview separately from the tracked image.
