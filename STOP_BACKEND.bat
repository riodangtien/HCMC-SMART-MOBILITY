@echo off
powershell.exe -NoProfile -File "%~dp0scripts\local_backend.ps1" -Action stop
exit /b %errorlevel%
