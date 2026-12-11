"""Check the launch environment and repair it in a per-user project venv on consent."""

import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
import locale
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from importlib import import_module
from importlib.util import find_spec

from git_compat import MINIMUM_GIT, activate_git, apt_guide, apt_requirement_text, git_text, select_git

ROOT = Path(__file__).resolve().parent
# Leave space below the Windows 260-unit limit for nested Qt wheel entries.
WINDOWS_RUNTIME_PATH_LIMIT = 110
QT_PACKAGES = ("PyQt6", "PyQt6-Qt6", "PyQt6-WebEngine", "PyQt6-WebEngine-Qt6")
MODULES = {
    "PyQt6": ("PyQt6.QtCore", "PyQt6.QtGui", "PyQt6.QtWidgets", "PyQt6.QtSvg"),
    "PyQt6-WebEngine": ("PyQt6.QtWebEngineCore", "PyQt6.QtWebEngineWidgets"),
    "requests": ("requests",), "packaging": ("packaging",), "psutil": ("psutil",),
    "urllib3": ("urllib3",), "cryptography": ("cryptography",),
    "keyring": ("keyring",), "paramiko": ("paramiko",),
}
LANGS = ("de", "en", "it", "pl", "tr", "gr")
MESSAGES = {
    "title": ("Erststart und Abhängigkeiten", "First launch and dependencies", "Primo avvio e dipendenze", "Pierwsze uruchomienie i zależności", "İlk başlatma ve bağımlılıklar", "Πρώτη εκκίνηση και εξαρτήσεις"),
    "install": ("Fehlende Komponenten im Benutzerprofil installieren?", "Install the missing components in your user profile?", "Installare i componenti mancanti nel profilo utente?", "Zainstalować brakujące składniki w profilu użytkownika?", "Eksik bileşenler kullanıcı profilinde kurulsun mu?", "Εγκατάσταση των στοιχείων που λείπουν στο προφίλ χρήστη;"),
    "system": ("Fehlende Systempakete installieren?", "Install the missing system packages?", "Installare i pacchetti di sistema mancanti?", "Zainstalować brakujące pakiety systemowe?", "Eksik sistem paketleri kurulsun mu?", "Εγκατάσταση των πακέτων συστήματος που λείπουν;"),
    "cancel": ("Einrichtung abgebrochen.", "Setup cancelled.", "Configurazione annullata.", "Konfiguracja anulowana.", "Kurulum iptal edildi.", "Η εγκατάσταση ακυρώθηκε."),
    "unknown": ("Nicht aufgelöste Systembibliotheken", "Unresolved system libraries", "Librerie di sistema non risolte", "Brakujące biblioteki systemowe", "Çözümlenemeyen sistem kütüphaneleri", "Μη διαθέσιμες βιβλιοθήκες συστήματος"),
    "ready": ("Startumgebung geprüft.", "Launch environment verified.", "Ambiente di avvio verificato.", "Środowisko uruchomieniowe sprawdzone.", "Başlatma ortamı doğrulandı.", "Το περιβάλλον εκκίνησης ελέγχθηκε."),
    "repair": ("Fehlerhafte Python-Komponenten in der Programmlaufzeit reparieren?", "Repair the faulty Python components in the app runtime?", "Riparare i componenti Python difettosi nell’ambiente dell’app?", "Naprawić uszkodzone składniki Pythona w środowisku aplikacji?", "Uygulama ortamındaki hatalı Python bileşenleri onarılsın mı?", "Να επιδιορθωθούν τα προβληματικά στοιχεία Python στο περιβάλλον της εφαρμογής;"),
    "failed": ("Einrichtung fehlgeschlagen. Prüfausgabe beachten.", "Setup failed. See the diagnostic output.", "Configurazione non riuscita. Consulta la diagnostica.", "Konfiguracja nie powiodła się. Sprawdź diagnostykę.", "Kurulum başarısız. Tanılama çıktısına bakın.", "Η εγκατάσταση απέτυχε. Δείτε τη διάγνωση."),
    "runtime_path": ("Der Windows-Laufzeitpfad ist zu lang", "The Windows runtime path is too long", "Il percorso dell’ambiente Windows è troppo lungo", "Ścieżka środowiska Windows jest zbyt długa", "Windows çalışma ortamı yolu çok uzun", "Η διαδρομή του περιβάλλοντος Windows είναι πολύ μεγάλη"),
    "display": ("Eine grafische Sitzung oder WSLg ist erforderlich.", "A graphical session or WSLg is required.", "È richiesta una sessione grafica o WSLg.", "Wymagana jest sesja graficzna lub WSLg.", "Grafik oturumu veya WSLg gerekir.", "Απαιτείται γραφική συνεδρία ή WSLg."),
    "root": ("Qt WebEngine erfordert für die isolierte Vorschau einen normalen Benutzer.", "The isolated Qt WebEngine preview requires a regular user.", "L’anteprima isolata Qt WebEngine richiede un utente normale.", "Izolowany podgląd Qt WebEngine wymaga zwykłego użytkownika.", "Yalıtılmış Qt WebEngine önizlemesi için normal kullanıcı gerekir.", "Η απομονωμένη προεπισκόπηση Qt WebEngine απαιτεί απλό χρήστη."),
}
APT_LIBS = {
    "libxcb-cursor.so.0": "libxcb-cursor0", "libxcb-icccm.so.4": "libxcb-icccm4",
    "libxcb-image.so.0": "libxcb-image0", "libxcb-keysyms.so.1": "libxcb-keysyms1",
    "libxcb-render-util.so.0": "libxcb-render-util0", "libxcb-xinerama.so.0": "libxcb-xinerama0",
    "libxcb-randr.so.0": "libxcb-randr0", "libxcb-render.so.0": "libxcb-render0",
    "libxcb-shape.so.0": "libxcb-shape0", "libxcb-shm.so.0": "libxcb-shm0",
    "libxcb-sync.so.1": "libxcb-sync1", "libxcb-xfixes.so.0": "libxcb-xfixes0",
    "libxcb-util.so.1": "libxcb-util1", "libxcb.so.1": "libxcb1",
    "libxcb-xkb.so.1": "libxcb-xkb1", "libxkbcommon-x11.so.0": "libxkbcommon-x11-0",
    "libX11-xcb.so.1": "libx11-xcb1", "libnss3.so": "libnss3", "libnssutil3.so": "libnss3",
    "libsmime3.so": "libnss3", "libnspr4.so": "libnspr4", "libgbm.so.1": "libgbm1",
    "libatk-1.0.so.0": "libatk1.0-0", "libatk-bridge-2.0.so.0": "libatk-bridge2.0-0",
    "libasound.so.2": "libasound2", "libXcomposite.so.1": "libxcomposite1",
    "libXdamage.so.1": "libxdamage1", "libXrandr.so.2": "libxrandr2",
    "libXcursor.so.1": "libxcursor1", "libXi.so.6": "libxi6", "libXtst.so.6": "libxtst6",
    "libXss.so.1": "libxss1", "libcups.so.2": "libcups2", "libdrm.so.2": "libdrm2",
    "libGL.so.1": "libgl1", "libEGL.so.1": "libegl1", "libOpenGL.so.0": "libopengl0",
    "libfontconfig.so.1": "libfontconfig1", "libexpat.so.1": "libexpat1",
}


def language():
    try:
        lang = json.loads((ROOT / "config.json").read_text(encoding="utf-8-sig")).get("language")
    except (OSError, ValueError, AttributeError):
        lang = None
    lang = str(lang or os.environ.get("LC_ALL") or os.environ.get("LANG")
               or locale.getlocale()[0] or "en").lower()[:2]
    return "gr" if lang == "el" else lang if lang in LANGS else "en"


def t(key):
    return MESSAGES[key][LANGS.index(language())]


def confirm(key, entries):
    from webif_style_texts import text

    lang = language()
    if key == "git_help":
        question = apt_guide(lang)[0]
    else:
        question = git_text(lang, "install") if key == "git_install" else t(key)
    detail = "\n".join(entries)
    # A separate Qt process can prompt without locking DLLs to be replaced.
    visible = os.name == "nt" or os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")
    if visible and not os.environ.get("OSCAM_PREFLIGHT_CONSOLE"):
        tooltip = git_text(lang, "tooltip") if key in ("git_install", "git_help") else ""
        result = subprocess.run(
            [sys.executable, str(ROOT / "first_start.py"), "--qt-consent"],
            input=json.dumps([t("title"), question, detail, tooltip]), text=True,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        if result.returncode in (0, 3):
            return result.returncode == 0
    print(detail, flush=True)
    try:
        yes, no = text(lang, "dialog_yes"), text(lang, "dialog_no")
        answer = input(f"{question} [{yes}/{no}] ").strip().casefold()
    except EOFError:
        return False
    return answer in {"yes", "y", "ja", "j", "si", "sì", "tak", "evet", "e", "ναι", "ν"}


def qt_consent():
    from PyQt6.QtWidgets import QMessageBox
    from button_icons import install_dialog_button_icons
    from qt_application import get_application
    from webif_style_texts import text

    title, prompt, detail, *extras = json.load(sys.stdin)
    app = get_application(sys.argv[:1])
    app.setStyle("Fusion")
    install_dialog_button_icons()
    box = QMessageBox(QMessageBox.Icon.Question, title, prompt,
                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    box.setInformativeText(detail)
    if extras and extras[0]:
        from PyQt6.QtCore import Qt
        from dialog_theme import apply_dialog_theme
        from themes import DIFF_COLORS

        try:
            settings = json.loads((ROOT / "config.json").read_text(encoding="utf-8-sig"))
            palette = DIFF_COLORS.get(settings.get("color"), DIFF_COLORS["Classics"])
            scale = min(200, max(75, int(settings.get("ui_scale_percent", 100)))) / 100
        except (OSError, ValueError, TypeError, AttributeError):
            palette, scale = DIFF_COLORS["Classics"], 1.0
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setToolTip(extras[0])
        box.button(QMessageBox.StandardButton.Yes).setToolTip(extras[0])
        apply_dialog_theme(box, palette, scale)
    lang = language()
    box.button(QMessageBox.StandardButton.Yes).setText(text(lang, "dialog_yes"))
    box.button(QMessageBox.StandardButton.No).setText(text(lang, "dialog_no"))
    box.setDefaultButton(QMessageBox.StandardButton.No)
    return 0 if box.exec() == QMessageBox.StandardButton.Yes else 3


def resolved_requirements():
    specs = []
    for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        spec = line.partition("#")[0].strip()
        if spec:
            specs.append(spec)

    defaults = dict(spec.split("==", 1) for spec in specs if "==" in spec)
    if not all(name in defaults for name in QT_PACKAGES):
        return specs
    try:
        binding = version("PyQt6")
        runtime = version("PyQt6-Qt6")
    except PackageNotFoundError:
        return specs
    supported = defaults["PyQt6"].split(".")[:2]
    if (re.fullmatch(r"\d+\.\d+\.\d+", binding) is None
            or re.fullmatch(r"\d+\.\d+\.\d+", runtime) is None
            or binding.split(".")[:2] != supported or runtime.split(".")[:2] != supported):
        return specs
    # Retain the current binding and Qt patch in the supported family.
    # QtWebEngine's native libraries must match QtBase exactly.
    matched = {"PyQt6": binding, "PyQt6-Qt6": runtime,
               "PyQt6-WebEngine-Qt6": runtime}
    return [f"{name}=={matched[name]}" if (name := spec.partition("==")[0]) in matched
            else spec for spec in specs]


def missing_requirements(specs=None):
    if specs is None:
        specs = resolved_requirements()
    missing = []
    for spec in specs:
        name, _, expected = spec.partition("==")
        try:
            installed = version(name)
        except PackageNotFoundError:
            missing.append(spec)
        else:
            if expected and installed != expected:
                missing.append(spec)
    return missing


def platform_id():
    if os.name == "nt":
        return "windows"
    if os.environ.get("WSL_DISTRO_NAME") or "microsoft" in platform.release().lower():
        return "wsl"
    return "linux"


def windows_path_fits(directory):
    return len(str(directory).encode("utf-16-le")) // 2 <= WINDOWS_RUNTIME_PATH_LIMIT


def runtime_directory():
    system = platform_id()
    identity = hashlib.sha256(os.fsencode(ROOT)).hexdigest()[:16]
    if system == "windows":
        local = os.environ.get("LOCALAPPDATA")
        home = Path(local) if local else Path.home() / "AppData" / "Local"
        home = home.resolve()
        short = home / "OPM" / "r" / identity
        if not windows_path_fits(short):
            return short
        legacy = home / "OSCamPatchManager" / "runtime" / f"windows-{identity}"
        if (not python_in(short).is_file()
                and windows_path_fits(legacy) and python_in(legacy).is_file()):
            return legacy
        return short
    local = os.environ.get("XDG_DATA_HOME")
    home = Path(local) if local else Path.home() / ".local" / "share"
    return home / "OSCamPatchManager" / "runtime" / f"{system}-{identity}"


def python_in(directory):
    interpreter = directory / "Scripts" / "python.exe" if os.name == "nt" else directory / "bin" / "python"
    return interpreter


def run_system_installer(libraries):
    if not shutil.which("apt-get"):
        return False
    packages = set()
    for library in libraries:
        package = APT_LIBS.get(library)
        if not package:
            return False
        # Ubuntu 24.04/Debian 13 use time64 package names for some libraries.
        if package in {"libasound2", "libatk1.0-0", "libatk-bridge2.0-0", "libcups2"}:
            t64 = subprocess.run(["apt-cache", "show", package + "t64"], capture_output=True)
            if t64.returncode == 0:
                package += "t64"
        packages.add(package)
    if not packages or not confirm("system", sorted(packages)):
        return False
    prefix = [] if os.geteuid() == 0 else ["sudo"]
    return subprocess.run([*prefix, "apt-get", "install", "-y", *sorted(packages)]).returncode == 0


def missing_linux_libraries():
    if sys.platform != "linux" or not shutil.which("ldd"):
        return []
    import importlib.util
    qt = importlib.util.find_spec("PyQt6")
    if qt is None or qt.origin is None:
        return []
    platform_dir = Path(qt.origin).parent / "Qt6"
    targets = [platform_dir / "libexec" / "QtWebEngineProcess",
               platform_dir / "lib" / "libQt6WebEngineCore.so.6"]
    platform_name = os.environ.get("QT_QPA_PLATFORM") or (
        "wayland" if os.environ.get("WAYLAND_DISPLAY") else "xcb")
    if platform_name == "xcb":
        targets.append(platform_dir / "plugins" / "platforms" / "libqxcb.so")
    elif platform_name.startswith("wayland"):
        targets.extend((platform_dir / "plugins" / "platforms").glob("libqwayland*.so"))
    names = set()
    for target in targets:
        if target.is_file():
            result = subprocess.run(["ldd", str(target)], capture_output=True, text=True, timeout=15)
            names.update(re.findall(r"(?m)^\s*(\S+)\s+=>\s+not found\s*$", result.stdout))
    return sorted(names)


def build_runtime(directory, env=None):
    if env is not None:
        return subprocess.run(
            [sys.executable, "-I", "-B", "-m", "venv", str(directory)], env=env, cwd=ROOT
        ).returncode == 0
    if sys.platform == "linux" and (find_spec("venv") is None or find_spec("ensurepip") is None):
        package = f"python{sys.version_info.major}.{sys.version_info.minor}-venv"
        if not shutil.which("apt-get") or not confirm("system", [package]):
            return False
        prefix = [] if os.geteuid() == 0 else ["sudo"]
        if subprocess.run([*prefix, "apt-get", "install", "-y", package]).returncode:
            return False
    import venv
    venv.EnvBuilder(with_pip=True).create(directory)
    return True


def install_requirements(managed, requirements, using_managed, *, repair=False):
    executable = str(python_in(managed))
    command = [executable, "-m", "pip", "install", "--only-binary=:all:"]
    if repair:
        command.extend(("--force-reinstall", "--no-deps"))
    check = [executable, "-m", "pip", "check"]
    if os.name == "nt":
        managed.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix="p", dir=managed.parent) as temp:
            env = dict(os.environ, TMP=temp, TEMP=temp, TMPDIR=temp)
            if not using_managed and not build_runtime(managed, env=env):
                return False
            return (subprocess.run([*command, "--no-cache-dir", *requirements], cwd=ROOT, env=env).returncode == 0
                    and subprocess.run(check, cwd=ROOT, env=env).returncode == 0)
    if not using_managed and not build_runtime(managed):
        return False
    return (subprocess.run([*command, *requirements], cwd=ROOT).returncode == 0
            and subprocess.run(check, cwd=ROOT).returncode == 0)


def missing_windows_libraries():
    if os.name != "nt":
        return []
    import ctypes
    missing = []
    for library in ("vcruntime140.dll", "vcruntime140_1.dll", "msvcp140.dll"):
        try:
            ctypes.WinDLL(library)
        except OSError:
            missing.append(library)
    return missing


def install_windows_runtime(libraries):
    arch = {"amd64": "x64", "x86_64": "x64", "arm64": "arm64", "aarch64": "arm64"}.get(platform.machine().lower())
    if not arch or not shutil.which("winget") or not confirm("system", libraries):
        return False
    return subprocess.run(["winget", "install", "--id", f"Microsoft.VCRedist.2015+.{arch}",
                           "--exact", "--source", "winget"]).returncode == 0


def git_available():
    git, rejected = select_git()
    for candidate in rejected:
        print(f"[Git] {git_text(language(), 'rejected')} {candidate.path} | {candidate.version}", flush=True)
    if git is None:
        return False
    activate_git(git)
    print(f"[Git] {git.path} | {git.version}", flush=True)
    return True


def git_apt_candidate():
    tool = shutil.which("apt-cache")
    if tool is None:
        return None
    try:
        result = subprocess.run([tool, "policy", "git"], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=10,
                                env=dict(os.environ, LC_ALL="C"))
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode:
        return None
    match = re.search(r"^\s*Candidate:\s*(?:\d+:)?((\d+)\.(\d+)[^\s]*)", result.stdout, re.M)
    return (match[1], tuple(map(int, match.groups()[1:]))) if match else None


def install_git():
    apt_manager = False
    apt = None
    if os.name == "nt":
        winget = shutil.which("winget")
        command = [winget, "install", "--id", "Git.Git", "--exact", "--source", "winget"] if winget else None
    else:
        managers = (("apt-get", ["install", "-y"]), ("dnf", ["install", "-y"]),
                    ("pacman", ["-S", "--noconfirm"]), ("zypper", ["--non-interactive", "install"]))
        command = next(([tool, *options, "git"] for name, options in managers if (tool := shutil.which(name))), None)
        apt_manager = bool(command and Path(command[0]).name == "apt-get")
        if apt_manager:
            apt = git_apt_candidate()
        if command and os.geteuid() != 0:
            elevate = shutil.which("pkexec") or shutil.which("sudo")
            command = [elevate, *command] if elevate else None
    if not command and not apt_manager:
        return 1
    _, rejected = select_git()
    details = [git_text(language(), "required"),
               *(f"{candidate.path} | {candidate.version}" for candidate in rejected)]
    if apt_manager and (apt is None or apt[1] < MINIMUM_GIT):
        if apt is not None:
            details.append(apt_requirement_text(language(), apt[0]))
        details.append(apt_guide(language())[1])
        if not confirm("git_help", details):
            return 3
        print("\n".join(details), file=sys.stderr)
        return 1
    if not command:
        return 1
    if not confirm("git_install", details):
        return 3
    return subprocess.run(command).returncode


def check_module_imports(executable):
    code = """
import importlib, json, sys
failed = {}
for package, modules in json.loads(sys.argv[1]).items():
    for module in modules:
        try:
            importlib.import_module(module)
        except Exception as error:
            failed[package] = f"{module}: {error}"
            break
print(json.dumps(failed))
"""
    result = subprocess.run(
        [str(executable), "-c", code, json.dumps(MODULES)], cwd=ROOT, capture_output=True
    )
    if result.returncode != 0:
        print(result.stderr.decode("utf-8", errors="replace"), file=sys.stderr)
        return None
    try:
        # Some libraries can write informational lines during import.
        return json.loads(result.stdout.splitlines()[-1])
    except (ValueError, IndexError):
        return None


def launch_entry(entry="main"):
    try:
        return launch(sys.argv[1:], entry=entry)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"{t('failed')} {error}", file=sys.stderr)
        return 1


def launch(args, *, entry=None):
    if sys.version_info < (3, 10):
        print(t("failed"), "Python >= 3.10", file=sys.stderr)
        return 1
    original_args = list(args)
    check_only = "--check-only" in args
    args = [arg for arg in args if arg != "--check-only"]
    qa = args[:1] == ["--run-preview-qa"]
    if qa and (len(args) != 3 or not Path(args[1]).is_file() or not Path(args[2]).is_dir()):
        print(t("failed"), file=sys.stderr)
        return 1
    relaunch = ROOT / (f"{entry}.py" if entry else "first_start.py")
    managed = runtime_directory()
    if os.name == "nt" and not windows_path_fits(managed):
        print(f"{t('runtime_path')}: {managed}", file=sys.stderr)
        return 1
    executable = python_in(managed)
    using_managed = Path(sys.prefix).resolve() == managed.resolve()
    # Do not resolve the venv interpreter symlink before executing it.
    if not using_managed and executable.is_file():
        return subprocess.call([str(executable), str(relaunch), *original_args], cwd=ROOT)

    if not git_available():
        status = 1 if check_only else install_git()
        if status != 0 or not git_available():
            print(git_text(language(), "missing"), git_text(language(), "required"), file=sys.stderr)
            return 3 if status == 3 else 1
    requirements = resolved_requirements()
    missing = missing_requirements(requirements)
    if missing:
        if check_only:
            print("\n".join(missing), file=sys.stderr)
            return 1
        if not confirm("install", missing):
            print(t("cancel"))
            return 3
        if not install_requirements(managed, requirements, using_managed):
            print(t("failed"), file=sys.stderr)
            return 1
        return subprocess.call([str(executable), str(relaunch), *args], cwd=ROOT)

    if os.name == "nt":
        libraries = missing_windows_libraries()
        if libraries and not check_only and install_windows_runtime(libraries):
            libraries = missing_windows_libraries()
    else:
        libraries = missing_linux_libraries()
        if libraries and not check_only and run_system_installer(libraries):
            libraries = missing_linux_libraries()
    if libraries:
        print(f"{t('unknown')}: {', '.join(libraries)}", file=sys.stderr)
        return 1
    if hasattr(os, "geteuid") and os.geteuid() == 0 and (qa or "--elevated" not in args):
        print(t("root"), file=sys.stderr)
        return 1
    if (sys.platform == "linux" and not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY")
            and os.environ.get("QT_QPA_PLATFORM") not in {"offscreen", "minimal"}):
        print(t("display"), file=sys.stderr)
        return 1
    failed = check_module_imports(sys.executable)
    if failed is None:
        print(t("failed"), file=sys.stderr)
        return 1
    if failed:
        details = list(failed.values())
        if check_only:
            print("\n".join(details), file=sys.stderr)
            return 1
        if not confirm("repair", details):
            print(t("cancel"))
            return 3
        packages = set(failed)
        if packages.intersection(QT_PACKAGES):
            packages.update(QT_PACKAGES)
        selected = [spec for spec in requirements if spec.partition("==")[0] in packages]
        if (not selected or not install_requirements(
                managed, selected if using_managed else requirements, using_managed, repair=using_managed)):
            print(t("failed"), file=sys.stderr)
            return 1
        if check_module_imports(executable) != {}:
            print(t("failed"), file=sys.stderr)
            return 1
        return subprocess.call([str(executable), str(relaunch), *args], cwd=ROOT)
    print(t("ready"), flush=True)
    if check_only:
        return 0
    if qa:
        return subprocess.call([sys.executable, "-X", "faulthandler", *args[1:]], cwd=ROOT)
    module = entry or "main"
    sys.argv[:] = [str(ROOT / f"{module}.py"), *args]
    return import_module(module).main()


if __name__ == "__main__":
    try:
        raise SystemExit(qt_consent() if sys.argv[1:] == ["--qt-consent"] else launch(sys.argv[1:]))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"{t('failed')} {error}", file=sys.stderr)
        raise SystemExit(1) from None
