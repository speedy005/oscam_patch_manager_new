@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
set "PYLAUNCHER_ALLOW_INSTALL="
set "OSCAM_MODE="
if /i "%~1"=="--cli" set "OSCAM_MODE=--cli"
if /i "%~1"=="cli" set "OSCAM_MODE=--cli"
call :detect %OSCAM_MODE%
if defined NEED_PYTHON goto install
if defined NEED_GIT goto install
goto launch

:install
chcp 65001 >nul
set "OSCAM_LANG=en"
for /f "delims=" %%L in ('powershell.exe -NoProfile -NonInteractive -Command "(Get-Culture).TwoLetterISOLanguageName"') do set "OSCAM_LANG=%%L"
set "OSCAM_CONFIRM=Install missing system packages?"
set "OSCAM_FAILED=Python 3.10-3.15 and Git are required. Check the installation output."
set "OSCAM_CANCEL=Setup cancelled."
if /i "%OSCAM_LANG%"=="de" set "OSCAM_CONFIRM=Fehlende Systempakete installieren?"
if /i "%OSCAM_LANG%"=="de" set "OSCAM_FAILED=Python 3.10-3.15 und Git sind erforderlich. Bitte die Installationsausgabe prüfen."
if /i "%OSCAM_LANG%"=="de" set "OSCAM_CANCEL=Einrichtung abgebrochen."
if /i "%OSCAM_LANG%"=="it" set "OSCAM_CONFIRM=Installare i pacchetti di sistema mancanti?"
if /i "%OSCAM_LANG%"=="it" set "OSCAM_FAILED=Sono richiesti Python 3.10-3.15 e Git. Controlla l'installazione."
if /i "%OSCAM_LANG%"=="it" set "OSCAM_CANCEL=Configurazione annullata."
if /i "%OSCAM_LANG%"=="pl" set "OSCAM_CONFIRM=Zainstalować brakujące pakiety systemowe?"
if /i "%OSCAM_LANG%"=="pl" set "OSCAM_FAILED=Wymagane są Python 3.10-3.15 oraz Git. Sprawdź instalację."
if /i "%OSCAM_LANG%"=="pl" set "OSCAM_CANCEL=Konfiguracja anulowana."
if /i "%OSCAM_LANG%"=="tr" set "OSCAM_CONFIRM=Eksik sistem paketleri kurulsun mu?"
if /i "%OSCAM_LANG%"=="tr" set "OSCAM_FAILED=Python 3.10-3.15 ve Git gerekir. Kurulum çıktısını denetleyin."
if /i "%OSCAM_LANG%"=="tr" set "OSCAM_CANCEL=Kurulum iptal edildi."
if /i "%OSCAM_LANG%"=="el" set "OSCAM_CONFIRM=Εγκατάσταση των πακέτων συστήματος που λείπουν;"
if /i "%OSCAM_LANG%"=="el" set "OSCAM_FAILED=Απαιτούνται Python 3.10-3.15 και Git. Ελέγξτε την εγκατάσταση."
if /i "%OSCAM_LANG%"=="el" set "OSCAM_CANCEL=Η εγκατάσταση ακυρώθηκε."
if "%~1"=="--check-only" goto failed
where winget.exe >nul 2>nul
if errorlevel 1 goto failed
if defined NEED_PYTHON echo Python 3.12
if defined NEED_GIT echo Git
choice /C YN /N /M "%OSCAM_CONFIRM% [Y/N] "
if errorlevel 2 goto cancelled
if defined NEED_PYTHON (
    winget install --id Python.Python.3.12 --exact --source winget
    if errorlevel 1 goto failed
)
if defined NEED_GIT (
    winget install --id Git.Git --exact --source winget
    if errorlevel 1 goto failed
)
call :detect %OSCAM_MODE%
if defined NEED_PYTHON goto failed
if defined NEED_GIT goto failed

:launch
"%PYTHON_EXE%" %PY_VERSION% "%~dp0first_start.py" %*
set "OSCAM_EXIT=%ERRORLEVEL%"
if not "%OSCAM_EXIT%"=="0" if not "%~1"=="--check-only" pause
popd
exit /b %OSCAM_EXIT%

:cancelled
echo %OSCAM_CANCEL%
popd
exit /b 3

:failed
echo %OSCAM_FAILED%
if not "%~1"=="--check-only" pause
popd
exit /b 1

:detect
set "PYTHON_EXE="
set "NEED_PYTHON="
set "NEED_GIT="
set "PY_VERSION="
set "CANDIDATE=%CD%\.venv\Scripts\python.exe"
call :consider
if defined PYTHON_EXE goto git_check
py.exe -3 -I -c "import sys,venv; sys.exit(not (sys.version_info.major == 3 and sys.version_info.minor in range(10,16)))" >nul 2>nul
if not errorlevel 1 (
    set "PYTHON_EXE=py.exe"
    set "PY_VERSION=-3"
    goto git_check
)
for /f "delims=" %%P in ('where python.exe 2^>nul ^| findstr /V /I /L "\WindowsApps\python.exe"') do (
    set "CANDIDATE=%%P"
    call :consider
)
if defined PYTHON_EXE goto git_check
for %%V in (14 13 12 11 10 15) do (
    set "CANDIDATE=%LOCALAPPDATA%\Programs\Python\Python3%%V\python.exe"
    call :consider
    set "CANDIDATE=%ProgramFiles%\Python3%%V\python.exe"
    call :consider
)
:git_check
if not defined PYTHON_EXE set "NEED_PYTHON=1"
if /i "%~1"=="--cli" exit /b 0
git --version >nul 2>nul
if not errorlevel 1 exit /b 0
if exist "%ProgramFiles%\Git\cmd\git.exe" set "PATH=%ProgramFiles%\Git\cmd;%PATH%"
if exist "%LOCALAPPDATA%\Programs\Git\cmd\git.exe" set "PATH=%LOCALAPPDATA%\Programs\Git\cmd;%PATH%"
git --version >nul 2>nul
if not errorlevel 1 exit /b 0
set "NEED_GIT=1"
exit /b 0

:consider
if defined PYTHON_EXE exit /b 0
if not exist "%CANDIDATE%" exit /b 0
"%CANDIDATE%" -I -c "import sys,venv; sys.exit(not (sys.version_info.major == 3 and sys.version_info.minor in range(10,16)))" >nul 2>nul
if not errorlevel 1 set "PYTHON_EXE=%CANDIDATE%"
exit /b 0
