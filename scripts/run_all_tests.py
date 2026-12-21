"""Run local checks and fresh wheel/sdist installation smoke tests."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "RUN_ALL_TESTS.report.txt"


def record(label: str, command: list[str], cwd: Path, env: dict[str, str]) -> bool:
    print(f"\n== {label} ==")
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            env=env,
            text=True,
            capture_output=True,
            timeout=900,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        output = f"{type(exc).__name__}: {exc}"
        success = False
    else:
        output = result.stdout
        if result.stderr:
            output += ("\n" if output else "") + result.stderr
        success = result.returncode == 0

    status = "PASS" if success else "FAIL"
    print(f"{status}: {label}")
    if output:
        print(output.rstrip())
    with REPORT.open("a", encoding="utf-8") as report:
        report.write(f"\n{'=' * 16} {status}: {label} {'=' * 16}\n")
        report.write(output)
        if output and not output.endswith("\n"):
            report.write("\n")
    return success


def venv_python(environment: Path) -> Path:
    scripts = "Scripts" if os.name == "nt" else "bin"
    executable = "python.exe" if os.name == "nt" else "python"
    return environment / scripts / executable


def installed_distribution_checks(
    label: str,
    artifact: Path,
    temporary_root: Path,
    base_env: dict[str, str],
) -> list[bool]:
    environment = temporary_root / f"{label}-environment"
    venv.EnvBuilder(with_pip=True).create(environment)
    python = venv_python(environment)
    script_name = "illi-ai.exe" if os.name == "nt" else "illi-ai"
    launcher = python.parent / script_name
    runtime = temporary_root / f"{label}-runtime"
    runtime.mkdir()
    env = base_env.copy()
    env["ILLI_HOME"] = str(runtime)
    env["ILLI_NO_BROWSER"] = "1"
    results = [
        record(
            f"{label}: install distribution",
            [str(python), "-m", "pip", "install", str(artifact)],
            temporary_root,
            env,
        ),
        record(f"{label}: dependency check", [str(python), "-m", "pip", "check"], temporary_root, env),
        record(f"{label}: console entry point", [str(launcher), "--help"], temporary_root, env),
        record(f"{label}: module entry point", [str(python), "-m", "illi_ai", "--help"], temporary_root, env),
    ]
    results.append(
        record(
            f"{label}: install shortcut-test dependency",
            [str(python), "-m", "pip", "install", "pytest>=8,<10"],
            temporary_root,
            env,
        )
    )
    shortcut_env = env.copy()
    shortcut_env["ILLI_TEST_INSTALLED_PACKAGE"] = "1"
    results.append(
        record(
            f"{label}: installed-package shortcut lifecycle and launch",
            [
                str(python),
                "-m",
                "pytest",
                "-q",
                "--basetemp",
                str(temporary_root / f"{label}-shortcut-pytest"),
                str(ROOT / "tests" / "test_cli.py"),
            ],
            temporary_root,
            shortcut_env,
        )
    )

    smoke_code = (
        "from illi_ai.app import app, load_trained; "
        "client = app.test_client(); "
        "assert client.get('/').status_code == 200; "
        "assert client.get('/api/status').json['version'] == '1.2.6'; "
        "assert client.get('/api/knowledge').json['count'] > 0; "
        "assert client.get('/api/founder').json['name'] == 'Muhammad Farhan'; "
        "assert load_trained()['inverted']; "
        "assert client.get('/api/tasks').status_code == 200"
    )
    results.append(
        record(
            f"{label}: installed application smoke test",
            [str(python), "-c", smoke_code],
            temporary_root,
            env,
        )
    )

    sentinel = runtime / "user-data-sentinel.txt"
    sentinel.write_text("preserve", encoding="utf-8")
    uninstall_ok = record(
        f"{label}: uninstall package",
        [str(python), "-m", "pip", "uninstall", "-y", "illi-ai-professional"],
        temporary_root,
        env,
    )
    preserved = sentinel.is_file() and sentinel.read_text(encoding="utf-8") == "preserve"
    with REPORT.open("a", encoding="utf-8") as report:
        status = "PASS" if preserved else "FAIL"
        report.write(f"\n{'=' * 16} {status}: {label} preserves user data on uninstall {'=' * 16}\n")
    print(f"{'PASS' if preserved else 'FAIL'}: {label} preserves user data on uninstall")
    results.extend([uninstall_ok, preserved])
    return results


def main() -> int:
    REPORT.write_text("ILLI AI local release verification report\n", encoding="utf-8")
    base_env = os.environ.copy()
    all_results: list[bool] = []

    with tempfile.TemporaryDirectory(prefix="illi-release-check-") as temporary_name:
        temporary_root = Path(temporary_name)
        test_env = base_env.copy()
        test_env["ILLI_HOME"] = str(temporary_root / "pytest-runtime")
        test_env["ILLI_NO_BROWSER"] = "1"

        all_results.append(
            record(
                "Python syntax compilation",
                [sys.executable, "-m", "compileall", "-q", "app.py", "main.py", "src", "tests", "scripts"],
                ROOT,
                test_env,
            )
        )
        all_results.append(
            record(
                "Unit and API tests",
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "-q",
                    "--basetemp",
                    str(temporary_root / "pytest-tmp"),
                ],
                ROOT,
                test_env,
            )
        )
        all_results.append(record("Development environment dependencies", [sys.executable, "-m", "pip", "check"], ROOT, test_env))

        distribution_dir = temporary_root / "distributions"
        distribution_dir.mkdir()
        build_ok = record(
            "Build wheel and source distribution",
            [sys.executable, "-m", "build", "--outdir", str(distribution_dir)],
            ROOT,
            test_env,
        )
        all_results.append(build_ok)
        if build_ok:
            wheel_files = list(distribution_dir.glob("*.whl"))
            source_files = list(distribution_dir.glob("*.tar.gz"))
            if len(wheel_files) != 1 or len(source_files) != 1:
                all_results.append(False)
                with REPORT.open("a", encoding="utf-8") as report:
                    report.write("FAIL: Expected exactly one wheel and one source distribution.\n")
            else:
                all_results.append(
                    record(
                        "Twine archive validation",
                        [sys.executable, "-m", "twine", "check", str(wheel_files[0]), str(source_files[0])],
                        ROOT,
                        test_env,
                    )
                )
                all_results.extend(
                    installed_distribution_checks("wheel", wheel_files[0], temporary_root, base_env)
                )
                all_results.extend(
                    installed_distribution_checks("sdist", source_files[0], temporary_root, base_env)
                )

    passed = sum(all_results)
    total = len(all_results)
    final = f"\nResult: {passed}/{total} checks passed."
    print(final)
    with REPORT.open("a", encoding="utf-8") as report:
        report.write(final + "\n")
    return 0 if all(all_results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
