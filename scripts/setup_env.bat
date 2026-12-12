@echo off
rem ---------------------------------------------------------------------------
rem Prepares the private Python environment (.venv) for Audio Preview.
rem
rem Usage (from the project folder):
rem     call scripts\setup_env.bat requirements.txt [more-requirements.txt ...]
rem
rem - Finds Python 3.10+ (the "py" launcher first, then "python").
rem - Creates .venv if it does not exist yet.
rem - Installs each requirements file, and installs it again whenever the
rem   file has changed since the last install.
rem Returns errorlevel 1 if anything fails.
rem ---------------------------------------------------------------------------
setlocal

set "VENV_PY=.venv\Scripts\python.exe"
if exist "%VENV_PY%" goto install_requirements

echo First-time setup, this may take a minute...
echo.

set "PY_CMD="
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1 && set "PY_CMD=py -3"
if defined PY_CMD goto create_venv
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>&1 && set "PY_CMD=python"
if defined PY_CMD goto create_venv

echo Python 3.10 or newer was not found on this computer.
echo.
echo Please install it from https://www.python.org/downloads/
echo During installation, tick "Add Python to PATH".
echo Then double-click this file again.
goto fail

:create_venv
echo Creating the Python environment...
%PY_CMD% -m venv .venv
if errorlevel 1 goto fail
if not exist "%VENV_PY%" goto fail

:install_requirements
if "%~1"=="" goto done
set "REQ=%~1"
set "STAMP=.venv\%~n1.installed"
if exist "%STAMP%" fc /b "%REQ%" "%STAMP%" >nul 2>&1 && goto next_requirements
echo Installing packages from %REQ%...
"%VENV_PY%" -m pip install --disable-pip-version-check -r "%REQ%"
if errorlevel 1 goto fail
copy /y "%REQ%" "%STAMP%" >nul

:next_requirements
shift
goto install_requirements

:done
endlocal
exit /b 0

:fail
echo.
echo Setup failed. Check your internet connection and the messages above.
endlocal
exit /b 1
