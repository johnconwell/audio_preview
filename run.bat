@echo off
rem Double-click this file to start Audio Preview.
rem The first run sets up everything the app needs automatically.
setlocal
cd /d "%~dp0"

call "scripts\setup_env.bat" requirements.txt
if errorlevel 1 (
    echo.
    echo Audio Preview could not be started.
    pause
    exit /b 1
)

set "PYTHONPATH=%~dp0src"
start "" ".venv\Scripts\pythonw.exe" -m audio_preview
endlocal
