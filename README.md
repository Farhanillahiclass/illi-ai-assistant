<p align="center"><img src="./portfolio-visuals/hero.svg" alt="ILLI AI — Offline-First Personal Assistant isometric project banner" width="100%"></p>

# ILLI AI 1.2.8

<p align="center"><a href="https://github.com/Farhanillahiclass/illi-ai-assistant/stargazers"><img src="https://img.shields.io/github/stars/Farhanillahiclass/illi-ai-assistant?style=for-the-badge&logo=github&label=Star%20this%20repo" alt="Star this repository"></a> <a href="https://github.com/Farhanillahiclass"><img src="https://img.shields.io/github/followers/Farhanillahiclass?style=for-the-badge&logo=github&label=Follow%20Farhan" alt="Follow Farhan"></a></p>

**A local-first personal assistant with a Flask dashboard, productivity tools, system monitoring, knowledge features, and optional desktop integrations.**

[![CI](https://github.com/Farhanillahiclass/illi-ai-assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/Farhanillahiclass/illi-ai-assistant/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/Farhanillahiclass/illi-ai-assistant)](https://github.com/Farhanillahiclass/illi-ai-assistant/releases)
[![PyPI version](https://img.shields.io/pypi/v/illi-ai-professional?label=PyPI&cacheSeconds=300)](https://pypi.org/project/illi-ai-professional/)
[![Python](https://img.shields.io/pypi/pyversions/illi-ai-professional)](https://pypi.org/project/illi-ai-professional/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## Table of contents

- [Purpose](#purpose)
- [Features](#features)
- [Architecture](#architecture)
- [Requirements](#requirements)
- [Install and run](#install-and-run)
- [First-time setup](#first-time-setup)
- [CLI commands](#cli-commands)
- [Configuration](#configuration)
- [Privacy and security](#privacy-and-security)
- [Screenshots](#screenshots)
- [Development](#development)
- [Community](#community)
- [Roadmap](#roadmap)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## Purpose

ILLI AI runs on a user's own computer and provides a browser dashboard for personal productivity and supported local system tools. Its bundled intent and FAQ handling is local JSON-based data; ILLI is not a general-purpose large language model.

The project aims to keep useful personal workflows available locally while clearly identifying optional capabilities that require hardware, permissions, or network access.

## Features

- Assistant chat and bundled command/FAQ handling
- Tasks, habits, goals, health entries, notes, memory, and focus timer
- CPU, memory, disk, battery, network, process, and platform information where supported
- PDF upload, text extraction, local knowledge search, and book indexing
- Islamic knowledge and configurable prayer-time features
- Motion detection, OpenCV face fallback, and optional YOLO26n object/person detection
- Windows, macOS, Linux, and browser-based dashboard where the relevant integration is available
- Desktop/Start Menu shortcut management on Windows

Feature availability depends on the operating system, permissions, installed dependencies, camera hardware, and network access.

## Architecture

```text
Browser dashboard -> Flask API -> local JSON data, OpenCV/YOLO, psutil, pypdf
                                      |
                                      +-> ~/.illi or ILLI_HOME
```

- `src/illi_ai/app.py`: installable Flask application
- `src/illi_ai/cli.py`: CLI entry point and shortcut management
- `dashboard/` and `src/illi_ai/dashboard/`: source-checkout and packaged dashboard assets
- `memory/`: public source-checkout defaults and bundled data
- `src/illi_ai/resources/`: package resources, including founder data and YOLO26n weights
- `tests/`: pytest API and Windows shortcut tests

## Requirements

- Windows 10/11, macOS, or Linux
- Python 3.10, 3.11, or 3.12
- pip
- Optional: a camera and the `vision` extra

## Install and run

### Beginner installation

```console
python -m pip install --upgrade pip
python -m pip install illi-ai-professional
illi-ai --check
illi-ai
```

Open <http://127.0.0.1:5000>. Stop ILLI with `Ctrl+C`.

Optional YOLO26n vision support:

```console
python -m pip install "illi-ai-professional[vision]"
```

### Run from source

Windows PowerShell:

```powershell
git clone https://github.com/Farhanillahiclass/illi-ai-assistant.git
cd illi-ai-assistant
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
illi-ai
```

macOS/Linux:

```console
git clone https://github.com/Farhanillahiclass/illi-ai-assistant.git
cd illi-ai-assistant
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
illi-ai
```

## First-time setup

ILLI creates local runtime files automatically. On Windows, installed runtime data is stored under `%USERPROFILE%\.illi`; otherwise it uses `~/.illi`. A source checkout stores public defaults in `memory/` and runtime data in the configured local directory.

Set a custom location:

```powershell
$env:ILLI_HOME="C:\Users\YourName\.illi"
```

The dashboard does not open a public network port by default. Do not expose port 5000 to an untrusted network unless remote mode and TLS are configured.

## CLI commands

```console
illi-ai
illi-ai --check
illi-ai --setup-shortcut
illi-ai --repair-shortcut
illi-ai --remove-shortcut
python -m illi_ai
```

## Configuration

| Variable | Purpose |
|---|---|
| `ILLI_HOME` | Select the local runtime data directory |
| `ILLI_NO_BROWSER` | Disable automatic dashboard browser opening |
| `ILLI_ALLOW_REMOTE` | Set to `1` for opt-in remote access |
| `ILLI_AUTH_TOKEN` | Required bearer token for remote access |
| `ILLI_HOST` | Optional remote bind address |
| `ILLI_TLS_CERT` | Required PEM certificate path for remote TLS |
| `ILLI_TLS_KEY` | Required PEM private-key path for remote TLS |

Remote access requires authentication and TLS certificate/key files. The normal dashboard remains bound to `127.0.0.1`.

## Privacy and security

- Runtime personal data is local and should be protected by the operating-system account and disk controls.
- Data files are not encrypted by ILLI.
- PDF uploads are limited to 20 MB, sanitized, and constrained to the local books directory.
- Remote access is opt-in and never starts over plain HTTP.
- API tokens and private keys must not be committed or shared.
- Debug mode is disabled.
- Prayer-time lookup and optional research integrations may contact external services.
- Dashboard fonts/icons may use external CDN assets.

Read [SECURITY.md](SECURITY.md) and [Troubleshooting](docs/TROUBLESHOOTING.md).

## Screenshots

### Dashboard preview

![ILLI AI dashboard](docs/screenshots/illi-dashboard.png)

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

```console
python -m pytest -v
python -m pip check
python -m compileall .
illi-ai --check
python -m build
python -m twine check dist/*
```

## Community

- **[GitHub Discussions](https://github.com/Farhanillahiclass/illi-ai-assistant/discussions)** are for questions, ideas, suggestions, feedback, and community conversations. Start with [General](https://github.com/Farhanillahiclass/illi-ai-assistant/discussions/categories/general), ask for help in [Questions & Help](https://github.com/Farhanillahiclass/illi-ai-assistant/discussions/categories/questions-help), share proposals in [Ideas & Feature Requests](https://github.com/Farhanillahiclass/illi-ai-assistant/discussions/categories/ideas-feature-requests), post demos in [Show and Tell](https://github.com/Farhanillahiclass/illi-ai-assistant/discussions/categories/show-and-tell), join [Development](https://github.com/Farhanillahiclass/illi-ai-assistant/discussions/categories/development), or visit the [welcome discussion](https://github.com/Farhanillahiclass/illi-ai-assistant/discussions/1).
- **[GitHub Issues](https://github.com/Farhanillahiclass/illi-ai-assistant/issues)** are for reproducible bugs, installation problems, and actionable feature requests. Use the [bug report](https://github.com/Farhanillahiclass/illi-ai-assistant/issues) or [feature request](https://github.com/Farhanillahiclass/illi-ai-assistant/issues) entry point.
- **[Pull Requests](https://github.com/Farhanillahiclass/illi-ai-assistant/pulls)** are for code contributions, documentation, tests, and other improvements.
- Read the [Contributing guide](https://github.com/Farhanillahiclass/illi-ai-assistant/blob/main/CONTRIBUTING.md) and [Support guide](https://github.com/Farhanillahiclass/illi-ai-assistant/blob/main/.github/SUPPORT.md) before opening a request.

## Roadmap

See [ROADMAP.md](ROADMAP.md). Proposed features are not implemented merely because they appear on the roadmap.

## Troubleshooting

- `illi-ai` unavailable: activate the environment or use `python -m illi_ai`
- Port 5000 occupied: stop the other service
- Camera unavailable: check hardware, permissions, and OpenCV
- YOLO unavailable: install `.[vision]`; OpenCV fallback remains available
- PDF text unavailable: scanned PDFs may require OCR
- Remote startup rejected: provide token, certificate, and key

## License

ILLI AI is available under the [MIT License](LICENSE).


## Visual overview

<p align="center"><img src="./portfolio-visuals/architecture.svg" alt="ILLI AI — Offline-First Personal Assistant architecture" width="100%"></p>
<p align="center"><img src="./portfolio-visuals/project-cards.svg" alt="ILLI AI — Offline-First Personal Assistant capability cards" width="100%"></p>


## Technology stack

<img src="https://img.shields.io/badge/Python-25364a?style=for-the-badge&logo=python&logoColor=white" alt="Python"> <img src="https://img.shields.io/badge/Flask-25364a?style=for-the-badge&logo=flask&logoColor=white" alt="Flask"> <img src="https://img.shields.io/badge/OpenCV-25364a?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV"> <img src="https://img.shields.io/badge/YOLO-25364a?style=for-the-badge&logo=ultralytics&logoColor=white" alt="YOLO"> <img src="https://img.shields.io/badge/psutil-25364a?style=for-the-badge&logo=python&logoColor=white" alt="psutil"> <img src="https://img.shields.io/badge/PyPDF-25364a?style=for-the-badge&logo=adobeacrobatreader&logoColor=white" alt="PyPDF"> <img src="https://img.shields.io/badge/pytest-25364a?style=for-the-badge&logo=pytest&logoColor=white" alt="pytest"> <img src="https://img.shields.io/badge/PyPI-25364a?style=for-the-badge&logo=pypi&logoColor=white" alt="PyPI">


## ⭐ Support this project

[Star this repository](https://github.com/Farhanillahiclass/illi-ai-assistant/stargazers) · [Share this project](https://github.com/Farhanillahiclass/illi-ai-assistant) · [Open an issue](https://github.com/Farhanillahiclass/illi-ai-assistant/issues)

## 👋 Follow & connect

- [GitHub profile / Follow](https://github.com/Farhanillahiclass)
- [LinkedIn](https://www.linkedin.com/in/muhammadfarhanmrs)
- [Portfolio](https://github.com/Farhanillahiclass/farhan-ai-engineering-portfolio)
- [YouTube](https://www.youtube.com/@LetsAutomateThat_n8n)
- [Watch project demo](https://youtu.be/vnCPb6D8FA0)

- [MRS team profile](https://mrsplatform.tech/team/muhammad-farhan/)
- [Kaggle profile](https://www.kaggle.com/muhammadfarhanmrs)
- [MRS official LinkedIn](https://www.linkedin.com/company/mrs-official/)
