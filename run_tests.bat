@echo off
setlocal
call "%~dp0RUN_ALL_TESTS.bat" %*
exit /b %ERRORLEVEL%
