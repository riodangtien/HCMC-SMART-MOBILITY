@echo off
powershell.exe -NoProfile -File "%~dp0scripts\local_backend.ps1" -Action check
exit /b %errorlevel%
