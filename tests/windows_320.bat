@echo off
setlocal
set "PYEXE="
if not "%~1"=="" (
  set "PYEXE=%~1"
  goto run
)
for /f "delims=" %%D in ('dir /b /ad /o-d "%LOCALAPPDATA%\OPM\r" 2^>nul ^| findstr /v /i backup') do (
  if exist "%LOCALAPPDATA%\OPM\r\%%D\Scripts\python.exe" (
    "%LOCALAPPDATA%\OPM\r\%%D\Scripts\python.exe" -B -c "from PyQt6 import QtWidgets, QtMultimedia, QtTest" >nul 2>&1
    if not errorlevel 1 (
      set "PYEXE=%LOCALAPPDATA%\OPM\r\%%D\Scripts\python.exe"
      goto run
    )
  )
)
echo Keine OPM-Laufzeit gefunden. Pfad zur python.exe als erstes Argument angeben.
exit /b 1
:run
set "PYTHONIOENCODING=utf-8"
set "LOG=%TEMP%\OPM-320-%RANDOM%.log"
echo Protokoll "%LOG%"
"%PYEXE%" -B -u "%~dp0qt_windows_320.py" >"%LOG%" 2>&1
set "RC=%ERRORLEVEL%"
type "%LOG%"
exit /b %RC%
