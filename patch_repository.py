"""Shared local EMU source preference for the two patch dialogs."""

PRESETS = (
    "https://github.com/oscam-mirror/oscam-emu.git",
    "https://github.com/speedy005/Oscam-emu.git",
    "https://github.com/speedy005/oscam-emu-new.git",
    "https://github.com/speedy005/oscam-emu-803.git",
)

_LABELS = {
    "es": ("Fuente EMU para la creación clásica", "No se pudo guardar la fuente."),
    "pt": ("Origem EMU para a criação clássica", "Não foi possível guardar a origem."),
    "de": ("EMU-Quelle für die klassische Erstellung", "Die Quelle konnte nicht gespeichert werden."),
    "en": ("EMU source for classic patch creation", "Could not save the source."),
    "it": ("Sorgente EMU per la creazione classica", "Impossibile salvare la sorgente."),
    "pl": ("Źródło EMU dla metody klasycznej", "Nie udało się zapisać źródła."),
    "tr": ("Klasik yama oluşturma için EMU kaynağı", "Kaynak kaydedilemedi."),
    "gr": ("Πηγή EMU για την κλασική δημιουργία", "Δεν ήταν δυνατή η αποθήκευση της πηγής."),
}


def source_labels(language):
    code = str(language).lower()[:2]
    return _LABELS.get("gr" if code == "el" else code, _LABELS["en"])


def active_source(owner, saved):
    profile = getattr(owner, "current_config", None) or {}
    return str(getattr(owner, "selected_emu_repo_url", None)
               or getattr(owner, "EMUREPO", None) or profile.get("patch_emu_repo_url")
               or saved.get("emu_repo_url") or profile.get("emu_repo_url")
               or profile.get("EMUREPO") or PRESETS[0]).strip()


def save_source(owner, url, saved):
    from config_manager import save_config
    from oscam_upstream_replay import selected_branch

    previous = active_source(owner, saved)
    branch = getattr(owner, "selected_emu_repo_branch", "") if previous == url else ""
    changes = {"patch_emu_repo_url": url, "emu_repo_url": url, "EMUREPO": url}
    if not save_config(changes, gui_instance=owner, silent=True):
        return False
    owner.EMUREPO = owner.selected_emu_repo_url = url
    owner.selected_emu_repo_branch = selected_branch(url, branch, saved)
    if previous != url:
        owner.selected_emu_commit = owner.selected_emu_branch_tip = owner.display_emu_commit = None
        owner.selected_emu_commit_repo_url = owner.selected_emu_commit_branch = ""
    return True


def add_source_selector(owner, dialog, layout):
    from PyQt6.QtWidgets import QComboBox, QLabel, QMessageBox
    from patch_format import load_github_config

    caption, failure = source_labels(getattr(owner, "LANG", "en"))
    saved = load_github_config() or {}
    current = active_source(owner, saved)
    label = QLabel(caption, dialog)
    combo = QComboBox(dialog)
    label.setBuddy(combo)
    combo.addItems(list(dict.fromkeys((*PRESETS, current))))
    combo.setCurrentText(current)
    combo.setToolTip(current)

    def choose(index):
        nonlocal current
        url = combo.itemText(index)
        if url == current:
            return
        if not save_source(owner, url, saved):
            combo.setCurrentText(current)
            QMessageBox.warning(dialog, caption, failure)
            return
        current = url
        combo.setToolTip(url)
        owner.update_revision_button_labels()

    combo.activated.connect(choose)
    layout.addWidget(label)
    layout.addWidget(combo)
    return combo


def classic_target(url, branch, version, pinned, language):
    """Select the paired repository for this job only. Never transfer revision pins."""
    from workflow_comparison import TARGETS
    from patch_choices_text import choice_text
    if version is None:
        return url, branch
    if version not in TARGETS:
        raise ValueError("EMU_VERSION")
    def canonical(value):
        return value.rstrip("/").removesuffix(".git").casefold()
    known = {canonical(item) for item in (*PRESETS, *TARGETS.values())}
    current = canonical(url)
    if current not in known or current == canonical(TARGETS[version]):
        return url, branch
    if version == 802 and current != canonical(TARGETS[803]):
        return url, branch
    if pinned or branch != "master":
        raise ValueError(choice_text(language, "conflict"))
    return TARGETS[version] + ".git", "master"
