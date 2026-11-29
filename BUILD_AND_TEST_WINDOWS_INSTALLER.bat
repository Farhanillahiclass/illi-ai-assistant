@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "scripts\build_windows_installer.ps1" %*
exit /b %ERRORLEVEL%
