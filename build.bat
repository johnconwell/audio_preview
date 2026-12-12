@echo off
rem Double-click this file to build a standalone copy of Audio Preview.
rem The result is the folder dist\Audio Preview, which can be copied to
rem another Windows computer and run without installing Python.
setlocal
cd /d "%~dp0"

call "scripts\setup_env.bat" requirements.txt requirements-dev.txt
if errorlevel 1 goto failed

echo.
echo Building Audio Preview, this may take a few minutes...
echo.
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "dist" (
    echo Could not remove the old dist folder.
    echo Close Audio Preview if it is running from there, then try again.
    goto failed
)

".venv\Scripts\python.exe" -m PyInstaller audio_preview.spec --noconfirm --clean
if errorlevel 1 goto failed
if not exist "dist\Audio Preview\Audio Preview.exe" goto failed

echo.
echo ===================================================================
echo  Build finished.
echo  Your app is in:  dist\Audio Preview\Audio Preview.exe
echo  To use it on another computer, copy the whole "Audio Preview"
echo  folder, not just the .exe file.
echo ===================================================================
echo.
pause
endlocal
exit /b 0

:failed
echo.
echo The build did not finish. See the messages above for details.
echo.
pause
endlocal
exit /b 1
