# ILLI AI Installation Guide

## System requirements

- Windows 10/11 (64-bit), macOS, or Linux
- Python 3.10, 3.11, or 3.12
- A browser
- Optional: camera, psutil, OpenCV, and network access for relevant integrations

## Windows: PyPI installation for beginners

1. Install Python 3.12 from <https://www.python.org/downloads/>.
2. During setup, select **Add python.exe to PATH**.
3. Open **Command Prompt** or **PowerShell**.
4. Run:

   ```console
   python --version
   python -m pip install --upgrade pip
   python -m pip install illi-ai-professional
   ```

5. Check the installation:

   ```console
   illi-ai --check
   ```

6. Start ILLI:

   ```console
   illi-ai
   ```

7. Open <http://127.0.0.1:5000>. If the browser does not open, enter the address manually.
8. Stop ILLI with `Ctrl+C` in the terminal.

Create or repair a Desktop shortcut:

```console
illi-ai --setup-shortcut
illi-ai --repair-shortcut
illi-ai --remove-shortcut
```

## Windows standalone installer

The standalone installer is not currently published on the GitHub Releases page. A Windows 11 x64 build can be produced locally with Inno Setup 6/7:

```bat
BUILD_AND_TEST_WINDOWS_INSTALLER.bat
```

The installer bundles the application and does not require a separate Python installation. It is per-user and does not remove data under `%USERPROFILE%\.illi` during uninstall.

## macOS and Linux

```console
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install illi-ai-professional
illi-ai --check
illi-ai
```

## Install from source

```console
git clone https://github.com/Farhanillahiclass/illi-ai-assistant.git
cd illi-ai-assistant
python -m venv .venv
```

Activate `.venv`, then:

```console
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
illi-ai --check
illi-ai
```

## First run

ILLI creates local runtime files under `~/.illi` (Windows: `%USERPROFILE%\.illi`). Set `ILLI_HOME` to use another directory:

```console
# Windows PowerShell
$env:ILLI_HOME="C:\Users\YourName\.illi"

# macOS/Linux
export ILLI_HOME="$HOME/.illi"
```

Missing configuration and memory JSON files are seeded with safe defaults. An invalid JSON file produces a warning and falls back to defaults; it is not silently ignored.

## Network and shutdown

The dashboard is local at <http://127.0.0.1:5000> and is not public by default. To stop it, press `Ctrl+C`. Closing the terminal or process without a restart/power action does not change your computer's shutdown state.
