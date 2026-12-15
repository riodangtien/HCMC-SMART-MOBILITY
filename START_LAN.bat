@echo off
rem Start the backend for the campus network: other machines on the same private network can open it.
rem Residents register their own accounts; create operator accounts with CREATE_OPERATOR.bat.
set HCMC_LAN=1
powershell.exe -NoProfile -File "%~dp0scripts\local_backend.ps1" -Action start %*
pause
exit /b %errorlevel%
