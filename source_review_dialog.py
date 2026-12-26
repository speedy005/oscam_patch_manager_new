"""Read-only target, local Git and archive inspection."""
import os
import re
import subprocess
from pathlib import Path

CURRENT_REPO = "speedy005/oscam-emu-new"
ARCHIVE_REPO = "speedy005/Oscam-emu"
ARCHIVES = {
    "802": ("archive-emu-802-20261225", "123cb4c7"),
    "803": ("archive-emu-803-20261225", "55980917"),
}
# title, notice/tooltip, current button, archive button format, missing, archive note, close
_TEXT = {
    'de': ('GitHub – Quellstand auswählen', 'Nur Ansicht und lokale Prüfung. Kein Upload, keine Änderungen.', 'OSCam-Emu NEW – lokalen Quellstand prüfen', 'EMU {version} – Archiv anzeigen', 'Kein lesbarer lokaler Git-Stand verfügbar.', 'Zuletzt bekannter Archivstand; nicht live geprüft.', 'Schließen'),
    'en': ('GitHub – Select source revision', 'Read-only local inspection. No upload or changes.', 'OSCam-Emu NEW – inspect local revision', 'EMU {version} – view archive', 'No readable local Git revision.', 'Last known archive reference; not checked live.', 'Close'),
    'it': ('GitHub – Seleziona revisione', 'Controllo locale in sola lettura. Nessun caricamento o modifica.', 'OSCam-Emu NEW – controlla revisione locale', 'EMU {version} – mostra archivio', 'Nessuna revisione Git locale leggibile.', 'Ultimo riferimento noto; non verificato online.', 'Chiudi'),
    'pl': ('GitHub – Wybierz wersję źródeł', 'Tylko odczyt lokalny. Bez przesyłania i zmian.', 'OSCam-Emu NEW – sprawdź wersję lokalną', 'EMU {version} – pokaż archiwum', 'Brak dostępnej lokalnej wersji Git.', 'Ostatni znany stan archiwum; bez sprawdzenia online.', 'Zamknij'),
    'tr': ('GitHub – Kaynak sürümünü seç', 'Salt okunur yerel inceleme. Yükleme veya değişiklik yok.', 'OSCam-Emu NEW – yerel sürümü incele', 'EMU {version} – arşivi göster', 'Okunabilir yerel Git sürümü yok.', 'Son bilinen arşiv referansı; çevrimiçi doğrulanmadı.', 'Kapat'),
    'gr': ('GitHub – Επιλογή έκδοσης πηγαίου κώδικα', 'Τοπικός έλεγχος μόνο για ανάγνωση. Χωρίς μεταφόρτωση ή αλλαγές.', 'OSCam-Emu NEW – έλεγχος τοπικής έκδοσης', 'EMU {version} – προβολή αρχείου', 'Δεν υπάρχει αναγνώσιμη τοπική έκδοση Git.', 'Τελευταία γνωστή αναφορά αρχείου· χωρίς online έλεγχο.', 'Κλείσιμο'),
}
_OID = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}')


def _text(lang):
    return _TEXT.get('gr' if lang == 'el' else lang, _TEXT['en'])


def selection_tooltip(lang):
    from emu_review import labels
    return labels(lang)[-1]


def local_revision(git, directory):
    """Return committed HEAD and tree, not a validation of working files."""
    root = Path(directory).resolve()
    if not root.is_dir() or not (root / '.git').exists():
        raise ValueError('Local repository missing')
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith('GIT_')}
    env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT='0', GIT_NO_REPLACE_OBJECTS='1', GIT_OPTIONAL_LOCKS='0',
               GIT_NO_LAZY_FETCH='1', LC_ALL='C')
    result = subprocess.run([str(git), '-c', 'core.hooksPath=' + os.devnull,
                             'rev-parse', '--show-toplevel', 'HEAD^{commit}', 'HEAD^{tree}'],
                            cwd=root, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            timeout=5, check=False)
    if result.returncode:
        raise ValueError('Local Git revision unavailable')
    rows = result.stdout.decode('utf-8', errors='strict').splitlines()
    if len(rows) != 3 or Path(rows[0]).resolve() != root or not all(_OID.fullmatch(x) for x in rows[1:]):
        raise ValueError('Unexpected local Git metadata')
    return rows[1], rows[2]


def archive_details(version, lang):
    tag, commit = ARCHIVES[version]
    return f'{ARCHIVE_REPO}\nTag: {tag}\nCommit: {commit}\n\n{_text(lang)[5]}'


def show_source_review(owner):
    from PyQt6.QtCore import Qt, QThread
    from PyQt6.QtWidgets import QComboBox, QLabel, QPushButton, QPlainTextEdit
    from gui_screen_fit import AdaptiveDialog
    from emu_review import labels, saved_targets, check_access, result_text
    from paths import PATCH_EMU_GIT_DIR
    from git_manager import find_git_executable

    lang = getattr(owner, 'LANG', 'en')
    title, _, current_label, archive_label, missing, _, close_label = _text(lang)
    texts = labels(lang)

    class Check(QThread):
        def run(self):
            self.result = check_access(*self.target)

    class Review(AdaptiveDialog):
        job = None

        def reject(self):
            if self.job is None:
                super().reject()

        def run_check(self):
            if self.job is not None or not repo.currentData():
                return
            repo.setEnabled(False)
            check.setEnabled(False)
            close.setEnabled(False)
            status.setText(texts[4])
            self.job = Check(self)
            self.job.target = repo.currentData()
            self.job.finished.connect(self.complete)
            self.job.start()

        def complete(self):
            job, self.job = self.job, None
            if job.target == repo.currentData():
                status.setText(result_text(lang, job.result))
            job.deleteLater()
            repo.setEnabled(True)
            check.setEnabled(True)
            close.setEnabled(True)

    dialog = Review(owner)
    dialog.setWindowTitle(title)
    layout = dialog.make_content()
    label = QLabel(texts[-1])
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setWordWrap(True)
    layout.addWidget(label)
    caption = QLabel(texts[0])
    repo = QComboBox()
    repo.setObjectName("emuReviewTarget")
    caption.setBuddy(repo)
    for name, ref in saved_targets(owner, CURRENT_REPO):
        repo.addItem(f"{name} · {ref}", (name, ref))
    branch = QLabel()
    branch.setObjectName("emuReviewBranch")
    status = QLabel()
    status.setObjectName("emuReviewAccess")
    for field in (branch, status):
        field.setTextFormat(Qt.TextFormat.PlainText)
        field.setWordWrap(True)
    check = QPushButton(texts[2])
    check.setObjectName("emuCheckAccess")
    check.setAutoDefault(False)
    check.clicked.connect(dialog.run_check)

    def update_target():
        selected = repo.currentData()
        check.setEnabled(bool(selected) and dialog.job is None)
        branch.setText(f"{texts[1]} · {selected[1]}" if selected else "")
        status.setText(texts[3] if selected else texts[6])

    repo.currentIndexChanged.connect(update_target)
    update_target()
    for control in (caption, repo, branch, check, status):
        layout.addWidget(control)
    details = QPlainTextEdit()
    details.setReadOnly(True)

    def inspect():
        try:
            head, tree = local_revision(find_git_executable(), PATCH_EMU_GIT_DIR)
            result = f'{CURRENT_REPO}\n{PATCH_EMU_GIT_DIR}\n\nHEAD: {head}\nHEAD tree: {tree}'
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
            result = f'{CURRENT_REPO}\n{PATCH_EMU_GIT_DIR}\n\n{missing}'
        details.setPlainText(result)

    current = QPushButton(current_label)
    current.clicked.connect(inspect)
    layout.addWidget(current)
    for version in ARCHIVES:
        button = QPushButton(archive_label.format(version=version))
        button.clicked.connect(lambda checked=False, v=version: details.setPlainText(archive_details(v, lang)))
        layout.addWidget(button)
    layout.addWidget(details)
    close = QPushButton(close_label)
    close.clicked.connect(dialog.reject)
    layout.addWidget(close)
    close.setDefault(True)
    dialog.fit_content(640, 520)
    dialog.exec()
    dialog.deleteLater()
