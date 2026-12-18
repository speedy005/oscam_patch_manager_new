@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
chcp 65001 >nul
set "OSCAM_LANG=en"
for /f "delims=" %%L in ('powershell.exe -NoProfile -NonInteractive -Command "(Get-Culture).TwoLetterISOLanguageName"') do set "OSCAM_LANG=%%L"
set "OSCAM_CONFIRM=Install missing system packages?"
set "OSCAM_FAILED=Python 3.10+ and Git are required. Check the installation output."
set "OSCAM_CANCEL=Setup cancelled."
if /i "%OSCAM_LANG%"=="de" (
    set "OSCAM_CONFIRM=Fehlende Systempakete installieren?"
    set "OSCAM_FAILED=Python ab 3.10 und Git sind erforderlich. Bitte die Installationsausgabe prüfen."
    set "OSCAM_CANCEL=Einrichtung abgebrochen."
)
if /i "%OSCAM_LANG%"=="it" (
    set "OSCAM_CONFIRM=Installare i pacchetti di sistema mancanti?"
    set "OSCAM_FAILED=Sono richiesti Python 3.10 o successivo e Git. Controlla l'installazione."
    set "OSCAM_CANCEL=Configurazione annullata."
)
if /i "%OSCAM_LANG%"=="pl" (
    set "OSCAM_CONFIRM=Zainstalować brakujące pakiety systemowe?"
    set "OSCAM_FAILED=Wymagane są Python 3.10 lub nowszy oraz Git. Sprawdź instalację."
    set "OSCAM_CANCEL=Konfiguracja anulowana."
)
if /i "%OSCAM_LANG%"=="tr" (
    set "OSCAM_CONFIRM=Eksik sistem paketleri kurulsun mu?"
    set "OSCAM_FAILED=Python 3.10 veya üstü ve Git gerekir. Kurulum çıktısını denetleyin."
    set "OSCAM_CANCEL=Kurulum iptal edildi."
)
if /i "%OSCAM_LANG%"=="el" (
    set "OSCAM_CONFIRM=Εγκατάσταση των πακέτων συστήματος που λείπουν;"
    set "OSCAM_FAILED=Απαιτούνται Python 3.10 ή νεότερο και Git. Ελέγξτε την εγκατάσταση."
    set "OSCAM_CANCEL=Η εγκατάσταση ακυρώθηκε."
)
call :detect
if defined NEED_PYTHON goto install
if defined NEED_GIT goto install
goto launch

:install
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
call :detect
if defined NEED_PYTHON goto failed
if defined NEED_GIT goto failed

:launch
"%PYTHON_EXE%" first_start.py %*
set "OSCAM_EXIT=%ERRORLEVEL%"
if not "%OSCAM_EXIT%"=="0" if not "%~1"=="--check-only" pause
exit /b %OSCAM_EXIT%

:cancelled
echo %OSCAM_CANCEL%
exit /b 3

:failed
echo %OSCAM_FAILED%
if not "%~1"=="--check-only" pause
exit /b 1

:detect
set "PYTHON_EXE="
set "NEED_PYTHON="
set "NEED_GIT="
if exist ".venv\Scripts\python.exe" call :consider "%CD%\.venv\Scripts\python.exe"
if not defined PYTHON_EXE for /f "delims=" %%P in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do call :consider "%%P"
if not defined PYTHON_EXE for /f "delims=" %%P in ('where python.exe 2^>nul') do call :consider "%%P"
if not defined PYTHON_EXE for /d %%P in ("%LOCALAPPDATA%\Programs\Python\Python3*") do call :consider "%%~fP\python.exe"
if not defined PYTHON_EXE call :consider "%ProgramFiles%\Python312\python.exe"
if not defined PYTHON_EXE set "NEED_PYTHON=1"
if /i "%~1"=="--cli" exit /b 0
if /i "%~1"=="cli" exit /b 0
git --version >nul 2>nul
if not errorlevel 1 exit /b 0
if exist "%ProgramFiles%\Git\cmd\git.exe" set "PATH=%ProgramFiles%\Git\cmd;%PATH%"
if exist "%LOCALAPPDATA%\Programs\Git\cmd\git.exe" set "PATH=%LOCALAPPDATA%\Programs\Git\cmd;%PATH%"
if /i "%~1"=="--cli" exit /b 0
if /i "%~1"=="cli" exit /b 0
git --version >nul 2>nul
if not errorlevel 1 exit /b 0
set "NEED_GIT=1"
exit /b 0

:consider
if defined PYTHON_EXE exit /b 0
if not exist "%~1" exit /b 0
echo "%~1"| findstr /I /L "\WindowsApps\python.exe" >nul
if not errorlevel 1 exit /b 0
"%~1" -c "import sys,venv; sys.exit(sys.version_info < (3,10))" >nul 2>nul
if not errorlevel 1 set "PYTHON_EXE=%~1"
exit /b 0
