@echo off
setlocal
cd /d "%~dp0"
set "PYLAUNCHER_ALLOW_INSTALL="

rem Probe before starting the installer. Never retry a failed installation.
where py >nul 2>nul
if errorlevel 1 goto probe_python
py -3 -c "import sys; sys.exit(not ((3,10) <= sys.version_info[:2] <= (3,15)))" >nul 2>nul
if not errorlevel 1 goto use_py

:probe_python
where python >nul 2>nul
if errorlevel 1 goto missing
python -c "import sys; sys.exit(not ((3,10) <= sys.version_info[:2] <= (3,15)))" >nul 2>nul
if not errorlevel 1 goto use_python

:missing
echo Python 3.10-3.15 is required.
echo Python 3.10-3.15 wird benoetigt.
pause
exit /b 1

:use_py
py -3 installer.py
exit /b %errorlevel%

:use_python
python installer.py
exit /b %errorlevel%
