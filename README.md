# ILLI AI 1.2.7

**A local-first personal assistant with a web dashboard, productivity tools, system monitoring, and optional desktop integrations.**

ILLI AI runs on your computer and provides a browser-based interface for selected personal productivity and system tools. Its command and FAQ handling uses bundled local intent/response data; ILLI is **not** a ChatGPT-equivalent foundation model.

## Quick start

1. Confirm that Python 3.10, 3.11, or 3.12 is installed.
2. Run `python -m pip install illi-ai-professional`.
3. Run `illi-ai --check` to verify Python and dependencies.
4. Run `illi-ai`, then open <http://127.0.0.1:5000>.
5. Stop ILLI by pressing `Ctrl+C` in the terminal.

For a complete beginner-friendly guide, see [Installation](docs/INSTALLATION.md). For startup and package errors, see [Troubleshooting](docs/TROUBLESHOOTING.md).

[![PyPI version](https://img.shields.io/pypi/v/illi-ai-professional)](https://pypi.org/project/illi-ai-professional/)
[![Python versions](https://img.shields.io/pypi/pyversions/illi-ai-professional)](https://pypi.org/project/illi-ai-professional/1.2.7/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## What ILLI AI does

The Python/Flask application serves a dashboard on your own computer. It stores the web application's notes, preferences, tasks, and other runtime data locally, and provides supported integrations with your operating system and selected online services.

## Features

- **Dashboard and assistant:** Local dashboard with bundled intent and FAQ command handling.
- **Productivity:** Tasks, habits, goals, notes, health entries, and a focus timer.
- **System information:** CPU, memory, disk, battery, and process information where supported.
- **Knowledge:** Built-in knowledge resources, PDF text extraction, and local search indexes.
- **Islamic tools:** Knowledge content, reminders, and prayer-time lookup.
- **Optional integrations:** Camera/vision and operating-system media or application controls where supported.

Feature availability depends on the operating system, permissions, installed dependencies, hardware, and network access. The included intent/FAQ data is not a foundation-model training set.

### Optional YOLO26n vision

Install the optional vision extra to enable Ultralytics YOLO26n object and person detection:

```console
pip install "illi-ai-professional[vision]"
```

The nano checkpoint is bundled with the package. OpenCV motion and face detection remain available as fallbacks.

## Screenshots

No screenshots are included because verified application captures are not currently available in the repository.

## Technology

- Python 3.10, 3.11, or 3.12
- Flask web server
- HTML, CSS, and JavaScript dashboard
- psutil, OpenCV, NumPy, and pypdf integrations
- JSON-backed local application data

## Supported platforms

The web dashboard and Python package support Windows, macOS, and Linux with **Python 3.10, 3.11, or 3.12**. Windows Desktop shortcut management is Windows-only and uses Windows PowerShell.

## Install from PyPI

```console
python -m pip install illi-ai-professional
illi-ai
```

The command starts the local server and opens the dashboard at <http://127.0.0.1:5000>. To start the package as a Python module instead:

```console
python -m illi_ai
```

If the `illi-ai` command is not found, make sure you installed the package into the Python environment whose `Scripts` (Windows) or `bin` (macOS/Linux) directory is on your `PATH`. You can also launch it with `python -m illi_ai`.

## Windows Desktop shortcut

Run these commands from the same Python environment where ILLI AI is installed:

```console
illi-ai --setup-shortcut
illi-ai --repair-shortcut
illi-ai --remove-shortcut
```

Setup creates or replaces the **ILLI AI** shortcut on your Desktop and uses the icon bundled with the package. Repair recreates that shortcut. Removal deletes only the shortcut; it does not remove ILLI's user data.

### Standalone Windows installer

A Windows setup executable has been built and tested locally, but has **not** been published. The current [GitHub Releases page](https://github.com/Farhanillahiclass/illi-ai-assistant/releases) contains the older v1.2.5 release and no installer binary. Do not treat the local build as a public download.

The installer is intended for **64-bit Windows 10 and 11** and bundles the Python runtime and application dependencies, so Python does not need to be installed separately. It offers an install location, a Start Menu shortcut, an optional Desktop shortcut, and an option to launch ILLI after setup. Uninstall through **Settings → Apps → Installed apps**; the installer does not remove ILLI's user data under `%USERPROFILE%\.illi`.

The installer is an additional distribution method; it does not replace or change the PyPI package. It was validated on Windows 11 x64; Windows 10 is the intended minimum but was not available for local testing. The PyPI method requires a supported Python installation and remains:

```console
python -m pip install illi-ai-professional
illi-ai
```

To build and test the installer locally, install Inno Setup 6 or 7, then run `BUILD_AND_TEST_WINDOWS_INSTALLER.bat` from the repository root. The script uses an isolated build environment and writes `dist\installer\ILLI-AI-Setup-1.2.7.exe`. Set `ISCC_PATH` if `ISCC.exe` is not discoverable. The build/test process requires network access to install build dependencies and validate the published PyPI package. Windows installer integration checks require port 5000 to be available; they use temporary Start Menu and Desktop locations rather than changing the current user's shortcuts. See [installer release notes](installer/RELEASE_NOTES.md) for the local validation summary.

## Run from source

```console
git clone https://github.com/Farhanillahiclass/illi-ai-assistant.git
cd illi-ai-assistant
python -m venv .venv
```

Activate the environment if desired:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```console
# Windows Command Prompt
.venv\Scripts\activate.bat

# macOS or Linux
source .venv/bin/activate
```

Install the checkout and launch the same package entry point used after a PyPI install:

```console
python -m pip install --upgrade pip
python -m pip install .
illi-ai
```

For development and tests, install the test extra:

```console
python -m pip install -e ".[test]"
```

The repository also retains `python main.py` as a small terminal overview using the `core/` and `modules/` helpers. It is separate from the Flask dashboard; use `illi-ai` or `python -m illi_ai` to run the supported web application.

## Tests

On Windows, run the complete local release checks from Command Prompt:

```bat
RUN_ALL_TESTS.bat
```

This runs syntax checks, tests, builds and validates the wheel and source distribution, then installs and smoke-tests both distributions in temporary environments. It also checks the Windows shortcut lifecycle when run on Windows.

For a focused test run after installing the test extra:

```console
python -m pytest -q
```

## Project structure

```text
illi-ai-assistant/
├── app.py                       # Source-checkout Flask entry point
├── main.py                      # Terminal overview using core/ and modules/
├── core/                        # Core helper for the terminal overview
├── modules/                     # System, task, and Islamic-tool helpers
├── dashboard/                   # Dashboard assets for source-checkout app.py
├── memory/
│   ├── founder.json             # Public author profile
│   ├── knowledge/               # Built-in knowledge content
│   └── training/                # Intent/FAQ source data
├── scripts/                     # Training, test, and installer build scripts
├── installer/                   # Inno Setup definition and installer release notes
├── src/illi_ai/                 # Installable package, CLI, and bundled assets
├── tests/                       # API and Windows shortcut tests
├── pyproject.toml               # Package metadata and entry points
├── requirements.txt             # Runtime dependencies for source checkout
├── RUN_ALL_TESTS.bat            # Windows local release-test command
└── BUILD_AND_TEST_WINDOWS_INSTALLER.bat  # Build and test Windows installer
```

## Privacy and local data

- The Flask application stores runtime data under `~/.illi` (Windows: `%USERPROFILE%\.illi`). Set `ILLI_HOME` to choose another data directory.
- ILLI does not require an AI API key. Optional online features can contact external services; for example, prayer-time lookup and research can send the requested city or search query to those services.
- Dashboard fonts and icons are loaded from external font/CDN hosts when the dashboard is opened with network access.
- Uploaded PDF content and generated indexes are stored in the local ILLI data directory.
- Data files are not encrypted by ILLI. Protect your operating-system account and local disk, and do not put private runtime data in the public repository.
- Uninstalling the Python package does not delete the `~/.illi` data directory. Remove the Desktop shortcut separately if you no longer need it.

## Security considerations

The Flask dashboard and API are **local and unauthenticated**. The server binds to `127.0.0.1` by default; do not expose it to a public or shared network without adding and reviewing appropriate authentication and security controls. Do not store credentials or sensitive documents in the repository. See [SECURITY.md](SECURITY.md) for reporting guidance.

## Known limitations

- Supported Python versions are 3.10, 3.11, and 3.12.
- The dashboard is local and currently unauthenticated.
- Shutdown and restart requests do not execute actual system power actions.
- The tested Windows installer is unsigned and has not yet been published; the setup executable can be built locally as described above.
- Windows 10 compatibility is targeted but was not locally exercised; the installer was tested on Windows 11 x64.
- Optional features may require OS permissions, compatible hardware, or network access.
- Prayer-time fallback values are illustrative only and must not be relied on as accurate prayer times.
- ILLI's bundled command/FAQ handling is not a general-purpose large language model.

## Troubleshooting

- **`illi-ai` is not recognized:** Install into the active environment and ensure its scripts directory is on `PATH`, or run `python -m illi_ai`.
- **Port 5000 is already in use:** Stop the other service using that port before starting ILLI.
- **Camera or system data is unavailable:** Check OS permissions, hardware availability, and the relevant dependency installation.
- **Online prayer or research information is unavailable:** Check network access. Offline prayer-time fallback values are illustrative, not authoritative.
- **A feature behaves differently on your OS:** Some desktop integrations are platform-specific; include your OS and Python version in a bug report.

## Contributing

Contributions and issue reports are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before submitting a change. Please include reproduction steps and your OS/Python versions, and remove personal data or secrets from logs.

- Development setup: [Development guide](docs/DEVELOPMENT.md)
- Feature roadmap: [ROADMAP.md](ROADMAP.md)
- Security policy: [SECURITY.md](SECURITY.md)

## License

ILLI AI is distributed under the [MIT License](LICENSE).

## Author and links

- **Author:** Muhammad Farhan
- **GitHub:** <https://github.com/Farhanillahiclass>
- **Repository:** <https://github.com/Farhanillahiclass/illi-ai-assistant>
- **PyPI:** <https://pypi.org/project/illi-ai-professional/1.2.7/>
- **LinkedIn:** <https://www.linkedin.com/in/muhammadfarhanmrs>
