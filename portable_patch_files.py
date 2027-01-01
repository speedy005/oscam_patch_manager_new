"""Portable patch I/O shared by the GUI actions and offline regression tests."""
import hashlib
import io
import os
import re
import sys
import zipfile

from pathlib import Path
from patch_names import active, check_header, destination as target_path
from build_service import MAX_PATCH_BYTES
from patch_gitlinks import source_patch
from paths import APP_PATHS, checked_patch_path, patch_outputs, patch_target_directory
from platform_services import atomic_write_bytes, read_regular_file_nofollow


def _read(path):
    return read_regular_file_nofollow(checked_patch_path(path), max_size=MAX_PATCH_BYTES)


def _previous(path):
    try:
        return _read(path)
    except FileNotFoundError:
        return None


def selected_patch(source, owner):
    data = _read(source)
    check_header(Path(source).name, data)
    header = data.split(b"\ndiff --git ", 1)[0].decode("utf-8", "replace")
    for field, attr in (("base", "selected_streamboard_commit"), ("target", "selected_emu_commit")):
        selected = getattr(owner, attr, None)
        if selected:
            commits = re.findall(rf"(?im)^patch {field} commit:[ \t]*([a-f0-9]{{40}})[ \t]*\r?$", header)
            if [c.lower() for c in commits] != [selected.lower()]:
                raise ValueError(f"{source} – patch {field} commit ≠ {selected}")
    return data


def _variant(data):
    from patch_names import published_patch_version
    version, emu = published_patch_version(data)
    if not version:
        return None
    return int(version.split('-')[-2]), emu


def _label(data):
    variant = _variant(data)
    return 'r%d_EMU%d' % variant if variant else 'r-unknown_EMU-unknown'


def _confirm(owner, destination, old, new):
    if owner is None:
        return False
    from PyQt6.QtCore import QThread, Qt
    from PyQt6.QtWidgets import QApplication, QMessageBox, QWidget
    app = QApplication.instance()
    if not app or not isinstance(owner, QWidget) or app.thread() != QThread.currentThread():
        return False
    prompts = dict(de='Patch nach Sicherung ersetzen?', en='Back up and replace patch?',
                   it='Salvare e sostituire la patch?', pl='Utworzyć kopię i zastąpić łatkę?',
                   tr='Yama yedeklenip değiştirilsin mi?', gr='Αντίγραφο και αντικατάσταση ενημέρωσης;',
                   es='¿Guardar una copia y sustituir el parche?', pt='Guardar cópia e substituir o patch?')
    box = QMessageBox(owner)
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setText(prompts.get(getattr(owner,'LANG','en'),prompts['en']))
    box.setInformativeText(f"{destination}\n{old} → {new}")
    box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    box.setDefaultButton(QMessageBox.StandardButton.No)
    return box.exec() == QMessageBox.StandardButton.Yes


def _preserve(destination, previous):
    from datetime import datetime, timezone
    stamp = datetime.now(timezone.utc).strftime('%Y-%m-%d_%H%M%SZ')
    stem = f'oscam-emu_{stamp}_{_label(previous)}'
    for number in range(10000):
        suffix = f'_{number}' if number else ''
        saved = checked_patch_path(destination.with_name(stem + suffix + '.bak'))
        try:
            atomic_write_bytes(saved, previous, overwrite=False)
        except FileExistsError:
            continue
        if hashlib.sha256(_read(saved)).digest() != hashlib.sha256(previous).digest():
            raise OSError(str(saved))
        return saved
    raise FileExistsError(stem)


def _copy_folder(config, target, profile):
    if target not in ('s3','s3-speedy','s3_gorgone'):
        return patch_target_directory(config,target,profile)
    repo = str(config.get('s3_repository_name','')).casefold()
    speedy = target == 's3-speedy' or target == 's3' and ('speedy' in repo or 'speeddy' in repo)
    key = 's3_speedy' if speedy else 's3_gorgone'
    other = 's3_gorgone' if speedy else 's3_speedy'
    selected = 's3-speedy' if speedy else 's3_gorgone'
    specific = [k for k in (key+'_custom_path',key+'_patch_path') if config.get(k)]
    shared = [k for k in ('s3_custom_path','s3_patch_path','old_patch_dir') if config.get(k)]
    def locate(k):
        value = Path(os.path.expandvars(config[k])).expanduser()
        if not value.is_absolute():
            value = profile.install_dir / value
        if speedy and k.endswith('_custom_path') and (value/'s3_speedy005/support/patches').is_dir():
            if (value/'support/patches').is_dir():
                raise ValueError(str(value))
            value = value/'s3_speedy005'
        return patch_target_directory({k:str(value)}, selected, profile)
    paths = [locate(k) for k in (specific or shared)]
    if not paths or any(p != paths[0] for p in paths):
        raise ValueError(f"{repo} / {paths}")
    folder = paths[0]
    parts = {part.casefold() for part in folder.parts}
    if (not speedy and 's3_speedy005' in parts or speedy and 's3_gorgone' in parts
            or 's3_ncam_bonecrew' in parts or 's4' in parts
            or speedy and folder.parent.parent.name.casefold() == 's3' and not specific):
        raise ValueError(f"{repo} / {folder}")
    for suffix in ('_patch_path','_custom_path'):
        value = config.get(other+suffix)
        if value:
            other_path = Path(value).expanduser()
            if not other_path.is_absolute():
                other_path = profile.install_dir / other_path
            if suffix == '_custom_path':
                other_path /= 'support/patches'
            if other_path.is_dir() and other_path.samefile(folder):
                raise ValueError(str(folder))
    return folder


def _check_filter(config,target,folder):
    """Reject filters that miss the active patch or would include backup files."""
    from fnmatch import fnmatchcase
    keys = [target.replace('-','_')]
    if target=='s3':
        repo=str(config.get('s3_repository_name','')).lower()
        keys.append('s3_speedy' if 'speedy' in repo or 'speeddy' in repo else 's3_gorgone')
    elif target in ('s3-speedy','s3_gorgone'):
        keys.append('s3')
    for key in keys:
        value=config.get(key+'_patch_filter')
        if value is None:
            continue
        masks=value.split() if isinstance(value,str) else []
        # S3 and NCam append the extension to a shell filter stem.
        if target!='s4':
            masks=[mask+'.patch' if '.' not in mask else mask for mask in masks]
        if (not masks or any(not mask.endswith('.patch') for mask in masks)
                or not any(fnmatchcase('oscam-emu.patch',mask) for mask in masks)):
            raise ValueError(f"{folder} / oscam-emu.patch / {key}_patch_filter")


def copy_patch(config, target, profile=APP_PATHS, *, backup=True, owner=None, confirm=None):
    """The legacy backup argument cannot disable preservation of an existing patch."""
    from paths import normalize_target
    from platform_services import FileLock
    target = normalize_target(target)
    source = active(profile, owner)
    original = selected_patch(source, owner)
    if not original or not _variant(original):
        raise ValueError(str(source))
    payload, skipped = source_patch(original) if target in ('ncam','s4') else (original,0)
    folder = _copy_folder(config, target, profile)
    _check_filter(config,target,folder)
    checked_patch_path(folder / source.name)
    destination = checked_patch_path(target_path(folder, source.name))
    if source.parent == folder or source.parent.samefile(folder):
        raise ValueError(str(folder))
    previous = _previous(destination)
    if previous == payload:
        return destination, None, skipped
    old, new = _variant(previous) if previous is not None else None, _variant(payload)
    requires_review = previous is not None and (not old or old[1] != new[1] or old[0] >= new[0])
    if owner is not None and not requires_review and 'PyQt6.QtWidgets' in sys.modules:
        # Keep unattended callers Qt-free. The GUI always previews the final path.
        from PyQt6.QtWidgets import QWidget
        requires_review = isinstance(owner, QWidget)
    if requires_review:
        review = confirm or (lambda *args: _confirm(owner,*args))
        if not review(destination, _label(previous) if previous is not None else '∅', _label(payload)):
            raise PermissionError(str(destination))
    with FileLock(checked_patch_path(folder / '.oscam-emu.patch.lock'),timeout=0):
        def verify():
            _check_filter(config,target,folder)
            if (_copy_folder(config,target,profile) != folder
                    or target_path(folder,source.name) != destination
                    or active(profile,owner) != source or selected_patch(source,owner) != original
                    or _previous(destination) != previous):
                raise OSError(str(destination))
        verify()
        saved = _preserve(destination, previous) if previous is not None else None
        verify()
        atomic_write_bytes(destination, payload, overwrite=previous is not None)
        if _read(destination) != payload:
            raise OSError(str(destination))
    return destination, saved, skipped


def zip_patch_file(profile=APP_PATHS, *, owner=None):
    source, target = active(profile, owner), profile.patch_zip
    data = selected_patch(source, owner)
    if not data:
        raise ValueError(str(source))
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as output:
        output.writestr(source.name, data)
    with zipfile.ZipFile(archive) as check:
        if check.namelist() != [source.name] or check.read(source.name) != data:
            raise OSError(str(target))
    if _read(source) != data:
        raise OSError(str(source))
    raw = archive.getvalue()
    previous = _previous(target)
    if previous is not None and previous != raw:
        saved = target.with_name(target.name + "." + hashlib.sha256(previous).hexdigest() + ".bak")
        if _previous(saved) is None:
            atomic_write_bytes(saved, previous, overwrite=False)
        if _read(saved) != previous:
            raise OSError(str(saved))
    if _previous(target) != previous:
        raise OSError(str(target))
    atomic_write_bytes(checked_patch_path(target), raw, overwrite=previous is not None)
    if read_regular_file_nofollow(checked_patch_path(target), max_size=len(raw)) != raw:
        raise OSError(str(target))
    return target


def remove_output(path, profile=APP_PATHS):
    """Only the two canonical outputs are eligible. No directory recursion."""
    if path not in patch_outputs(profile):
        raise PermissionError(str(path))
    checked_patch_path(path)
    original = path.lstat()
    if os.name == "posix" and os.unlink in os.supports_dir_fd:
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        fd = os.open(profile.install_dir, flags)
        try:
            for part in profile.output_dir.relative_to(profile.install_dir).parts:
                child = os.open(part, flags, dir_fd=fd)
                os.close(fd)
                fd = child
            current = os.stat(path.name, dir_fd=fd, follow_symlinks=False)
            if not os.path.samestat(original, current) or current.st_nlink != 1:
                raise PermissionError(str(path))
            os.unlink(path.name, dir_fd=fd)
        finally:
            os.close(fd)
    else:
        if not os.path.samestat(original, checked_patch_path(path).lstat()):
            raise PermissionError(str(path))
        path.unlink()


_OUTPUT_LABELS = {
    "de": ("OSCam-Emu.Revision", "Dateigröße", "Dateiname", "Speicherort", "Unbekannt"),
    "en": ("OSCam-Emu revision", "File size", "File name", "Full path", "Unknown"),
    "it": ("Revisione OSCam-Emu", "Dimensione", "Nome file", "Percorso completo", "Sconosciuta"),
    "gr": ("Αναθεώρηση OSCam-Emu", "Μέγεθος αρχείου", "Όνομα αρχείου", "Πλήρης διαδρομή", "Άγνωστη"),
    "pl": ("Rewizja OSCam-Emu", "Rozmiar pliku", "Nazwa pliku", "Pełna ścieżka", "Nieznana"),
    "tr": ("OSCam-Emu revizyonu", "Dosya boyutu", "Dosya adı", "Tam yol", "Bilinmiyor"),
}


def output_details(path, language, *, member=None):
    """Read the published file, including the archived header for ZIP outputs."""
    from html import escape
    from pathlib import Path

    lang = str(language).lower()[:2]
    labels = _OUTPUT_LABELS.get("gr" if lang == "el" else lang, _OUTPUT_LABELS["en"])
    path = checked_patch_path(Path(path).absolute())
    with path.open("rb") as stream:
        size = os.fstat(stream.fileno()).st_size
        if member is None:
            header = stream.readline(512)
        else:
            with zipfile.ZipFile(stream) as archive, archive.open(member) as patch:
                header = patch.readline(512)
    match = re.fullmatch(r"patch version:[ \t]*(\d+(?:\.\d+)*-\d+-\d+(?:[ \t]+\([a-f0-9]+\))?)",
                         header.decode("utf-8-sig", "replace").strip(), re.I)
    amount = f"{size / 1024:.2f}"
    if lang in ("de", "it", "gr", "el", "pl", "tr"):
        amount = amount.replace(".", ",")
    values = (match[1] if match else labels[4], f"{amount} KiB", path.name, str(path))
    colors = ("#55E6A5" if match else "#FFAA00", "#FFD166", "#62D5FF", "#C9AEFF")
    return "<br>".join(
        f'<b>{label} · <span style="color:{color}">{escape(value)}</span></b>'
        for label, color, value in zip(labels, colors, values)
    )


def show_output_details(gui, widget, path, *, member=None):
    try:
        details = output_details(path, getattr(gui, "LANG", "en"), member=member)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        gui.append_info(widget, f"{path} · {exc}", "warning")
    else:
        gui.append_info(widget, details, "html")
