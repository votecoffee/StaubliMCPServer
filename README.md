# <img src="docs/media/logo.png" width="42" alt=""> StaubliMCPServer

Standalone Windows workbench for Stäubli Robotics Suite (SRS): a desktop GUI,
headless JSON CLI and reusable chat skill. The repository name reserves a future
integration; this version contains no MCP server or background listener.

[**Download Stäubli Workbench for Windows x64**](https://github.com/votecoffee/StaubliMCPServer/releases/latest)

![Stäubli Workbench desktop app showing the programs and call candidates found in a synthetic VAL3 source file](docs/media/workbench.png)

## Contents

- [Install](#install)
- [Usage](#usage)
- [Architecture](#architecture)
- [Maintainers](#maintainers)
- [Contributing](#contributing)
- [License](#license)

## Install

Download the Windows x64 ZIP from [Releases](https://github.com/votecoffee/StaubliMCPServer/releases/latest).
Extract the whole archive and open `StaubliWorkbench.exe`. From the extracted
`StaubliWorkbench` directory, run `.\cli\staubli.exe catalog` for the bundled CLI.
The portable download includes its Python and Qt runtime. Keep the folder layout intact.

For a source checkout, use Python 3.11 or later. SRS and its license are separate.
Offline inspection works without SRS.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[gui,dev]"
```

Omit `gui` for a headless installation. No vendor binaries are distributed.

## Usage

The 22-second demo inspects a saved project, checks XML references, analyzes a VAL3
program and opens the JSON receipt. The portable download includes the synthetic
`demo-cell` shown here.

![Offline pipeline: select a saved project, inspect its references, run VAL3 analysis, and review the JSON receipt](docs/media/offline-pipeline.gif)

From a source checkout:

```powershell
.venv\Scripts\staubli catalog
.venv\Scripts\staubli run srs.discover
.venv\Scripts\staubli-gui
```

The CLI returns one JSON envelope per invocation. See [the command guide](docs/CLI.md)
for saved-project inspection, VAL3 analysis, comparison and simulator reads.
Use [the skill](skills/staubli-workbench/SKILL.md) for chat workflows.

## Architecture

Python services and an operation registry are shared by a one-shot CLI and optional
PySide6 GUI, following the service/desktop separation used by
[FanucMCPServer](https://github.com/votecoffee/FanucMCPServer).
Core calls do not import Qt or initialize SRS. See [capabilities and planned adapters](docs/ARCHITECTURE.md).
The [roadmap](docs/ROADMAP.md) covers version-matched agent guidance, CS8/CS9 SOAP
reads and kinematics, bounded diagnostics, and deferred controller-change workflows.

This phase does not deploy programs, move robots or write controller settings.
File analysis establishes saved-source evidence, not SRS compilation or runtime acceptance.

## Maintainers

[@votecoffee](https://github.com/votecoffee)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Run tests locally; use synthetic projects
and keep private robot data out of commits.

## License

[MIT](LICENSE), copyright 2026 votecoffee. Stäubli and SRS are vendor trademarks;
this independent project is not affiliated with Stäubli.
