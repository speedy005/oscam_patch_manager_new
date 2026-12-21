@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
set "PYLAUNCHER_ALLOW_INSTALL="
set "PYTHONUTF8=1"

set "PY_VERSION="
rem Probe before starting the installer. Never retry a failed installation.
where py.exe >nul 2>nul
if errorlevel 1 goto probe_python
py.exe -3 -I -c "import sys,venv; sys.exit(not (sys.version_info.major == 3 and sys.version_info.minor in range(10,16)))" >nul 2>nul
if not errorlevel 1 goto use_py

:probe_python
where python.exe >nul 2>nul
if errorlevel 1 goto versions
python.exe -I -c "import sys,venv; sys.exit(not (sys.version_info.major == 3 and sys.version_info.minor in range(10,16)))" >nul 2>nul
if not errorlevel 1 goto use_python

:versions
for %%V in (14 13 12 11 10 15) do (
    py.exe -3.%%V -I -c "import sys,venv; sys.exit(not (sys.version_info.major == 3 and sys.version_info.minor in range(10,16)))" >nul 2>nul
    if not errorlevel 1 (
        set "PY_VERSION=-3.%%V"
        goto use_py
    )
)
:missing
echo Python 3.10-3.15 is required.
echo Python 3.10-3.15 wird benoetigt.
pause
popd
exit /b 1

:use_py
if not defined PY_VERSION set "PY_VERSION=-3"
py.exe %PY_VERSION% "%~dp0installer.py" %*
goto done

:use_python
python.exe "%~dp0installer.py" %*
:done
set "RC=%errorlevel%"
popd
exit /b %RC%
