![OSCam Emu Patch Manager - BUILD IT. CHECK IT. SHIP IT. - Developed by speedy005](oscam-emu-patch-manager-banner.png)

EMU 803 · https://github.com/speedy005/oscam-emu-803.git

# ⚡ OSCam Emu Patch Manager 3.4.5

Check the application window and `version.txt` for the installed version. Updates preserve the local `README.md`, so its heading may show an older version.

## 3.4.5

The online patch picker also offers MOHAMED19OS/oscam-emu-patch as an external source. It shows origin, revision, EMU and SHA-256. Manual save only, with no automatic application or approval by speedy005. The picker reads the default branch anonymously. It checks Git blob identity, size, patch header, diff paths and the matching .sha256 sidecar when present. A hash does not establish trust. Downloads use a distinct external filename and never overwrite existing files. Ambiguous variants are blocked.

At Kurtaran’s suggestion, the player saves the track, position, volume and on/off state. When enabled, it resumes at the saved position after a restart or update. “Disable all application sound effects” mutes effects independently of music. Click the sound indicator in the status bar. This option is off by default and covers startup, clicks, revisions, updates, success and errors. The splash preference is preserved. Position is saved in milliseconds every two seconds and on normal exit. The track must be available and seekable. After a directory change only a unique filename in the local music library is matched.

Main menu buttons use single-line labels and consistent heights and font sizes at each scale. Music only starts automatically when explicitly enabled. Older sessions no longer overwrite the playback preference on exit. Thanks to Kurtaran for reporting the issue.

GitHub Public Mode shows OSCam and both published EMU patch revisions separately. Check status distinguishes workflow failures from pending security approvals. An unknown revision appears as “?”. If public data cannot confirm a required approval, its status remains unknown. Streamboard comes from the last main-window check, oscam-git from the current public query.

Back up settings before updating from 3.4.4 to 3.4.5 with the standard updater. Then confirm the restart.

## 3.4.4

With developer mode enabled, the GitHub Control Center checks the stored keyring token, account ID and permissions on startup and before opening. The four menus are OSCam Sync, OSCam EMU 802, OSCam EMU 803 and OSCam EMU Patch. OSCam Sync automatically checks oscam-git and logs the revision in the system console. Each menu can monitor the latest run. Mirror updates for oscam-git go through oscam-sync. Only read operations are available for oscam-emu-patch. Right-click GitHub Actions to test access.

GitHub Control Center provides private revision checks and confirmed workflow runs. The system console displays steps, links and available job logs. The separate Patch Automation button has been removed. Right-click GitHub Actions for access, rules and patch preferences. Only speedy005 with developer mode and a verified token can start the mirror, EMU 802, EMU 803 and chain check in sequence. Tracking may open a review PR. Each target requires Actions write permission. No automatic publication. Job logs follow when available.

Select individual toolchains in the multi-architecture builder and reuse verified downloads. Action colours preserve button heights. When speedy OSCam Git lags behind, the status flashes orange and shows both revisions. Once the sources match, the green status flashes in sync with the build prompt. Streamboard and GitHub are shown separately. Thanks to Kurtaran for the suggestion.

In the multi-architecture builder, choose a dedicated workspace and select Install isolated toolchains. Select architectures, optionally request download sizes and review the list before confirming. A question mark indicates missing server metadata. Sizes are before cache deductions. Extraction and compilation need extra space. Windows uses WSL.

Only ARM builds OpenSSL 3.5.10. Mipsel and SH4 include obsolete libraries (1.0.0k and 0.9.8). GigaBlue uses its own dynamic SDK with OpenSSL 3.2.6. After cancellation repeat the same selection. Complete SHA-256 verified archives remain in SDK-Cache. Partial downloads restart. Existing targets are preserved.

After release, back up settings and use the regular update from 3.4.3. Toggle the banner in scaling settings. OSCam sources, local checkout, EMU tracking and the published patch are separate observations.

## Tools in 3.4.3

Thanks to Del Piero for the four ideas from his Manager 1.8.

- In Receiver Center, open the CAM editor to check the current buffer, a local folder or receiver files. The check covers oscam.conf, oscam.server and oscam.user. Select an editor finding to jump to its line. This is a partial syntax and consistency check.
- CAM diagnostics reads status and file metadata over SSH. It performs no repairs. Check unresolved dependencies on the device.
- In Create patch or Compare patches, choose Auto-Diff. Compare the working tree against the index, the index against HEAD, or the working tree against HEAD. Explicitly select any new files. Review text changes for private content before saving or sharing the new local patch.
- Multi-Box Sync uses saved profiles and the existing init.d rollout. Configure host keys and the vault first. Select at least two separate devices and optionally a common CAM binary. Back up each original, review the startup script and compare the files. Select configuration files only from that target’s Konfiguration/Neu folder. Queue the previews, review the summary and confirm each transfer separately. Close the result dialog to proceed.
- A failure stops the queue. Earlier successful devices remain unchanged. Verify device identity and recovery on the affected receiver before continuing. Slots never switch automatically.

## Updating from 3.4.2 to 3.4.3

After release, back up your settings, profiles and archives, then use the regular update action in 3.4.2. The signed delta contains the changes since 3.4.2. If it is unavailable, the updater can use the signed full package. Stop on any verification error.

Confirm the restart. The new process waits for the old session to end. Cancel on the splash screen skips the animation and silences it immediately. The main window opens once. Check that it displays version 3.4.3.

Main menu buttons match the height of Create patch. Text, icons and spacing scale from 50% to 200%. The live console heading sits slightly higher.

## Updating and managing CAMs in 3.4.0

Once published, use the regular update button in 3.3.9. Back up the program folder and personal profile separately first. The updater verifies the signed checksums and the selected package signature. If the delta is unavailable, the full package is available. Stop on any verification error. After restarting, check the version, profiles and backups. For 3.3.8, follow the separate transition to 3.3.9 below first.

The application stores originals, replacements, startup scripts, settings, working copies and recovery data under `CAM-Verwaltung/<receiver>/<slot>/<CAM>/`. Keep the original system keyring key. Without it, encrypted settings cannot be recovered. Unassigned files stay separate. Review and confirm before importing old backups.

Keep a full receiver image and local recovery access. Verify the SSH fingerprint and active slot, back up, compare, then approve only the intended init.d service. A previously stopped service stays stopped. After a partial failure, the application checks whether rollback is safe. If disconnected or the target has changed, keep the journal and inspect files locally. Live receiver and multiboot acceptance is pending.

## Patch creation and updates

Classic creation and GitHub comparison each offer EMU 802 and 803. The target version is checked before export. The larger update window displays progress, percentage and a live log. After successful installation you can accept or decline a restart.

**Renew patch** replaces the Patch status caption in the same position. It offers the same four methods as Create patch and backs up a differing previous file before replacement. Revision status remains available.

Classic mode keeps your OSCam base. The EMU button selects the matching target for the paired repositories. The tooltip shows repository and branch. Custom sources are retained. Select a matching source first if a pinned revision or branch conflicts. GitHub comparison reads master from [oscam-git](https://github.com/speedy005/oscam-git) and [oscam-emu-new](https://github.com/speedy005/oscam-emu-new) for 802 or [oscam-emu-803](https://github.com/speedy005/oscam-emu-803) for 803. [oscam-emu-patch](https://github.com/speedy005/oscam-emu-patch) hosts existing patches. Both methods export locally and reject missing, ambiguous or mismatched EMU_VERSION. Automatic Speedy integration remains blocked.

The new update UI is available once 3.2.9 is running. Closing the log window leaves installation running.

## Receiver tools

The live check accepts OSCam status XML with a trailing CDATA log. The log is discarded. The diagnostic line shows the API path, HTTP code, media type and processing step. XML-OK means the status was parsed. Only anonymous counts can be copied. HTTP is unencrypted even with Digest. Use it only on a trusted LAN.

Open **Receiver tools** immediately before **Choose patch**. Enter the private IP and WebIF port. **Live check** shows the status on the Profiles tab. **Fetch and copy anonymized status** makes a fresh request and copies only client, reader and connection state counts on success. A failure leaves the clipboard unchanged. Right-click the main button for additional actions.

**Prefer HTTPS.** Use a trusted certificate covering the IP address. The manager never downgrades to HTTP automatically.

**HTTP-only receivers** – Open Receiver tools, select HTTP and enter the local IP and port used in your browser. Enter the username and password if required. Confirm the displayed endpoint for a single request or polling every 30 seconds. HTTP is unencrypted. Others can alter responses and read Basic passwords. Digest does not replace TLS. Use only on a trusted LAN.

The manager responds to Digest or Basic only after a challenge. Only **Save login** stores credentials in the system vault, separately by protocol, IP and port. Without a secure vault, credentials remain temporary. Check credentials for 401 and WebIF permissions for 403. Errors and changes to the profile, tab or login stop polling. Only the copy action writes sanitized counts to the clipboard. The browser handles login separately. Receiver settings remain unchanged.

In **Log privacy**, paste a log and select **Anonymize log**. **Copy preview** copies only the log counts. The raw input blocks copying and cutting. Live checks and tab changes preserve the counts. **Fetch and copy anonymized status** copies only fresh status counts. A failed request leaves the clipboard unchanged.

Receiver tools save window size and position in the user profile. Windows stores backups in `Receiver-Sicherungen` under the project directory on D:. Set `OSCAM_PROJECT_CENTER` to select another project directory on D:. Linux keeps the local backup directory. Profile changes back up previous settings locally without passwords. The cleaner quarantines old temporary receiver files after confirmation. The generator writes a new oscam.conf with random credentials and localhost access. Keep this file private. The access list does not bind the listening socket.

Click the banner to preview, save or reset a PNG. The context menu also opens the build directory and offers Style Mix. Five new palettes include Speedy005 Neon Green. The date shows the weekday. Spanish and Portuguese are available in the main language list.

Special thanks to **Delpiero** for his ideas and the new features he contributed through his mod!

Keep oscam-emu-802.patch and oscam-emu-803.patch separately in portable/output. Choose the source when several files exist. A legacy oscam-emu.patch remains selectable. Zip Patch stores only the selected file in oscam-emu.zip. Changed files are backed up and verified before replacement. Each S3 variant and NCam use their own `support/patches` directory. S4 uses `data/patches`. Both EMUs use a single active `oscam-emu.patch` per destination. Before replacement, the previous patch is backed up and verified in the same folder with UTC time, revision, EMU and the `.bak` extension. Earlier backups are retained. Resolve competing names or incompatible filters first. Missing folders are never created. Confirmed cleanup removes the three listed patch files and the ZIP, preserving backups.

Verify the signature and SHA-256 of the matching installer ZIP before extracting it into an empty folder. Run `installer.bat` on Windows or `sh installer.sh` on Linux. Keep `installer-source.zip` beside `installer.py`. The source is included. Installing Python dependencies may require internet access.

The resizable update dialog opens centered at 800 × 600 logical pixels when space permits. The changelog scrolls independently so the action buttons stay visible.

The main window starts maximized. Choose Restore to resize it freely. F11 switches between full screen and the previous window state.

The InfoScreen also shows progress, warnings and dialog results. Checks preserve the session history. Scroll up to read previous messages and return to the bottom to follow new entries. Recognized credentials are masked. Text follows the interface scale.

## Window size and scaling

Most windows can shrink to 320 × 180 logical pixels. Drag a window edge or use the Windows maximize button. The app fits the available desktop at startup and keeps your manual interface scale.

Close 3.3.8 and back up the installation including `backup/backup.zip`. Its old update button may hit Windows error 1920 in installer history or replace the previous backup. Verify the signed 3.3.9 FULL and extract it outside the installation. From that separate directory, use the existing Python runtime to preview `python main.py --cli --json update install "<installation>" --current 3.3.8 --latest 3.3.9`. Check the destination before repeating with `--confirm-token <confirmation_token>`. The signed release must already be available. After success, use your existing launcher. Back up your installation before updating.

Run `tests\windows_320.bat` from the program folder to test both resolutions at 100–200% in 25% steps using a local OPM Python runtime with PyQt6. The test simulates display sizes. Check native rendering separately.

## Earlier versions

Version 2.8.1 adds owner-only fork review and Sync fork browser shortcuts. Load workflows with an authenticated speedy005 token for speedy005/oscam-emu-new:master. Review changes and confirm synchronization on GitHub manually. Signed delta from 2.8.0; unchanged signing key.

Version 2.8.0 adds optional saved Actions settings and Windows-only secure token storage. Signed delta updates from 2.7.9 and full packages are available. Runtime repair now forces reinstall of pinned dependencies. Older-key clients still need a one-time manual installation.

Version 2.7.9 is a maintenance release for testing the signed update from 2.7.8. The signing key and features are unchanged. Older clients that still trust the former key require the one-time manual installation described below.

**Manual key transition 2.7.7 → 2.7.8** — [Update instructions](#signed-desktop-updates) · [Release notes](CHANGELOG.md) · [Deutsch](README.de.md)

Version 2.7.8 supports **Standard** patches. At that time renewal and both Speedy integrations were disabled.

🌍 **Available in 8 Languages**

🇩🇪 German · 🇬🇧 English · 🇮🇹 Italian · 🇵🇱 Polish · 🇹🇷 Turkish · 🇬🇷 Greek · 🇪🇸 Spanish · 🇵🇹 Portuguese

📦 [GitHub Repository](https://github.com/speedy005/oscam_patch_manager_new)

---

# 📖 About the Project

**OSCam Emu Patch Manager** is a Python-based desktop toolkit for managing OSCam-Emu patches and related Git workflows.

The application provides a graphical interface for supported patch, backup, configuration, and build tasks. The available functionality depends on the installed version, configuration, and external tools.

## Creating a Standard patch

1. Select the OSCam base and the OSCam-Emu target. Check the target branch and the two commits.
2. Choose **Create Patch**. The application compares the two Git trees directly, including binary changes. Identical trees produce a “No differences” message and no new patch.
3. Before saving, the application checks that the patch applies to a fresh copy of the base, reproduces the exact target tree and can be reversed.
4. Find the generated file in the directory containing the running copy of OSCam Patch Manager New. The directory must be writable. The log shows the full path.

The automatic header identifies the base and target commits. The patch author, Git author and email settings remain available. Creating a Standard patch does not activate the [Speedy add-ons](oscam_patch_addons/README.md) or publish anything.

## ✨ Features

- 🧩 Create and validate Standard Git patches with automatic headers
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

## 🌍 Multilingual Interface – 8 Languages

The OSCam Emu Patch Manager now supports eight interface languages.

| Flag | Language | Code |
|---|---|---|
| 🇩🇪 | German | DE |
| 🇬🇧 | English | EN |
| 🇮🇹 | Italian | IT |
| 🇵🇱 | Polish | PL |
| 🇹🇷 | Turkish | TR |
| 🇬🇷 | Greek | GR |
| 🇪🇸 | Spanish | ES |
| 🇵🇹 | Portuguese | PT |

### 🚀 Language Features

- 🚩 Convenient language selection with country flags
- 🔄 Immediate interface language switching
- 💾 Automatic saving of the selected language
- 🔁 Language preference restored after restarting
- 🌐 Translated interface texts, buttons, messages and tooltips
- ⚡ No manual configuration required

**One application. Eight languages. One seamless workflow.**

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
- Use the existing matching platform/Python `requirements-lock-*.txt` with `--require-hashes --only-binary=:all:`. ARM64 is assessed separately.
- System libraries for the graphical interface
- Native Git 2.40 or newer and any additional build tools required
- WSLg or another suitable graphical environment when running the GUI under WSL

On Ubuntu 22.04, check `git --version` and `apt-cache policy git`. Git 2.34.1 is too old. If APT does not offer Git 2.40 or later, put a trusted compatible native Git on PATH. The launcher checks both merge modes and does not add repositories. Qt WebEngine needs system libraries including libnspr4, libnss3, libasound2 and libxkbfile1. X11 may require additional XCB packages. The launcher asks before installing system packages.

Run `python3 main.py --cli --json doctor --strict` to test Git selection in a temporary repository. Missing or incompatible Git returns exit code 3. Without `--strict`, the inventory only reports tools found on the search path. The armv8l identifier does not qualify a host for ARM64 packages.

For a GUI installation, also run `python3 main.py --cli --json doctor --strict --gui` with the intended interpreter. It checks GUI imports and native libraries without opening a window. QtMultimedia on Ubuntu 22.04 needs libpulse0 (libpulse.so.0). Exit 3 indicates missing prerequisites. A successful check does not confirm sound output. The installer verifies the SHA256 of the entire platform lock, checks wheels with pip and tests the runtime before replacing any program files. Do not edit the locks.

For the packaged Windows installer, choose a short project directory such as `C:\OPM272`. The resolved destination must fit in 76 UTF-16 code units, including the drive and separators. This leaves room for the longest Qt files during installation and recovery. No system-wide long-path setting is needed.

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

Use the verified signed full ZIP described in [Updating](#-updating). The release installer checks a fixed source commit and tree. Avoid downloading an installer from a moving branch. Keep test copies separate from a stable installation.

### 3. Complete setup

- Use the signed full ZIP for a new installation. Verify its SHA256 checksum and Ed25519 signature before starting the installer.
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

Do not use the unpinned `requirements.txt` to create or repair a development environment. Use the signed desktop updater for an existing installation.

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

**Manual key transition 2.7.7 → 2.7.8**

Version 2.7.8 rotates the trusted Ed25519 release key. The previous installed versions cannot automatically authenticate a release signed by the new key.

- Obtain the new public key through an independently trusted publisher channel, verify the release manifest signature, full package checksum and full package signature, and perform a one-time manual installation.
- Back up the existing installation and user data before testing or replacing the installation. Subsequent releases signed with the new key can be verified by the integrated updater.
- Use the signed installer ZIP for this release. Verify its signature and SHA-256 before extraction. The installer checks the exact source commit, tree and blobs.
- Existing optional rule bundles signed with the old key may need separate reapproval and migration; do not bypass their signature checks.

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

🌍 **German · English · Italian · Polish · Turkish · Greek · Spanish · Portuguese**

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


## Optional GitHub Actions

The **GitHub Actions** button opens public mode by default: access published files and public workflow status without a token. Authorized developers can optionally dispatch their own workflows using their own token. Local builds remain unchanged. [Setup and details](GITHUB_ACTIONS.md).


## CAM / System · 3.3.1

Save a WebIf profile first. Use trusted standalone CAM services only. SSH requires a known host key and SFTP for file checks. An init.d script must reference the binary and support start and stop. FTP is clear text. Read an existing file before editing. Encrypted receiver/cam-backups require the original OS keyring. No automatic service restart.
Style Mix cycles designs. Auto Backup copies top-level PY, INI, JSON and TXT files on demand to timestamped Auto-Backup subfolders in the program directory, excluding protected names. Copies are unencrypted. System Cleaner moves TMP, BAK, layout_info.txt and snippet.txt files into quarantine under receiver/Backups_delpiero in the private profile after confirmation. Restore manually by copying back.


SSH needs its own password and a verified known_hosts entry. Discovery uses SSH and SFTP. Only select trusted dedicated scripts with one explicit absolute CAM executable. For custom paths select init.d and enter an absolute script path, then save the CAM settings. Process checks require access to /proc. Check uncertain states manually. Receiver images require individual testing.

Larger resizable system tools and config editor, themed CAM controls and login tests for FTP, FTPS, SFTP and SSH. Auto Backup now uses timestamped folders under Auto-Backup in the application directory, without recursion. Open the folder directly. Fixed visible console markup. Independent SSH password test with strict host key checks. Discover systemd units and init.d scripts, save a selected service or an absolute script path in the profile and verify the actual process state. Select existing config files. Closing offers Save, Discard or Cancel. Automatic backup and write verification without restarting the CAM. System tools → Open Emu patch folder (portable/output/). Updated the wording of add-on integration and folder upload restrictions.


## 3.3.3

Custom Build Tools: select a working directory, copy files and confirm trusted scripts with live output. Three CAM tabs, larger editor, file selection and connection diagnostics. Compare unknown SSH fingerprints independently before accepting for this session. Installation messages stay in the update window. Prevent overlapping patch buttons when switching themes or languages.
