# Changelog

All notable changes to **SysMaint** by **Kennny7 Microservices** are documented in this file.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [0.1.2] - Sentinel Microservice (2026-12-18)

### Fixed
- **CustomTkinter Desktop GUI (`sysmaint gui` / `sysmaint-gui`)**: Fixed broken 3-level relative imports (`from ...theme` → `from ..theme`) across all 10 view modules in `src/sysmaint/gui/views/` that caused `ModuleNotFoundError: No module named 'sysmaint.theme'` on launch.
- **GUI Shutdown & Optional Dependency Handling**: Guarded background `after()` callbacks in `SysMaintApp.log()` and `DashboardView.refresh_specs()` against `RuntimeError` during rapid window close, and added a clear error message in `cmd_gui()` when optional `sysmaint[gui]` dependencies are not installed.

### Added
- Automated GUI submodule import and optional-dependency tests in `tests/test_gui.py`.

## [0.1.1] - Sentinel Microservice (2026-12-07)

### Fixed
- **Standalone Windows Binary Entry Point (`sysmaint.exe`)**: Switched `src/sysmaint/__main__.py` from a relative import (`from .cli import main`) to an absolute import (`from sysmaint.cli import main`) with `multiprocessing.freeze_support()`, and configured PyInstaller builds with `--paths src` so standalone executables (Inno Setup, Scoop, Chocolatey, Winget) no longer crash with `ImportError: attempted relative import with no known parent package`.
- **Frozen Scheduler Command**: Updated `sysmaint.modules.scheduler.install_schedule()` to invoke the executable directly when running inside a frozen PyInstaller binary instead of passing `-m sysmaint`.

### Added
- Reproducible Windows release build script (`packaging/windows/build.ps1`) that compiles `sysmaint.exe`, verifies `--version` and `--help`, generates the portable `.zip`, and builds the Inno Setup installer.

## [0.1.0] - Sentinel Microservice (2026-11-25)

### Added
- **Microservice Architecture (`sysmaint serve` / `sysmaint-serve`)**: FastAPI + Uvicorn HTTP microservice with OpenAPI docs at `/docs`, `/health`, `/v1/sysinfo`, `/v1/smart-scan`, `/v1/diagnose`, `/v1/scan`, `/v1/repair`, `/v1/recovery/*`, and `/v1/ai/*`, plus `X-Powered-By: Kennny7 Microservices` service headers.
- **Interactive Terminal Client UI (`sysmaint tui` / `sysmaint-tui`)**: Textual + Rich dark-slate/cyan TUI with live CPU, RAM, and Disk telemetry, 5 tabbed workspaces, and optional remote microservice client mode (`--server`).
- **Data Recovery Engine (`sysmaint recovery`)**: Recycle Bin / FreeDesktop Trash inspection and restoration, Windows Volume Shadow Copy (`vssadmin`) & Linux snapshot listing, Office/LibreOffice/temp auto-recovery draft scanning, and safe read-only file signature carving (`pdf`, `png`, `jpg`, `zip`, `sqlite`).
- **Network Stack & Offline Integrity Repair**: Added `network reset` (`netsh winsock reset` / `netsh int ip reset` / `NetworkManager` restart) and `--offline-source` WIM/ESD support for DISM.
- **Modern `uv` Packaging**: Migrated to `src/sysmaint/` layout with `hatchling`, `uv` dependency groups, and `pytest` suite covering recovery, disk, and microservice endpoints.

## [2.0.0] - Legacy Toolkit
- Cross-platform CLI and CustomTkinter GUI for diagnostics, malware scanning (ClamAV, YARA, VirusTotal), system integrity (`DISM`/`SFC`/`dpkg`/`rpm`), junk cleaning, backup/restore, and scheduling.
