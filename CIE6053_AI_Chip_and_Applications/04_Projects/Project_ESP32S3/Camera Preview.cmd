@echo off
setlocal
set "project=%~dp0"
if not exist "%project%.venv\Scripts\pythonw.exe" (
    echo The project Python environment is missing. See README.md for setup.
    pause
    exit /b 1
)
start "" "%project%.venv\Scripts\pythonw.exe" "%project%pc\camera_gui.py" %*
