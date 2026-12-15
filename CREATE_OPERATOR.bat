@echo off
rem Create an operator account (Dashboard: start SUMO runs, acknowledge reports) on this machine.
cd /d "%~dp0"
set /p NAME=Ten dang nhap nguoi dieu hanh (chu thuong, 3-32 ky tu): 
"%~dp0.runtime\phase03c-dl\Scripts\python.exe" -m services.backend.accounts create %NAME% --role operator
pause
