from __future__ import annotations

import base64
import contextlib
import hashlib
import importlib
import importlib.util
import subprocess
import json
import os
import platform
import re
import shutil
import sys
import tempfile
import uuid
from pathlib import Path


class RuntimeInstallError(RuntimeError):
    pass


MODULES = {
    "PyQt6": ("PyQt6.QtCore", "PyQt6.QtGui", "PyQt6.QtWidgets", "PyQt6.QtSvg", "PyQt6.QtMultimedia"),
    "PyQt6-WebEngine": ("PyQt6.QtWebEngineCore", "PyQt6.QtWebEngineWidgets"),
    "requests": ("requests",), "packaging": ("packaging",), "psutil": ("psutil",),
    "urllib3": ("urllib3",), "cryptography": ("cryptography",),
    "keyring": ("keyring",), "paramiko": ("paramiko",),
}
APT_LIBS = {
    "libpulse.so.0": "libpulse0",
    "libxkbfile.so.1": "libxkbfile1",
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


def select_lock_name(*, os_name=None, system=None, machine=None, version=None):
    os_name = os_name or os.name
    system = (system or platform.system()).lower()
    machine = (machine or platform.machine()).lower()
    version = version or sys.version_info[:2]
    if len(version) != 2 or version[0] != 3 or not (10 <= version[1] <= 15):
        raise RuntimeInstallError(f"Unsupported Python runtime: {version}")
    py = f"py{version[0]}{version[1]}"
    if os_name == "nt" or system == "windows":
        if machine not in {"amd64", "x86_64", "x64"}:
            raise RuntimeInstallError(f"Unsupported Windows architecture: {machine}")
        target = "windows-x64"
    elif system == "linux":
        if machine in {"x86_64", "amd64"}:
            target = "linux-x64"
        elif machine in {"aarch64", "arm64"}:
            target = "linux-arm64-cli"
        else:
            raise RuntimeInstallError(f"Unsupported Linux architecture: {machine}")
    else:
        raise RuntimeInstallError(f"Unsupported platform: {system}")
    return f"requirements-lock-{py}-{target}.txt"


def _atomic_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise RuntimeInstallError("Refusing symlinked installer journal")
    fd, name = tempfile.mkstemp(prefix=".runtime-journal-", dir=path.parent)
    tmp = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(data, stream, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
        try:
            dirfd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(dirfd)
            finally:
                os.close(dirfd)
        except OSError:
            pass
    finally:
        tmp.unlink(missing_ok=True)


@contextlib.contextmanager
def _runtime_lock(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise RuntimeInstallError("Refusing symlinked installer lock")
    flags = os.O_RDWR | os.O_CREAT
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        fd = os.open(path, flags, 0o600)
    except OSError as exc:
        raise RuntimeInstallError("Cannot securely open installer lock") from exc
    with os.fdopen(fd, "r+b", buffering=0) as stream:
        if not path.is_file() or path.is_symlink():
            raise RuntimeInstallError("Unsafe installer lock file")
        if os.name != "nt":
            info = path.stat()
            if info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise RuntimeInstallError("Installer lock file is not private/user-owned")
        if os.name == "nt":
            import msvcrt
            stream.seek(0)
            if stream.read(1) == b"":
                stream.seek(0)
                stream.write(b"0")
                stream.flush()
            stream.seek(0)
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                raise RuntimeInstallError("Another installer transaction is active") from exc
            try:
                yield
            finally:
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            try:
                fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                raise RuntimeInstallError("Another installer transaction is active") from exc
            try:
                yield
            finally:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def _inside_root(root: Path, candidate: Path):
    resolved_root = root.resolve()
    resolved = candidate.resolve(strict=False)
    try:
        resolved.relative_to(resolved_root)
    except ValueError as exc:
        raise RuntimeInstallError("Installer transaction path escapes installation root") from exc
    return candidate


def _checked_private_dir(root: Path, path: Path, *, create=False):
    _inside_root(root, path)
    relative = path.relative_to(root)
    cursor = root
    for part in relative.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise RuntimeInstallError(f"Refusing symlinked installer state directory: {cursor.name}")
        if not cursor.exists() and create:
            cursor.mkdir(mode=0o700)
        if cursor.exists() and not cursor.is_dir():
            raise RuntimeInstallError(f"Installer state path is not a directory: {cursor.name}")
        if cursor.exists() and os.name != "nt":
            info = cursor.stat()
            if info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise RuntimeInstallError(f"Installer state directory is not private/user-owned: {cursor.name}")
        if not cursor.exists():
            break
    return path


# The longest relative name in the pinned Windows wheels is 120 UTF-16
# code units. Reserve it under the deepest staging/recovery directory.
WINDOWS_WHEEL_PATH_UNITS = 120
WINDOWS_INSTALL_LIMIT = (259 - len("/.installer-backups/") - 22
                         - len("/s/Lib/site-packages/") - WINDOWS_WHEEL_PATH_UNITS)
_WINDOWS_LENGTH = {
    "es": "Ruta de instalación de Windows demasiado larga. Elige una carpeta más corta",
    "pt": "Caminho de instalação do Windows demasiado longo. Escolha um destino mais curto",
    "de": "Windows-Installationspfad zu lang. Bitte einen kürzeren Zielordner wählen",
    "en": "Windows installation path too long. Choose a shorter destination",
    "it": "Percorso di installazione Windows troppo lungo. Scegli una destinazione più breve",
    "pl": "Zbyt długa ścieżka instalacji Windows. Wybierz krótszą ścieżkę",
    "tr": "Windows kurulum yolu çok uzun. Daha kısa bir hedef yol seçin",
    "gr": "Πολύ μεγάλη διαδρομή εγκατάστασης Windows. Επιλέξτε συντομότερη διαδρομή",
}


def check_install_path(root, language, *, os_name=None):
    if (os_name or os.name) == "nt":
        units = len(str(root).encode("utf-16-le")) // 2
        if units > WINDOWS_INSTALL_LIMIT:
            message = _WINDOWS_LENGTH.get(language, _WINDOWS_LENGTH["en"])
            raise RuntimeInstallError(f"{message} ({units}/{WINDOWS_INSTALL_LIMIT} UTF-16)")


def _runtime_paths(root, txid, layout):
    parent = root / ".installer-backups"
    if layout == "win-v1":
        # Encode all 128 bits. No truncated IDs or user-controlled path fields.
        key = base64.urlsafe_b64encode(bytes.fromhex(txid)).decode("ascii").rstrip("=")
        directory = parent / key
        return directory, directory / "s", directory / "o", directory / "f", directory / "a"
    if layout != "legacy":
        raise RuntimeInstallError("Unknown runtime transaction layout")
    directory = parent / txid
    return (directory, root / f".venv-stage-{txid}", directory / "previous-venv",
            directory / "failed-staging-venv", directory / "failed-active-venv")


def _recover_pending_runtime_locked(root: Path):
    """Recover an interrupted venv swap; caller holds runtime lock."""
    root = Path(root).resolve()
    state_dir = _checked_private_dir(root, root / ".installer-state")
    backup_parent = _checked_private_dir(root, root / ".installer-backups", create=False)
    journal = state_dir / "runtime-transaction.json"
    if not journal.exists():
        return False
    if journal.is_symlink() or not journal.is_file():
        raise RuntimeInstallError("Unsafe runtime recovery journal")
    try:
        data = json.loads(journal.read_text(encoding="utf-8"))
        txid = data["id"]
        phase = data["phase"]
        had_old = data["had_old"]
        if (not isinstance(txid, str) or not re.fullmatch(r"[0-9a-f]{32}", txid) or phase not in
                {"prepared", "staging", "staged", "old_moved", "new_moved", "committed"}
                or not isinstance(had_old, bool)):
            raise ValueError("invalid transaction fields")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise RuntimeInstallError("Malformed runtime recovery journal; no files changed") from exc

    venv = root / ".venv"
    backup_dir, stage, old, failed_stage, failed_active = _runtime_paths(
        root, txid, data.get("layout", "legacy"))
    for path in (venv, stage, backup_dir, old, failed_stage, failed_active):
        _inside_root(root, path)
        if path.is_symlink():
            raise RuntimeInstallError("Symlink detected in runtime transaction; recovery stopped")

    if phase == "committed":
        journal.unlink()
        return True
    if had_old and phase in {"prepared", "staging", "staged"} and not venv.exists() and not old.exists():
        raise RuntimeInstallError("Previous .venv is missing; recovery stopped without changing files")
    if had_old and phase in {"old_moved", "new_moved"} and not old.exists():
        raise RuntimeInstallError("Verified previous .venv backup is missing; recovery stopped")
    _checked_private_dir(root, backup_parent, create=True)
    _checked_private_dir(root, backup_dir, create=True)
    if stage.exists():
        failed = failed_stage
        if failed.exists():
            raise RuntimeInstallError("Recovery staging conflict; retained for inspection")
        os.replace(stage, failed)
    if had_old and old.exists():
        if venv.exists():
            failed = failed_active
            if failed.exists():
                raise RuntimeInstallError("Recovery active-venv conflict; retained for inspection")
            os.replace(venv, failed)
        os.replace(old, venv)
    elif not had_old and venv.exists() and phase in {"new_moved", "committed"}:
        failed = failed_active
        if failed.exists():
            raise RuntimeInstallError("Recovery active-venv conflict; retained for inspection")
        os.replace(venv, failed)
    _atomic_json(backup_dir / "RECOVERY.json", {"id": txid, "result": "rolled_back", "previous_runtime_restored": had_old})
    journal.unlink()
    return True


def recover_pending_runtime(root: Path):
    """Serialize crash recovery with installer/migration activity."""
    root = Path(root).resolve()
    state = _checked_private_dir(root, root / ".installer-state", create=True)
    with _runtime_lock(state / "runtime.lock"):
        return _recover_pending_runtime_locked(root)


# Pin the entire reviewed file, including all platform markers and every
# allowed wheel digest. A syntactically valid replacement hash is not trusted.
LOCK_SHA256 = {
    "requirements-lock-py310-windows-x64.txt": "2894dd75c8fd7577127788df922f9d2589acee3bce727334fe1067a32df93f63",
    "requirements-lock-py310-linux-x64.txt": "9bbf08d97404eae47e53aaa344ab9b14005aeb60cda6d320323607be7fd89719",
    "requirements-lock-py310-linux-arm64-cli.txt": "4866ff8b017609aa44a09c557f14ed05a6a34c8ade451c8ae23d8f9e2000f6eb",
    "requirements-lock-py311-windows-x64.txt": "86126020a2db615183e5158bb82d16cc2f7880564e51ef53562073d3111807ad",
    "requirements-lock-py311-linux-x64.txt": "f33516f2d551f24f942b8974244673a36774e63845cde1ba5290dca4ab022430",
    "requirements-lock-py311-linux-arm64-cli.txt": "4ebe91f743ce670e9a63e585546300a213b57f5a58c08da12c11daf4fdfa2d68",
    "requirements-lock-py312-windows-x64.txt": "d68fa5fdde95d765c747e4b55df346f58e0f9a512998e972bfe9f810bf94f075",
    "requirements-lock-py312-linux-x64.txt": "e761cab89eb15704ff8cc8d4e7f5c87062d389c701f4d3c2e001bbf48bf1c836",
    "requirements-lock-py312-linux-arm64-cli.txt": "0742a79ef84df41509fe961723ce438bf7af4d1a08669bb8dfea7785678b499b",
    "requirements-lock-py313-windows-x64.txt": "22216677c84e841129de04d31048f6bfe9091202056cc7af9e0f223b4e2ce86a",
    "requirements-lock-py313-linux-x64.txt": "0bd4f79feb2b92b092ac95ad2bf53f9d43480c13fef330dcfb166d06343c5342",
    "requirements-lock-py313-linux-arm64-cli.txt": "92a547584f121deeeeed0cbf015155bafa1f2ffd1e29ed20f45216e4d34b0da0",
    "requirements-lock-py314-windows-x64.txt": "1285b6d881df88a030cb560096414f45ec303536d70812aaab1ddf2e219ddb75",
    "requirements-lock-py314-linux-x64.txt": "34d3e2ab5c5e74e8fb40829839b9545f3d5192303dc3ac4018e916d08ac758cb",
    "requirements-lock-py314-linux-arm64-cli.txt": "a2509ad951b4745b5db38ae77ffc4b2f2a1142e0abb9a2b421dbe0125b3d1008",
    "requirements-lock-py315-windows-x64.txt": "3c4c12b8c36064e54076a96b1e646fcc602f150585f58af22feb9616f813e691",
    "requirements-lock-py315-linux-x64.txt": "1ee8cdb78d7643ff156e7a0f20f98bfea6d16846d57e84ba7773d0540539d03c",
    "requirements-lock-py315-linux-arm64-cli.txt": "f9383b6bffd587bad0d891b1f66de91c53ef1e1ce27dbc57cccaacbf157fb37d",
}


def _strict_lock_path(root: Path, *, os_name=None, system=None, machine=None, version=None):
    filename = select_lock_name(os_name=os_name, system=system, machine=machine, version=version)
    lock = _inside_root(root, root / filename)
    if lock.is_symlink() or not lock.is_file():
        raise RuntimeInstallError(f"Required hash lock is missing or unsafe: {filename}")
    if hashlib.sha256(lock.read_bytes()).hexdigest() != LOCK_SHA256[filename]:
        raise RuntimeInstallError(f"SHA256: {filename}")
    return lock


def install_locked_runtime(root: Path, system_python, run_command, *, os_name=None,
                           system=None, machine=None, version=None, phase_hook=None,
                           language="en", lock_root=None, on_verified=None):
    """Build a separate venv, validate it, then journal and swap with recoverable backup."""
    root = Path(root).resolve()
    check_install_path(root, language, os_name=os_name)
    source = Path(lock_root or root)
    def verified_lock():
        return _strict_lock_path(source, os_name=os_name, system=system, machine=machine, version=version)
    lock = verified_lock()
    profile = "cli" if lock.name.endswith("-cli.txt") else "gui"

    def probe(python):
        if not run_command(probe_command(python, profile, language), cwd=root, **command_options, timeout=120):
            raise RuntimeInstallError(diagnostic(language, "failed"))
        verified_lock()

    venv = root / ".venv"
    if venv.is_symlink() or (venv.exists() and not venv.is_dir()):
        raise RuntimeInstallError("Existing .venv is not a safe directory")
    state_dir = _checked_private_dir(root, root / ".installer-state", create=True)
    backup_parent = _checked_private_dir(root, root / ".installer-backups", create=True)
    journal = state_dir / "runtime-transaction.json"
    with _runtime_lock(state_dir / "runtime.lock"):
        _recover_pending_runtime_locked(root)
        txid = uuid.uuid4().hex
        layout = "win-v1" if (os_name or os.name) == "nt" else "legacy"
        backup_dir, stage, old, _, _ = _runtime_paths(root, txid, layout)
        backup_dir.mkdir(mode=0o700, parents=True, exist_ok=False)
        command_options = {}
        if layout == "win-v1":
            private_temp = backup_dir / "t"
            private_temp.mkdir(mode=0o700)
            local = str(private_temp)
            command_options["env"] = dict(os.environ, TEMP=local, TMP=local, TMPDIR=local,
                                          PIP_NO_CACHE_DIR="1")
        if stage.exists() or stage.is_symlink():
            raise RuntimeInstallError("Staging path already exists; transaction refused")
        data = {"id": txid, "layout": layout, "phase": "prepared", "had_old": venv.exists(), "lock": lock.name}
        _atomic_json(journal, data)
        try:
            free = shutil.disk_usage(root).free
            if free < 256 * 1024 * 1024:
                raise RuntimeInstallError("Insufficient free disk space for isolated runtime staging (need at least 256 MiB)")
            data["phase"] = "staging"
            _atomic_json(journal, data)
            if phase_hook:
                phase_hook("staging")
            if not run_command(system_python + ["-m", "venv", str(stage)], cwd=root, **command_options, timeout=180):
                raise RuntimeInstallError("Could not create separate staged .venv")
            if stage.is_symlink() or not stage.is_dir():
                raise RuntimeInstallError("Unsafe staged .venv path")
            _inside_root(root, stage)
            stage_python = (stage / "Scripts" / "python.exe") if (os_name or os.name) == "nt" else stage / "bin" / "python"
            if not stage_python.is_file():
                raise RuntimeInstallError("Staged .venv is incomplete")
            # Never pass a mutable project path to pip. Use the same private
            # pinned snapshot for both installs, and recheck before activation.
            snapshot = backup_dir / lock.name
            with snapshot.open("xb") as stream:
                stream.write(lock.read_bytes())
            def pip_lock():
                return str(_strict_lock_path(backup_dir, os_name=os_name, system=system,
                                             machine=machine, version=version))
            pip = [str(stage_python), "-m", "pip"]
            if not run_command(pip + ["install", "--require-hashes", "--only-binary=:all:", "-r", pip_lock()], cwd=root, **command_options, timeout=1800):
                raise RuntimeInstallError("Hash-locked dependency installation failed")
            if not run_command(pip + ["check"], cwd=root, **command_options, timeout=180):
                raise RuntimeInstallError("Staged .venv failed pip check")
            probe(stage_python)
            data["phase"] = "staged"
            _atomic_json(journal, data)
            if phase_hook:
                phase_hook("staged")
            verified_lock()
            if venv.exists():
                os.replace(venv, old)
                data["phase"] = "old_moved"
                _atomic_json(journal, data)
            os.replace(stage, venv)
            data["phase"] = "new_moved"
            _atomic_json(journal, data)
            if phase_hook:
                phase_hook("new_moved")
            active_python = (venv / "Scripts" / "python.exe") if (os_name or os.name) == "nt" else venv / "bin" / "python"
            # Venvs contain absolute script shebangs. Refresh at the final path, then
            # reinstall only from the same complete hash lock before accepting the swap.
            # Rebase from the separate base interpreter. On Windows, running
            # .venv\Scripts\python.exe to replace itself fails because the
            # executable is locked by the current process. The base interpreter
            # is the same runtime used to create the staged environment.
            if not run_command(system_python + ["-m", "venv", "--upgrade", str(venv)], cwd=root, **command_options, timeout=180):
                raise RuntimeInstallError("Could not rebase staged venv at its final path")
            final_pip = [str(active_python), "-m", "pip"]
            if not run_command(final_pip + ["install", "--require-hashes", "--only-binary=:all:", "--force-reinstall", "-r", pip_lock()], cwd=root, **command_options, timeout=1800):
                raise RuntimeInstallError("Final-path hash-locked dependency validation failed")
            if not run_command(final_pip + ["check"], cwd=root, **command_options, timeout=180):
                raise RuntimeInstallError("Final .venv failed pip check")
            probe(active_python)
            if on_verified is not None:
                on_verified([str(active_python)])
            data["phase"] = "committed"
            _atomic_json(journal, data)
            _atomic_json(backup_dir / "COMMITTED.json", {"id": txid, "lock": lock.name, "had_previous_venv": data["had_old"]})
            journal.unlink()
            return [str(active_python)]
        except BaseException:
            try:
                _recover_pending_runtime_locked(root)
            except Exception as recovery_error:
                raise RuntimeInstallError(f"Runtime migration failed; recovery retained at {backup_dir}: {recovery_error}")
            raise


_TEXT = {
    "es": ("Faltan componentes o no se pueden cargar", "Falló la comprobación del entorno",
           "Falta la lista de paquetes o el SHA256 no coincide", "Comprobar las bibliotecas gráficas sin abrir ventanas"),
    "pt": ("Componentes em falta ou impossíveis de carregar", "Falha na verificação do ambiente",
           "Lista de pacotes em falta ou SHA256 incorreto", "Verificar as bibliotecas gráficas sem abrir janelas"),
    "de": ("Fehlende oder nicht ladbare Komponenten", "Laufzeitprüfung fehlgeschlagen",
           "Paketliste fehlt oder SHA256 stimmt nicht", "GUI-Bibliotheken ohne Fenster prüfen"),
    "en": ("Missing or unloadable components", "Runtime check failed",
           "Package lock missing or SHA256 mismatch", "Check GUI libraries without opening a window"),
    "it": ("Componenti mancanti o non caricabili", "Verifica dell’ambiente non riuscita",
           "Elenco dei pacchetti mancante o SHA256 non corrispondente", "Verifica le librerie grafiche senza aprire finestre"),
    "pl": ("Brakujące składniki lub błąd ich ładowania", "Błąd kontroli środowiska",
           "Brak listy pakietów lub niezgodność SHA256", "Sprawdź biblioteki graficzne bez otwierania okna"),
    "tr": ("Eksik veya yüklenemeyen bileşenler", "Çalışma ortamı denetimi başarısız",
           "Paket listesi eksik veya SHA256 eşleşmiyor", "Pencere açmadan grafik arayüz kitaplıklarını denetle"),
    "gr": ("Στοιχεία που λείπουν ή δεν φορτώνονται", "Αποτυχία ελέγχου περιβάλλοντος",
           "Λείπει η λίστα πακέτων ή δεν συμφωνεί το SHA256", "Έλεγχος βιβλιοθηκών γραφικού περιβάλλοντος χωρίς παράθυρο"),
}


def diagnostic(language, key, items=()):
    text = _TEXT.get(language, _TEXT["en"])[("missing", "failed", "lock", "help").index(key)]
    if not items:
        return text
    details = ", ".join(sorted(set(items)))
    if "libpulse.so.0" in details:
        details += " (QtMultimedia / PulseAudio, Debian/Ubuntu: libpulse0)"
    return f"{text}: {details}"


def _qt_targets(base):
    plugins = base / "plugins"
    if os.name == "nt":
        return [base / "bin" / "QtWebEngineProcess.exe", plugins / "platforms" / "qwindows.dll",
                plugins / "multimedia" / "ffmpegmediaplugin.dll"]
    backend = os.environ.get("QT_QPA_PLATFORM") or (
        "wayland" if os.environ.get("WAYLAND_DISPLAY") else "xcb")
    platform_lib = "libqwayland.so" if backend.startswith("wayland") else "libqxcb.so"
    return [base / "libexec" / "QtWebEngineProcess", base / "lib" / "libQt6WebEngineCore.so.6",
            base / "lib" / "libQt6Multimedia.so.6", plugins / "multimedia" / "libffmpegmediaplugin.so",
            plugins / "platforms" / platform_lib]


def missing_linux_libraries():
    if sys.platform != "linux":
        return []
    qt = importlib.util.find_spec("PyQt6")
    if qt is None or qt.origin is None:
        return []
    ldd = shutil.which("ldd")
    if not ldd:
        return ["ldd"]
    names = set()
    for target in _qt_targets(Path(qt.origin).parent / "Qt6"):
        if not target.is_file():
            names.add(target.name)
            continue
        try:
            result = subprocess.run([ldd, str(target)], capture_output=True, timeout=15,
                                    text=True, errors="replace", env=dict(os.environ, LC_ALL="C"))
        except (OSError, subprocess.SubprocessError):
            names.add(target.name)
            continue
        output = result.stdout + "\n" + result.stderr
        missing = re.findall(r"(?m)^\s*(\S+)\s+=>\s+not found\s*$", output)
        names.update(missing)
        if result.returncode or ("not found" in output and not missing):
            names.add(target.name)
    return sorted(names)


def dependency_failures(profile):
    """Run only in the target interpreter. No QApplication, audio stream or network."""
    if profile not in ("cli", "gui"):
        raise ValueError(profile)
    errors = set()
    for package, imports in MODULES.items():
        if profile == "cli" and package.startswith("PyQt6"):
            continue
        for name in imports:
            try:
                importlib.import_module(name)
            except Exception as exc:
                errors.add(name)
                errors.update(re.findall(r"[\w.+-]+\.so(?:\.\d+)*\b", str(exc)))
    if profile == "gui":
        errors.update(missing_linux_libraries())
        errors.update(missing_windows_libraries())
        qt = importlib.util.find_spec("PyQt6")
        if qt and qt.origin:
            base = Path(qt.origin).parent / "Qt6"
            for target in _qt_targets(base):
                if not target.is_file():
                    errors.add(target.name)
                elif target.name.startswith("QtWebEngineProcess"):
                    if not os.access(target, os.X_OK):
                        errors.add(target.name)
                elif os.name == "nt":
                    import ctypes
                    try:
                        with os.add_dll_directory(str(base / "bin")):
                            ctypes.WinDLL(str(target))
                    except OSError:
                        errors.add(target.name)
    return sorted(errors)


def probe_command(python, profile, language):
    return [str(python), "-I", "-B", "-X", "utf8", str(Path(__file__).resolve()),
            "--probe", profile, language]


def gui_diagnostic(language):
    """Keep the CLI process free of Qt, even if a native library aborts."""
    try:
        result = subprocess.run(probe_command(sys.executable, "gui", language),
                                capture_output=True, encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.SubprocessError):
        return diagnostic(language, "failed")
    if result.returncode == 0 and result.stdout.strip() == "OK":
        return ""
    if result.returncode == 3 and result.stdout.startswith(diagnostic(language, "missing")):
        return result.stdout.strip()
    return diagnostic(language, "failed")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "--probe" or sys.argv[2] not in ("cli", "gui"):
        raise SystemExit(2)
    failures = dependency_failures(sys.argv[2])
    if failures:
        print(diagnostic(sys.argv[3], "missing", failures))
        raise SystemExit(3)
    print("OK")
