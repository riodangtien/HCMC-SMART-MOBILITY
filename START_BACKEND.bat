@echo off
powershell.exe -NoProfile -File "%~dp0scripts\local_backend.ps1" -Action start %*
exit /b %errorlevel%
