"""Names of local originals and compatibility names used by build tools."""
import os
import re

def published_patch_version(data):
    """Return the release and EMU versions from the official patch header."""
    header = data.split(b"\n", 1)[0].removeprefix(b"\xef\xbb\xbf").rstrip(b"\r")
    match = re.fullmatch(
        rb"patch version:[ \t]+([0-9]+\.[0-9]+\.[0-9]+-[0-9]+-(802|803))"
        rb"(?:[ \t]+\([0-9a-f]{7,40}\))?[ \t]*", header, re.IGNORECASE
    )
    return (match[1].decode("ascii"), int(match[2])) if match else (None, None)

EMU_FILTER = "EMU 802 / 803 (oscam-emu-802.patch oscam-emu-803.patch);;"
LEGACY = "oscam-emu.patch"
NAMES = {v: f"oscam-emu-{v}.patch" for v in (802, 803)}
CHOICE = {
    "de": "EMU-Patch auswählen", "en": "Select EMU patch",
    "it": "Seleziona patch EMU", "gr": "Επιλογή ενημέρωσης EMU",
    "pl": "Wybierz łatkę EMU", "tr": "EMU yamasını seçin",
    "es": "Seleccionar parche EMU", "pt": "Selecionar patch EMU",
}


def online_version(url):
    """The production default is EMU 802. Other mirrors keep their own convention."""
    if url == "https://raw.githubusercontent.com/speedy005/oscam-emu-patch/refs/heads/master/oscam-emu.patch":
        return 802
    match = re.search(r"/oscam-emu-(802|803)\.patch$", url)
    return int(match[1]) if match else None


def filename(version):
    if version is None:
        return LEGACY
    if type(version) is not int or version not in NAMES:
        raise ValueError(str(version))
    return NAMES[version]


def check_header(name, data):
    if name != LEGACY:
        if name not in NAMES.values() or filename(published_patch_version(data)[1]) != name:
            raise ValueError(name + " ≠ EMU_VERSION")


def choose(owner, profile):
    from paths import checked_patch_path
    folder = profile.output_dir
    names = [name for name in (*NAMES.values(), LEGACY) if os.path.lexists(folder / name)]
    name = names[0] if names else LEGACY
    if len(names) > 1:
        from PyQt6.QtWidgets import QInputDialog
        from patch_rotation import notice
        lang = owner.LANG.lower()[:2]
        lang = "gr" if lang == "el" else lang
        current = getattr(owner, "active_patch_name", None)
        from translations import TEXTS
        labels = TEXTS.get(lang, TEXTS["en"])
        dialog = QInputDialog(owner)
        dialog.setWindowTitle(CHOICE.get(lang, CHOICE["en"]))
        dialog.setLabelText(notice(lang, "source", folder))
        dialog.setComboBoxItems(names)
        dialog.setComboBoxEditable(False)
        dialog.setTextValue(current if current in names else names[0])
        dialog.setOkButtonText(labels["apply"])
        dialog.setCancelButtonText(labels["cancel"])
        if not dialog.exec():
            return None
        name = dialog.textValue()
        if name not in names:
            raise ValueError(name)
    path = checked_patch_path(folder / name)
    if name != LEGACY:
        from build_service import MAX_PATCH_BYTES
        from platform_services import read_regular_file_nofollow
        check_header(name, read_regular_file_nofollow(path, max_size=MAX_PATCH_BYTES))
    owner.active_patch_name = name
    return path


def destination(folder, name):
    # Preserve the exact spelling already in use, including on case-sensitive mounts.
    entries = [p for p in folder.iterdir() if p.name.lower() in (*NAMES.values(), LEGACY)]
    def matching(key):
        hits = [p for p in entries if p.name.lower() == key]
        if len(hits) > 1:
            raise ValueError(str(folder / key))
        return hits[0] if hits else None
    existing = matching(name) or matching(LEGACY)
    if existing:
        return existing
    if not entries:
        unknown = [p for p in folder.iterdir() if p.name.lower().endswith(".patch")
                   and "emu" in p.name.lower() and "oscam" in p.name.lower()]
        if unknown:
            raise ValueError(" | ".join(p.name for p in unknown))
    return folder / (name if entries else LEGACY)


def active(profile, owner):
    from paths import checked_patch_path
    name = getattr(owner, "active_patch_name", None)
    if name is None:
        candidates = [n for n in (*NAMES.values(), LEGACY) if os.path.lexists(profile.output_dir / n)]
        if len(candidates) > 1:
            raise ValueError(" / ".join(candidates))
        name = candidates[0] if candidates else LEGACY
    if name not in (*NAMES.values(), LEGACY):
        raise ValueError(str(name))
    return checked_patch_path(profile.output_dir / name)
