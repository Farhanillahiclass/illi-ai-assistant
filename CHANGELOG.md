# Changelog

## 1.2.8 - Release candidate

- Added CV-derived Founder profile information and expanded Founder dashboard rendering.
- Added optional Ultralytics YOLO26n vision object/person detection with OpenCV fallback.
- Bundled `yolo26n.pt` in the package and added the `vision` package extra.
- Added collision-safe PDF filenames and an explicit 20 MB upload limit.
- Required TLS certificate and key paths for explicitly enabled remote access.
- Improved session-cookie security and remote-mode startup checks.
- Expanded open-source documentation and GitHub community templates.

## 1.2.7 - 2026-12-21

- Added `illi-ai --check` startup diagnostics for Python and dependencies.
- Added first-run installation and troubleshooting documentation.
- Added safer PDF upload limits and filename/path validation.
- Added cross-platform battery error handling for system monitoring.
- Added optional bearer-token protection for explicitly enabled remote access.
- Added modern GitHub issue forms and CI coverage across Windows, macOS, Linux, and Python 3.10-3.12.
- Added regression tests for invalid configuration, uploads, remote authentication, and system-monitor availability.
- Updated the Founder profile with CV-derived automation, MRS, education, and certification information.
- Added optional YOLO26n vision object/person detection with OpenCV fallback.
- Bundled the YOLO26n nano checkpoint and added the `vision` package extra.
- Added unique PDF filenames for duplicate uploads and a 20 MB application upload limit.
- Required TLS certificate and key configuration for explicitly enabled remote access.

## 1.2.6 - 2026-11-29

- PyPI package `illi-ai-professional` with `illi-ai` and `illi` console commands
- `python -m illi_ai` module entry point
- Windows Desktop shortcut setup, repair, and removal commands
- Local Flask dashboard and API
- Tasks, habits, goals, health, notes, memory, Islamic tools, system monitoring, and knowledge features
- Windows virtual-environment, shortcut, and complete local test commands
