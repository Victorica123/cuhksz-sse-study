@echo off
setlocal
set "project=%~dp0"
if not exist "%project%.venv\Scripts\python.exe" (
    echo The project Python environment is missing.
    pause
    exit /b 1
)
"%project%.venv\Scripts\python.exe" "%project%pc\record_demo_video.py" %*
if errorlevel 1 pause
