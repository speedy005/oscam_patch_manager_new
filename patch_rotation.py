"""One verified predecessor for the local patch, shared by all exporters."""
import hashlib
import os
from pathlib import Path
import re

from build_service import MAX_PATCH_BYTES
from paths import checked_patch_path
from platform_services import FileLock, PlatformServiceError, read_regular_file_nofollow

_MESSAGES = {
    "es": "Origen del parche|Destino del ZIP|Reemplazando ZIP|Destino del parche|Sin cambios|Copia de seguridad|SHA-256 verificado|Copia anterior eliminada|Conservado|Guardado|Sin versión anterior|Error|ZIP verificado",
    "pt": "Origem do patch|Destino do ZIP|A substituir o ZIP|Destino do patch|Sem alterações|Cópia de segurança|SHA-256 verificado|Cópia anterior removida|Mantido|Guardado|Sem versão anterior|Erro|ZIP verificado",
    "de": "Patch-Quelle|ZIP-Ziel|ZIP wird ersetzt|Patch-Ziel|Unverändert|Sicherung|SHA-256 geprüft|Alte Sicherung entfernt|Beibehalten|Gespeichert|Keine Vorgängerversion|Fehler|ZIP geprüft",
    "en": "Patch source|ZIP destination|Replacing ZIP|Patch destination|Unchanged|Backup|SHA-256 verified|Old backup removed|Retained|Saved|No previous version|Error|ZIP verified",
    "it": "Patch sorgente|Destinazione ZIP|Sostituzione ZIP|Destinazione patch|Invariato|Backup|SHA-256 verificato|Vecchio backup rimosso|Conservato|Salvato|Nessuna versione precedente|Errore|ZIP verificato",
    "gr": "Πηγή patch|Προορισμός ZIP|Αντικατάσταση ZIP|Προορισμός patch|Αμετάβλητο|Αντίγραφο|Επαλήθευση SHA-256 επιτυχής|Παλιό αντίγραφο διαγράφηκε|Διατηρήθηκε|Αποθηκεύτηκε|Χωρίς προηγούμενη έκδοση|Σφάλμα|Το ZIP επαληθεύτηκε",
    "pl": "Źródło łatki|Cel ZIP|Zastępowanie ZIP|Cel łatki|Bez zmian|Kopia zapasowa|Zweryfikowano SHA-256|Usunięto starą kopię|Zachowano|Zapisano|Brak poprzedniej wersji|Błąd|Sprawdzono ZIP",
    "tr": "Yama kaynağı|ZIP hedefi|ZIP değiştiriliyor|Yama hedefi|Değişmedi|Yedek|SHA-256 doğrulandı|Eski yedek silindi|Korundu|Kaydedildi|Önceki sürüm yok|Hata|ZIP doğrulandı",
}
_KEYS = "source zip replace target same backup verified removed kept saved first error checked".split()
_NAME = re.compile(r"oscam-emu\.patch\.(auto\.)?([0-9a-f]{64})\.bak")
_ERRORS = (OSError, ValueError, PlatformServiceError)


def notice(lang, key, path):
    lang = str(lang).lower()[:2]
    labels = _MESSAGES.get("gr" if lang == "el" else lang, _MESSAGES["en"])
    return labels.split("|")[_KEYS.index(key)] + " · " + str(path)


def _read(path):
    return read_regular_file_nofollow(checked_patch_path(path), max_size=MAX_PATCH_BYTES)


def _snapshot(path):
    try:
        return _read(path)
    except FileNotFoundError:
        return None


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _legacy(data):
    # Only the two historical exporter headers qualify, never arbitrary .bak files.
    return re.match(
        rb"patch version: [0-9.]+-\d+-\d+ \([a-f0-9]{8}\)\r?\n"
        rb"patch date: \d{4}-\d\d-\d\d\r?\npatch modified by [^\n]+\n"
        rb"patch base commit: [a-f0-9]{40}\r?\npatch target commit: [a-f0-9]{40}\r?\n"
        rb"patch streamboard url: [^\n]+\npatch emu repository url: [^\n]+\n"
        rb"patch emu branch: [^\n]+\n(?:patch validated tree: [a-f0-9]{40}\r?\n)?"
        rb"\r?\ndiff --git ", data[:8192])


def _stable_metadata(info):
    # Reading an NTFS backup may itself update its last access time.
    if os.name != "nt":
        return info
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink,
            info.st_uid, info.st_gid, info.st_size, info.st_mtime_ns,
            info.st_ctime_ns, getattr(info, "st_birthtime_ns", None),
            info.st_file_attributes, info.st_reparse_tag)


def _prune(backup, digest, report):
    try:
        entries = list(backup.parent.iterdir())
    except OSError as exc:
        report("kept", backup.parent, "warning", exc)
        return
    for old in entries:
        match = _NAME.fullmatch(old.name)
        if not match or old == backup:
            continue
        try:
            before = _stable_metadata(old.lstat())
            data = _read(old)
            if (not data or _digest(data) != match[2] or
                    (not match[1] and not _legacy(data))):
                report("kept", old, "warning")
                continue
            if _digest(_read(backup)) != digest:
                report("error", backup, "error")
                return
            if (_stable_metadata(checked_patch_path(old).lstat()) != before
                    or _read(old) != data
                    or _stable_metadata(checked_patch_path(old).lstat()) != before):
                report("kept", old, "warning")
                continue
            old.unlink()
        except _ERRORS as exc:
            report("kept", old, "warning", exc)
        else:
            report("removed", old, "success")


def publish_named(directory, payload, *, lang="en", log=None, guard=None, name="oscam-emu.patch"):
    from platform_services import atomic_write_bytes
    from patch_names import check_header
    check_header(name, payload)
    target = Path(directory).absolute() / name

    def report(key, path, level="info", detail=None):
        if log:
            text = notice(lang, key, path)
            log(text if detail is None else f"{text} · {detail}", level)

    report("target", target)
    try:
        if not payload or len(payload) > MAX_PATCH_BYTES:
            raise ValueError(str(target))
        checked_patch_path(target)
        with FileLock(checked_patch_path(target.parent / ".oscam-emu.patch.lock")):
            if guard:
                guard()
            previous = _snapshot(target)
            if previous == payload:
                report("same", target)
                return target, None
            backup = None
            if previous is not None:
                digest = _digest(previous)
                backup = target.with_name(f"{target.name}.auto.{digest}.bak")
                report("backup", backup)
                if _snapshot(backup) is None:
                    atomic_write_bytes(backup, previous, overwrite=False)
                saved = _read(backup)
                if saved != previous or _digest(saved) != digest:
                    raise OSError(str(backup))
                report("verified", backup, "success", digest)
            else:
                report("first", target)
            if guard:
                guard()
            if _snapshot(target) != previous:
                raise OSError(str(target))
            atomic_write_bytes(target, payload, overwrite=previous is not None)
            if _read(target) != payload:
                raise OSError(str(target))
            report("saved", target, "success")
            if backup and name == "oscam-emu.patch":
                _prune(backup, digest, report)
            return target, backup
    except _ERRORS as exc:
        report("error", target, "error", exc)
        raise
