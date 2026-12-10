Stäubli Workbench for Windows x64

Extract the whole ZIP to a local folder. Open StaubliWorkbench.exe for the
desktop app or run .\cli\staubli.exe catalog from PowerShell in that folder.
Keep each _internal folder next to its executable. No Python installation is required.

Try the demo-cell folder with project.inspect, then select its start.pgx
file with val3.analyze. The example is synthetic and intended for offline
inspection. Use the repository command guide for additional workflows:
https://github.com/votecoffee/StaubliMCPServer/blob/main/docs/CLI.md

This independent workbench is distributed under the MIT license. It does not
include Stäubli Robotics Suite. The Windows executables are unsigned.

Third-party components and source

See third-party-licenses and build-versions.txt for license texts and build
versions. Qt and the Qt for Python bindings are distributed under LGPLv3.
Their DLLs and Python extensions are separate under _internal and may be
replaced with compatible modified versions. You may modify these components
and reverse engineer the application to debug those modifications.

Corresponding upstream source:
Qt Base 6.12.0: https://github.com/qt/qtbase/tree/v6.12.0
Qt SVG 6.12.0: https://github.com/qt/qtsvg/tree/v6.12.0
Qt for Python (PySide6 and Shiboken) 6.12.0:
https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.12.0-src/
CPython: https://www.python.org/downloads/source/
PyInstaller: https://github.com/pyinstaller/pyinstaller
defusedxml: https://github.com/tiran/defusedxml

Workbench source and packaging scripts:
https://github.com/votecoffee/StaubliMCPServer
