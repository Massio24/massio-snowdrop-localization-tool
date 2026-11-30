@echo off
cd /d "%~dp0"
py -3 -X utf8 massio_gui.py
if errorlevel 1 pause
