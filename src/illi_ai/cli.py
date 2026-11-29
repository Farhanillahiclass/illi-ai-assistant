"""Command-line entry point for ILLI AI."""

import argparse
import os
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

from illi_ai.app import main as run_server

_DASHBOARD_URL = "http://127.0.0.1:5000"
_SHORTCUT_NAME = "ILLI AI.lnk"


def _run_powershell(script: str, environment=None) -> str:
    powershell = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    if not powershell.is_file():
        raise RuntimeError("Windows PowerShell was not found.")

    try:
        result = subprocess.run(
            [str(powershell), "-NoProfile", "-NonInteractive", "-Command", script],
            check=False,
            capture_output=True,
            text=True,
            timeout=20,
            env=environment,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("Windows PowerShell timed out while handling the shortcut.") from exc

    if result.returncode:
        details = result.stderr.strip() or result.stdout.strip()
        message = f"Windows could not complete the shortcut operation (exit {result.returncode})."
        if details:
            message = f"{message} {details}"
        raise RuntimeError(message)
    return result.stdout.strip()


def _desktop_directory() -> Path:
    if sys.platform != "win32":
        raise OSError("Desktop shortcuts are supported only on Windows.")

    script = (
        "$ErrorActionPreference = 'Stop'; "
        "[Console]::Write([Environment]::GetFolderPath([Environment+SpecialFolder]::Desktop))"
    )
    directory = _run_powershell(script)
    if not directory:
        raise RuntimeError("Windows did not return a Desktop folder path.")
    desktop = Path(directory)
    if not desktop.is_dir():
        raise FileNotFoundError(f"The Windows Desktop folder does not exist: {desktop}")
    return desktop


def create_shortcut() -> Path:
    """Create or repair the current user's ILLI AI desktop shortcut."""
    desktop = _desktop_directory()
    icon = Path(__file__).resolve().parent / "resources" / "illi.ico"
    interpreter = Path(sys.executable).resolve()
    arguments = "" if getattr(sys, "frozen", False) else "-m illi_ai"
    if not icon.is_file():
        raise FileNotFoundError(f"The packaged ILLI AI icon is missing: {icon}")
    if not interpreter.is_file():
        raise FileNotFoundError(f"The Python interpreter was not found: {interpreter}")

    shortcut = desktop / _SHORTCUT_NAME
    environment = os.environ.copy()
    environment.update(
        {
            "ILLI_SHORTCUT_PATH": str(shortcut),
            "ILLI_SHORTCUT_ICON": str(icon),
            "ILLI_SHORTCUT_TARGET": str(interpreter),
            "ILLI_SHORTCUT_ARGUMENTS": arguments,
            "ILLI_SHORTCUT_WORKING_DIRECTORY": str(Path.home()),
        }
    )
    script = """
$ErrorActionPreference = 'Stop'
$shell = New-Object -ComObject WScript.Shell
$link = $shell.CreateShortcut($env:ILLI_SHORTCUT_PATH)
$link.TargetPath = $env:ILLI_SHORTCUT_TARGET
$link.Arguments = $env:ILLI_SHORTCUT_ARGUMENTS
$link.WorkingDirectory = $env:ILLI_SHORTCUT_WORKING_DIRECTORY
$link.IconLocation = '"' + $env:ILLI_SHORTCUT_ICON + '",0'
$link.Description = 'ILLI AI personal assistant'
$link.Save()
"""
    _run_powershell(script, environment)
    return shortcut


def remove_shortcut() -> bool:
    """Remove only the ILLI AI shortcut, leaving all user data untouched."""
    shortcut = _desktop_directory() / _SHORTCUT_NAME
    try:
        shortcut.unlink()
    except FileNotFoundError:
        return False
    return True


def _open_dashboard() -> None:
    if os.environ.get("ILLI_NO_BROWSER") == "1":
        return
    try:
        opened = webbrowser.open_new_tab(_DASHBOARD_URL)
    except (OSError, webbrowser.Error) as exc:
        print(f"Could not open a browser: {exc}. Open {_DASHBOARD_URL} manually.", file=sys.stderr)
        return
    if not opened:
        print(f"Open {_DASHBOARD_URL} in your browser.")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="illi-ai",
        description="Start the local ILLI AI dashboard or manage its Windows shortcut.",
    )
    shortcut_options = parser.add_mutually_exclusive_group()
    shortcut_options.add_argument(
        "--setup-shortcut",
        action="store_true",
        help="Create an ILLI AI shortcut on the Windows Desktop.",
    )
    shortcut_options.add_argument(
        "--repair-shortcut",
        action="store_true",
        help="Recreate the ILLI AI Desktop shortcut.",
    )
    shortcut_options.add_argument(
        "--remove-shortcut",
        action="store_true",
        help="Remove only the ILLI AI Desktop shortcut.",
    )
    args = parser.parse_args(argv)

    if args.setup_shortcut or args.repair_shortcut:
        try:
            shortcut = create_shortcut()
        except (OSError, RuntimeError) as exc:
            print(f"Could not create the ILLI AI shortcut: {exc}", file=sys.stderr)
            return 1
        print(f"ILLI AI shortcut created: {shortcut}")
        return 0

    if args.remove_shortcut:
        try:
            removed = remove_shortcut()
        except (OSError, RuntimeError) as exc:
            print(f"Could not remove the ILLI AI shortcut: {exc}", file=sys.stderr)
            return 1
        if removed:
            print("ILLI AI Desktop shortcut removed. User data was not changed.")
        else:
            print("No ILLI AI Desktop shortcut was found. User data was not changed.")
        return 0

    opener = threading.Timer(1.0, _open_dashboard)
    opener.daemon = True
    opener.start()
    try:
        run_server()
    except KeyboardInterrupt:
        print("\nILLI AI stopped.")
    return 0
