![OSCam Emu Patch Manager - BUILD IT. CHECK IT. SHIP IT. - Developed by speedy005](oscam-emu-patch-manager-banner.png)

# ⚡ OSCam Emu Patch Manager 2.7.4

**Build it. Check it. Ship it.**  
*Install. Manage. Patch. Publish.*

A desktop toolkit for managing the OSCam-Emu patch workflow — from creating and validating patches to applying changes locally and publishing updates to GitHub.

🌍 **Available in 6 Languages**

🇩🇪 German · 🇬🇧 English · 🇮🇹 Italian · 🇵🇱 Polish · 🇹🇷 Turkish · 🇬🇷 Greek

📦 [GitHub Repository](https://github.com/speedy005/oscam_patch_manager_new)

---

# 📖 About the Project

**OSCam Emu Patch Manager** is a Python-based desktop toolkit for managing OSCam-Emu patches and related Git workflows.

The application provides a graphical interface for supported patch, backup, configuration, and build tasks. The available functionality depends on the installed version, configuration, and external tools.

## Changes in 2.7.4

- On Windows and Linux, GitHub upload now verifies the completed r12082 patch without reapplying add-ons such as oscam-cccam-emu.patch.
- Both branches are checked separately before the joint upload. Standard stays free of Speedy additions. Speedy 802 excludes the extra TVCAS/Conax changes, while Speedy 803 retains them. The selected WebIF style is preserved.

## Changes in 2.7.3

- On Windows the application and its Git workspace or temporary clone can reside on different drives. Git must still confirm the exact repository root.
- After synchronization, checkout, pull or successful patch creation, the status compares the local commit with the verified source again. A different history still triggers a warning.
- System Monitor skips Linux loop devices and their partitions.
- When a file lock times out on Windows, the application closes the waiting handle and reports the timeout. The existing lock stays in place.
- Windows project backups now hash the original file bytes, preserving CRLF line endings and binary data when checking the preview against the archive. Migration also preserves every byte of existing ZIP files, patches and settings.
- The editor, patch checks, local copies and ZIP export use the latest generated patch in the user data folder, including after switching EMU versions or WebIF designs. The editor protects newer patches from being overwritten.

## Patch selection for r12081 and r12082

Save one variant for creation and renewal. The first run asks for a choice. The patch header records the variant, actual source, validated tree and design. Selecting a different variant affects the next build. Until a new build succeeds the editor, copies and ZIP continue to use the last published patch.

| Variant | Source and content | WebIF CSS |
| --- | --- | --- |
| Standard | Verified mirror 802. Only the necessary reader form compatibility fix after the signed merge. No Speedy extensions. | Original only |
| Speedy EMU 802 | Shared extensions without the extra TVCAS/Conax emulator. The original Conax smartcard reader remains. | Original or custom |
| Speedy EMU 803 | Shared extensions and the additional TVCAS/Conax emulator. | Original or custom |

Standard uses the pinned mirror in a temporary workspace. Speedy uses the configured source. For a version-specific branch select the matching number. Standard and the filtered Speedy 802 require verified inputs and AutoFix. A missing or invalid selected stylesheet stops creation. The original signed conflict rules remain mandatory.

Both Speedy variants include CCcam.cfg import and WebIF editing, ECM/CW logging, ECMBIN with icon, revised file diagnostics and mutex initialization even without Stream Relay.

The reviewed Speedy branches for r12081 differ only in EMU_VERSION. This affects the displayed version, log and reader serial number. No additional fixes or compatibility benefits have been established.

Nagra-Tiger code is already in the r12081 OSCam reader. Inclusion depends on the build. Cards and devices have not been tested.

## Verified transition to r12082

For r12082 both Git sources must agree. The patch manager checks the changed reader and test files, the version line and the parent before transferring the verified patch. The patch header uses the version read from the selected source. Signed rules still apply only to their original inputs. The original smartcard readers, including the Nagra-Tiger code, remain unchanged. No physical devices or older compilers were tested.

## AutoFix for OSCam r12081

Use automatic OSCam base selection for r12081. The reviewed Streamboard `master` commit is `b1a9fb7cc9f2c8e0e567f1d8bce0469846550328`. The revision number alone is ambiguous. The picker follows the first-parent history of `master` and checks pasted or saved commits against that branch before checkout. A side branch such as `l2b-skylink` requires a separate review.

| EMU source | Reviewed commit | EMU version |
|---|---|---|
| speedy005/Oscam-emu · master | `905026e497b22ea2c3639d7e84d5fe9c1ffd4a0e` | 802 or 803 with AutoFix |
| oscam-mirror/oscam-emu · master | `bcce1a42dc589f5abec2f1433cc1a771ce6131e6` | 802 or 803 with AutoFix |
| speedy005/Oscam-emu · emu-802 | `10541b818a0cff907694f9aa469992afaaf29643` | 802 |
| speedy005/Oscam-emu · emu-803 | `0cf8d1acf1bc243a21e67b8ccb09bfc344d5d139` | 803 |

The two version branches already include r12081. Their commits, parentage, recorded OSCam base and source trees must match. A failed check stops patch creation. Check the URL, branch and full commit IDs before retrying. Keep signature verification enabled.

Creating and applying a patch prepares a local source tree. The separate GitHub source upload requires confirmation and updates `emu-802` and `emu-803` together. The EMU repository’s `master` remains unchanged.

WebIF retains output escaping and the EMU settings. In Speedy builds, reader cleanup must succeed before the new reader list takes effect and ECMBIN reloads. See the [changelog](CHANGELOG.md) for details.

## ✨ Features

- 🧩 Create, validate, and apply patches
- 🔧 Choose Standard, Speedy EMU 802 or Speedy EMU 803
- 📦 Create backups and export them as ZIP archives
- 🔐 Install verified desktop updates from signed full or delta ZIPs
- ✏️ Edit patch headers and metadata
- 🖥️ PyQt6 graphical interface
- 🌐 Git and GitHub features where configured and available
- 📁 Select and persist the working directory
- ⚙️ Manage Python environments and dependencies
- 🛠️ Linux and WSL2 support for suitable build workflows
- 🔍 Check build tools and dependencies
- 🔒 Exclude supported files and directories from backups

## 🌍 Multilingual Interface – 6 Languages

The OSCam Emu Patch Manager now supports six interface languages.

| Flag | Language | Code |
|---|---|---|
| 🇩🇪 | German | DE |
| 🇬🇧 | English | EN |
| 🇮🇹 | Italian | IT |
| 🇵🇱 | Polish | PL |
| 🇹🇷 | Turkish | TR |
| 🇬🇷 | Greek | GR |

### 🚀 Language Features

- 🚩 Convenient language selection with country flags
- 🔄 Immediate interface language switching
- 💾 Automatic saving of the selected language
- 🔁 Language preference restored after restarting
- 🌐 Translated interface texts, buttons, messages and tooltips
- ⚡ No manual configuration required

**One application. Six languages. One seamless workflow.**

---

# 📋 Requirements

## Windows

- Windows 10 or Windows 11
- A supported Python version
- Git 2.40 or newer
- Internet access for installation downloads and any required GitHub operations
- Write permissions for the installation and working directories

## Linux and WSL2

- A supported Linux distribution, such as Ubuntu
- Python 3, `pip`, and `venv`
- For 2.7.4, use the matching platform/Python `requirements-lock-*.txt` with `--require-hashes --only-binary=:all:`. Native Windows and ARM64 acceptance is still in progress.
- System libraries for the graphical interface
- Native Git 2.40 or newer and any additional build tools required
- WSLg or another suitable graphical environment when running the GUI under WSL

On Ubuntu 22.04, check `git --version` and `apt-cache policy git`. Git 2.34.1 is too old. If APT does not offer Git 2.40 or later, put a trusted compatible native Git on PATH. The launcher checks both merge modes and does not add repositories. Qt WebEngine needs system libraries including libnspr4, libnss3, libasound2 and libxkbfile1. X11 may require additional XCB packages. The launcher asks before installing system packages.

Run `python3 main.py --cli --json doctor --strict` to test Git selection in a temporary repository. Missing or incompatible Git returns exit code 3. Without `--strict`, the inventory only reports tools found on the search path. The armv8l identifier does not qualify a host for ARM64 packages.

For a GUI installation, also run `python3 main.py --cli --json doctor --strict --gui` with the intended interpreter. It checks GUI imports and native libraries without opening a window. QtMultimedia on Ubuntu 22.04 needs libpulse0 (libpulse.so.0). Exit 3 indicates missing prerequisites. A successful check does not confirm sound output. The installer verifies the SHA256 of the entire platform lock, checks wheels with pip and tests the runtime before replacing any program files. Do not edit the locks.

For the packaged Windows installer, choose a short project directory such as `C:\OPM273`. The resolved destination must fit in 76 UTF-16 code units, including the drive and separators. This leaves room for the longest Qt files during installation and recovery. No system-wide long-path setting is needed.

OSCam-Emu builds may require additional libraries, headers, compilers, or a project-specific SDK.

**Download Python:** https://www.python.org/downloads/

> **Important:** Windows Python and Python inside WSL2 are separate installations. Python packages installed on Windows are not automatically available to Linux applications.

---

# 🚀 Installation

## 🪟 Windows 10 / Windows 11

### 1. Check Python

Open Command Prompt (`Win + R` → `cmd`) and run:

```bat
py -3 --version
```

If the command is not recognized, install Python from the official website and check your PATH configuration.

### 2. Choose the installation source

Use the verified signed full ZIP described in [Updating](#-updating). The 2.7.4 installer checks a fixed source commit and tree. Avoid downloading an installer from a moving branch. Keep test copies separate from a stable installation.

### 3. Complete setup

- For a stable installation, use only the signed release ZIP and verify its published SHA256 and Ed25519 signature. For 2.7.4, use the platform/Python hash lock in a separate test directory; native platform acceptance is incomplete.
- Choose the desired installation directory.
- Review overwrite prompts carefully.
- Back up existing configuration and local changes.
- Check the output for missing dependencies.

### 4. Launch the application

Navigate to the actual installation directory.

First, check which startup files are available:

```bat
dir *.bat
dir *.py
```

Run the startup script intended for your version. If `start_windows.bat` exists:

```bat
start_windows.bat
```

Use Python 3.10–3.15 x64. Keep the Windows batch files in CRLF format. You can run `"D:\oscam2\start_windows.bat" --check-only` from another directory. The launcher passes arguments through and Python reads requirements.txt next to first_start.py. The installer accepts a quoted destination path.

---

## 🐧 Linux: Ubuntu, Debian, and Linux Mint

### 1. Install system packages

```bash
sudo apt update
sudo apt install -y \
    python3 \
    python3-venv \
    python3-pip \
    python3-dev \
    build-essential \
    git \
    curl \
    ca-certificates \
    dos2unix \
    libpulse0
```

For build workflows that use Meson and Ninja:

```bash
sudo apt install -y meson ninja-build gettext
```

These packages provide a basic Python environment, compiler tools, and selected system libraries. They do not replace a project-specific SDK installation.

### 2. Open the project directory

Navigate to the directory containing the project.

Example using a generic path:

```bash
cd "/path/to/project"
```

Check the contents:

```bash
pwd
ls -la
```

Replace the example path with your actual installation location.

### 3. Set up the Python environment

Create the virtual environment if it does not already exist:

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install a fresh development environment only from the lock matching your actual Python version and platform. Example for CPython 3.14 on Linux x64:

```bash
python -m pip install --require-hashes --only-binary=:all: -r requirements-lock-py314-linux-x64.txt
```

Do not use the unpinned `requirements.txt` to create or repair a 2.7.4 development environment. Use the signed desktop updater for an existing installation.

### 4. Launch the application

Check that the entry point exists:

```bash
ls -l main.py
```

If the file exists and the dependencies are installed:

```bash
python main.py
```

Activate the virtual environment again in every new terminal session.

---

## 🐧 Windows with WSL2 and Ubuntu

WSL2 provides a Linux environment on Windows. Linux build tools and Python dependencies must be installed inside the WSL distribution actually being used.

### 1. Check WSL

Open PowerShell on Windows:

```powershell
wsl --status
wsl --list --verbose
```

If Ubuntu is not installed, installation can be started from an elevated PowerShell session:

```powershell
wsl --install -d Ubuntu
```

Complete the Windows setup process if necessary.

### 2. Open Ubuntu

Open Ubuntu from the Windows Start menu or launch it from PowerShell:

```powershell
wsl -d Ubuntu
```

Run all subsequent Linux commands inside the Ubuntu terminal.

### 3. Install WSL dependencies

```bash
sudo apt update
sudo apt install -y \
    python3 \
    python3-venv \
    python3-pip \
    python3-dev \
    build-essential \
    git \
    curl \
    ca-certificates \
    dos2unix \
    libpulse0
```

For additional build workflows:

```bash
sudo apt install -y meson ninja-build gettext
```

**Why `libpulse0`?**

This package provides the runtime library `libpulse.so.0`, which may be needed by GUI or audio components. Install additional libraries according to the actual error messages.

If `sudo` requests a password, use the password for your Ubuntu Linux user. No characters are displayed while typing. This is normal. The Ubuntu password is not automatically your Windows password.

### 4. Choose the project directory

Navigate to the directory where the project is actually stored.

For a Windows drive, WSL commonly provides access through `/mnt/<drive>/...`. Example:

```bash
cd "/mnt/<drive>/path/to/project"
```

Replace the example path with your actual location.

Alternatively, store the project in the WSL Linux filesystem.

Verify the directory:

```bash
pwd
ls -la
```

### 5. Set up Python

If the virtual environment does not exist:

```bash
python3 -m venv .venv
```

Activate it and upgrade `pip`:

```bash
source .venv/bin/activate
python -m pip install --upgrade pip
```

For a fresh CPython 3.14 Linux x64 development environment, install from the matching SHA256 lock:

```bash
python -m pip install --require-hashes --only-binary=:all: -r requirements-lock-py314-linux-x64.txt
```

Choose the lock for the Python version and platform actually running. Do not install/update a development copy from unpinned `requirements.txt`.

### 6. Launch the graphical interface

WSLg can provide Linux GUI support under Windows 11 and supported Windows 10 configurations.

Check that the entry point exists:

```bash
ls -l main.py
```

Launch the application with the virtual environment activated:

```bash
python main.py
```

If `No module named PyQt6` appears, Python dependencies are missing from the active environment.

If `libpulse.so.0` is missing, install:

```bash
sudo apt install -y libpulse0
```

If no window appears, check the WSL version, graphical support, and complete error message.

### 7. Prepare OSCam-Emu builds

Build requirements depend on the script and SDK being used.

If a build script named `s3` exists, check it first:

```bash
file ./s3
head -n 1 ./s3
bash -n ./s3
```

If the file uses Windows line endings (`CRLF`), correct it with:

```bash
dos2unix ./s3
```

Other shell scripts can be checked individually. Convert only files that need correction.

If the syntax check succeeds, follow the script's own documentation. For example, it may provide a menu command:

```bash
chmod +x ./s3
./s3 menu
```

Use this command only if the script and menu mode exist in the version being used.

> **OpenPLi/OpenEmbedded SDK:** Standard Ubuntu packages do not replace a complete cross-compilation SDK. Depending on the target platform, a cross-compiler, SDK environment variables, libraries, headers, and other dependencies may be required.

---

# 🧰 Windows Batch Files and Linux Shell Scripts

Windows batch files (`.bat` and `.cmd`) and Linux shell scripts (`.sh`) are different script formats.

## On Windows

Check for batch files in the project directory:

```bat
dir *.bat
dir *.cmd
```

Run only a startup script that exists in the version being used and is intended for Windows.

## On Linux and WSL2

Search for shell scripts:

```bash
find . -maxdepth 3 -type f -name "*.sh" -not -path "./.git/*"
```

A shell script can be started with:

```bash
bash ./script.sh
```

To make it executable:

```bash
chmod +x ./script.sh
./script.sh
```

Replace `script.sh` with the actual filename.

A `.bat` file is not a native Linux startup script. Under WSL, use the intended Python entry point or an existing shell script. Windows programs can be launched separately when the WSL configuration supports it.

---

# 🔧 Fixing CRLF Line Endings

Windows commonly uses `CRLF` line endings, while Linux shell scripts normally use `LF`.

Typical errors include:

```text
/bin/bash^M: bad interpreter: No such file or directory
```

```text
$'\r': command not found
```

Check the affected script:

```bash
file ./script.sh
```

Convert it if necessary:

```bash
dos2unix ./script.sh
```

Check other files individually if they are sourced by shell scripts.

**Important:** Do not run `dos2unix` indiscriminately on ZIP files, images, binary files, or compiled files.

---

# 📦 Additional OSCam Build Dependencies

Depending on the build script, additional development libraries may be required. Examples of possible packages include:

```bash
sudo apt install -y \
    autoconf \
    automake \
    autoconf-archive \
    libtool-bin \
    pkg-config \
    jq \
    bzip2 \
    libssl-dev \
    libpcsclite-dev \
    libccid \
    libusb-1.0-0-dev
```

These packages are **not required for every build**. Install only the packages required by the specific build script or SDK.

If a package is missing, check its availability:

```bash
sudo apt update
apt-cache policy libusb-1.0-0-dev
```

---

# 🛠️ Troubleshooting

| Problem | Possible solution |
|---|---|
| `py` is not recognized on Windows | Install Python and check PATH. |
| `python3` is missing | Install Python using the Linux package manager. |
| `python` is not found in a new terminal | Activate the virtual environment with `source .venv/bin/activate`. |
| `venv` is missing | Run `sudo apt install -y python3-venv`. |
| `No module named PyQt6` | Install dependencies in the active virtual environment. |
| `libpulse.so.0` is missing | Run `sudo apt install -y libpulse0`. |
| `curl: command not found` | Run `sudo apt install -y curl`. |
| `git: command not found` | Run `sudo apt install -y git`. |
| `meson: command not found` | Run `sudo apt install -y meson`. |
| `ninja: command not found` | Run `sudo apt install -y ninja-build`. |
| `/bin/bash^M: bad interpreter` | Correct the affected shell script with `dos2unix`. |
| `Permission denied` | Check the path, file permissions, and startup command. |
| A `.bat` file does not start under Linux | Use the intended WSL or Linux startup method. |
| Build tools or headers are missing | Check the build script, SDK documentation, and error message. |
| GUI does not open | Check WSLg, GUI dependencies, the virtual environment, and the error message. |
| Installation fails | Check Python version, network access, write permissions, and the complete error message. |

---

# 🔄 Updating

## Signed desktop updates

For 2.7.3 → 2.7.4 the delta is specific to 2.7.3. Use only published, signed packages. Local test archives cannot be installed by the signed updater.

The updater introduced in Patch Manager 2.3.8 reads the available version from `master/version.txt` and downloads the matching assets from the corresponding GitHub Release. It checks the signature of `SHA256SUMS`, the ZIP checksum and the ZIP signature against the pinned Ed25519 public key before replacing files.

The updater uses a delta ZIP built for the installed version when it is compatible and available. Otherwise it uses the signed full ZIP. An integrity or signature failure stops the update. Signed deletion lists apply to the specified base version and remove only eligible files that still match their recorded checksums. If installation fails, rollback restores the replaced and removed files.

## First upgrade from 2.3.7 or earlier

The older updater downloads the source archive from `master` without verifying a release signature. For the first upgrade to the signed updater, use the published full ZIP when the signed assets are available on [GitHub Releases](https://github.com/speedy005/oscam_patch_manager_new/releases).

1. Back up your existing installation, configuration and patches.
2. Obtain the release public key through a trusted channel and verify its fingerprint independently of the ZIP download.
3. Verify the signature of `SHA256SUMS`, compare the full ZIP with its listed SHA256 checksum, and verify the full ZIP's Ed25519 signature. Stop if any check fails.
4. Extract the verified full ZIP into a separate directory. Verify the SHA256 and Ed25519 signature before starting it. Keep the previous installation and its user data until the new installation has been checked.

---

# 🔒 Security

- Review source code before running it.
- Back up files before patching and updating.
- Review changes with `git diff` before committing.
- Never publish GitHub tokens or credentials.
- Run cleanup operations only in verified directories.
- Obtain installation scripts only from trusted sources.
- Check whether local changes must be preserved before overwriting.
- Handle symbolic links and external directories carefully when creating backups.

---

# 🤝 Contributing

Bug reports, reproducible test cases, and pull requests are welcome.

When reporting an issue, include:

- Steps to reproduce
- Operating system and WSL version, if applicable
- Python version
- SDK or build profile
- Relevant error messages and build logs
- Affected scripts and their line endings, where relevant

Remove credentials, tokens, and other confidential information before sharing.

---

# ⚠️ Disclaimer

This project is provided without warranties. Compatibility and functionality depend on the operating system, source code, SDK, firmware, and configuration.

Back up important files before modifying an existing installation. Successful compilation does not guarantee that the resulting binary will run on every target device.

---

# 📦 Project Links

- [GitHub Repository](https://github.com/speedy005/oscam_patch_manager_new)
- [Download Python](https://www.python.org/downloads/)

---

**Made for a smoother OSCam-Emu patch workflow.** ⚡

**Built with Python 3 · PyQt6 · Git · GitHub**

🌍 **German · English · Italian · Polish · Turkish · Greek**

## WebIF-Live-Vorschau · WebIF live preview

Die Vorschau benötigt die aufeinander abgestimmten PyQt6- und Qt-WebEngine-Pakete aus `requirements.txt`. Den regulären Launcher verwenden, damit die Abhängigkeiten in der privaten Benutzer-Runtime bereitgestellt werden. Danach die Anwendung neu öffnen. Unter Linux läuft die Vorschau als normaler Benutzer.

The preview requires the matched PyQt6 and Qt WebEngine packages in `requirements.txt`. Use the regular launcher to provision these dependencies into the private per-user runtime, then reopen the application. On Linux, run the preview as a regular user.

```powershell
# Dependencies are provisioned by start_windows.bat into the per-user runtime.
```

```bash
# Dependencies are provisioned by start_linux.sh/start_wsl.sh into the per-user runtime.
```

## Erststart und Updates · First launch and updates

Über `start_windows.bat`, `start_linux.sh` oder `start_wsl.sh` starten. Diese Startwege prüfen zuerst Python ab 3.10, Git und die zur Anwendung passenden Abhängigkeiten. Unter Windows können WinGet, unter Ubuntu/Debian APT und unter Fedora DNF fehlende Basispakete nach Bestätigung installieren. Python-Pakete werden bei Bedarf in einer separaten Benutzerumgebung installiert. WSL2 benötigt eine grafische Sitzung über WSLg oder einen eingerichteten Displayserver.

Launch with `start_windows.bat`, `start_linux.sh`, or `start_wsl.sh`. These launchers check Python 3.10 or later, Git, and the application's dependencies. With your confirmation, WinGet on Windows, APT on Ubuntu/Debian, or DNF on Fedora can install missing base packages. Python dependencies are installed in an isolated user environment when needed. WSL2 requires a graphical session through WSLg or a configured display server.


## Headless CLI · Headless-Befehlszeile

Die CLI benötigt keine Qt-/WebEngine-Pakete und legt beim Aufruf von `--help`, `version` oder `doctor` keine Benutzerdatenordner an. Unter Linux/WSL kann sie direkt mit Python oder über den regulären Launcher gestartet werden:

```bash
python3 main.py --cli --help
python3 main.py --cli --json doctor
python3 main.py --cli config show
python3 main.py --cli sources status /path/to/checkout
python3 main.py --cli patch inspect /path/to/oscam-emu.patch
python3 main.py --cli backup list
```

Die ersten CLI-Kommandos sind absichtlich lesend. Konfigurationsschlüssel mit Credential-/Token-Namen werden redigiert. Änderungen an Patch, Quellen, Sicherungen oder Releases werden erst mit den gleichwertigen Freigabe- und Sicherheitsverträgen ergänzt.

The CLI does not require Qt/WebEngine and does not create user-data directories for `--help`, `version`, or `doctor`. It can run directly through Python or the regular launcher. Initial CLI commands are read-only; credential-like configuration keys are redacted. Mutating patch, source, backup, or release commands will be added only with the equivalent approval and security contracts.
