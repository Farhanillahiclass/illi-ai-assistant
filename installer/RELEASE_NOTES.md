# ILLI AI 1.2.7 — Windows Installer

## Status

Prepared for the 1.2.7 release. The installer binary and Windows validation for this patch release are pending on Windows hardware.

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

Run `BUILD_AND_TEST_WINDOWS_INSTALLER.bat` on Windows 10 or 11 x64 after Inno Setup 6 or 7 is installed. The script builds, installs, launches, validates, uninstalls, and reinstalls an isolated 1.2.7 installer.

The 1.2.6 installer was previously built and tested locally on Windows 11 x64. It must not be reused as a 1.2.7 release artifact.

## Build output

`dist\installer\ILLI-AI-Setup-1.2.7.exe` (generated locally; not committed until a validated Windows build exists).
