@echo off
cd /d "%~dp0"
py -3 --version
if errorlevel 1 goto end
py -3 massio_snowdrop.py --help
:end
pause
