@echo off
setlocal
set "demo=%~dp0"
if not exist "%demo%.venv\Scripts\pythonw.exe" (
    echo The Python environment is missing. See README.md for setup.
    pause
    exit /b 1
)
start "" "%demo%.venv\Scripts\pythonw.exe" "%demo%face_demo.py"
