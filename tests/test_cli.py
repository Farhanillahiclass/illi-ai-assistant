import json
import os
import socket
import subprocess
import sys
import time
from urllib.error import URLError
from urllib.request import urlopen
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if os.environ.get("ILLI_TEST_INSTALLED_PACKAGE") != "1":
    sys.path.insert(0, str(ROOT / "src"))

from illi_ai import cli


def test_startup_check_supported_python(monkeypatch):
    monkeypatch.setattr(
        cli.sys,
        "version_info",
        (3, 12, 3, "final", 0),
    )
    assert cli._check_supported_python() == []


def test_startup_check_reports_supported_python(monkeypatch):
    monkeypatch.setattr(
        cli.sys,
        "version_info",
        (3, 9, 18, "final", 0),
    )
    problems = cli._check_supported_python()
    assert len(problems) == 1
    assert "Python 3.10, 3.11, or 3.12" in problems[0]


def test_startup_check_rejects_remote_mode_without_token(monkeypatch):
    monkeypatch.setenv("ILLI_ALLOW_REMOTE", "1")
    monkeypatch.delenv("ILLI_AUTH_TOKEN", raising=False)
    monkeypatch.delenv("ILLI_TLS_CERT", raising=False)
    monkeypatch.delenv("ILLI_TLS_KEY", raising=False)
    monkeypatch.setattr(cli, "_check_supported_python", lambda: [])
    monkeypatch.setattr(cli, "_check_runtime_dependencies", lambda: [])
    problems = cli._run_startup_check()
    assert any("ILLI_AUTH_TOKEN" in problem for problem in problems)
    assert any("ILLI_TLS_CERT" in problem for problem in problems)


@pytest.mark.skipif(sys.platform != "win32", reason="Windows shortcut integration test")
@pytest.mark.parametrize(
    ("frozen", "expected_arguments"),
    [(False, "-m illi_ai"), (True, "")],
)
def test_shortcut_setup_repair_and_removal(
    tmp_path, monkeypatch, frozen, expected_arguments
):
    monkeypatch.setattr(cli, "_desktop_directory", lambda: tmp_path)
    monkeypatch.setattr(cli.sys, "frozen", frozen, raising=False)
    shortcut = tmp_path / "ILLI AI.lnk"
    sentinel = tmp_path / "keep-user-file.txt"
    sentinel.write_text("keep", encoding="utf-8")

    assert cli.create_shortcut() == shortcut
    assert shortcut.is_file()
    assert cli.create_shortcut() == shortcut

    environment = os.environ.copy()
    environment["ILLI_TEST_SHORTCUT"] = str(shortcut)
    script = (
        "$shell = New-Object -ComObject WScript.Shell; "
        "$link = $shell.CreateShortcut($env:ILLI_TEST_SHORTCUT); "
        "[Console]::WriteLine($link.TargetPath); "
        "[Console]::WriteLine($link.Arguments); "
        "[Console]::WriteLine($link.IconLocation)"
    )
    powershell = os.path.join(
        os.environ.get("SystemRoot", r"C:\Windows"),
        "System32",
        "WindowsPowerShell",
        "v1.0",
        "powershell.exe",
    )
    result = subprocess.run(
        [powershell, "-NoProfile", "-NonInteractive", "-Command", script],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
        timeout=20,
    )
    target, arguments, icon = result.stdout.splitlines()

    assert os.path.samefile(target, sys.executable)
    assert arguments == expected_arguments
    assert "illi.ico" in icon

    assert cli.remove_shortcut() is True
    assert cli.remove_shortcut() is False
    assert not shortcut.exists()
    assert sentinel.read_text(encoding="utf-8") == "keep"


@pytest.mark.skipif(sys.platform != "win32", reason="Windows shortcut integration test")
def test_shortcut_launches_application(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "_desktop_directory", lambda: tmp_path)
    shortcut = cli.create_shortcut()

    with socket.socket() as probe:
        try:
            probe.bind(("127.0.0.1", 5000))
        except OSError:
            pytest.skip("Port 5000 is already in use; cannot safely launch the test server.")

    environment = os.environ.copy()
    environment["ILLI_TEST_SHORTCUT"] = str(shortcut)
    process_id = int(
        cli._run_powershell(
            "$ErrorActionPreference = 'Stop'; "
            "$process = Start-Process -FilePath $env:ILLI_TEST_SHORTCUT -PassThru; "
            "[Console]::WriteLine($process.Id)",
            environment,
        )
    )
    ready = False
    try:
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            try:
                with urlopen("http://127.0.0.1:5000/api/status", timeout=1) as response:
                    status = json.load(response)
                ready = response.status == 200 and status["name"] == "ILLI AI"
                if ready:
                    break
            except (OSError, URLError, ValueError):
                time.sleep(0.5)
        assert ready, "The Desktop shortcut did not start the ILLI dashboard."
    finally:
        stop_environment = os.environ.copy()
        stop_environment["ILLI_TEST_PROCESS_ID"] = str(process_id)
        cli._run_powershell(
            "$ErrorActionPreference = 'Stop'; "
            "Stop-Process -Id ([int]$env:ILLI_TEST_PROCESS_ID) -Force",
            stop_environment,
        )
