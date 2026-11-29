# ILLI AI 1.2.6 — Windows Installer

## Status

Prepared and validated locally. This installer has not been attached to a GitHub release or published as a PyPI artifact.

## Installation

- 64-bit Windows 10 or Windows 11; Windows 11 x64 was tested locally.
- No separate Python installation is required.
- The wizard lets the user choose an install directory, creates a Start Menu shortcut, offers an optional Desktop shortcut, and can launch ILLI AI after setup.
- Uninstall through Windows **Settings → Apps → Installed apps**. It removes installed application files and its shortcuts, while leaving user data in `%USERPROFILE%\.illi` untouched.

## Security and privacy

- Per-user installation; no administrator permission is requested.
- No telemetry or embedded credentials.
- The dashboard binds to `127.0.0.1:5000` and is unauthenticated.
- The installer is unsigned. No certificate or publisher signature is claimed.

## Local validation

Built on Windows 11 x64 (OS build 22621) with Python 3.12.13, PyInstaller 6.22.3, and Inno Setup 7.1.1.

The local build/test command completed with 12 checks passed, including Python compilation, 8 project tests, installer compilation, fresh installation, Start Menu and Desktop shortcut launches, dashboard/API/resource checks, uninstall, reinstall, user-data preservation, and an isolated install/import/CLI/API smoke test of the published `illi-ai-professional==1.2.6` package.

Windows 10 was not available for testing. The existing PyPI package was not changed or uploaded.

## Build output

`dist\installer\ILLI-AI-Setup-1.2.6.exe` (local build output; generated binaries are not committed).
