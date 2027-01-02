"""Anonymous inspection of a separate third-party Git tree. No build or install path."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
from urllib.request import Request, build_opener

from github_actions_service import API, API_VERSION, _NoRedirect
from patch_names import published_patch_version
from patch_doctor_service import _parse_patch, _HUNK_RE
from platform_services import atomic_write_bytes, read_regular_file_nofollow

REPO = "MOHAMED19OS/oscam-emu-patch"
LIMIT = 16 * 1024 * 1024
TEXT = {
    "de": "Extern|Nicht von speedy005 freigegeben. Nur speichern, keine automatische Anwendung.|Dateien werden geprüft …|Nicht prüfbar|Keine prüfbaren Patches|Ordner wählen und speichern|Schließen|Gespeichert|Speichern fehlgeschlagen oder Datei vorhanden",
    "en": "External|Not approved by speedy005. Save only, no automatic application.|Checking files …|Unverified|No verifiable patches|Choose folder and save|Close|Saved|Save failed or file already exists",
    "es": "Externo|Sin aprobación de speedy005. Solo se guarda, no se aplica automáticamente.|Comprobando archivos …|Sin verificar|No hay parches verificables|Elegir carpeta y guardar|Cerrar|Guardado|Error al guardar o el archivo ya existe",
    "pt": "Externo|Sem aprovação de speedy005. Apenas guardar, sem aplicação automática.|A verificar ficheiros …|Não verificado|Sem patches verificáveis|Escolher pasta e guardar|Fechar|Guardado|Falha ao guardar ou ficheiro já existente",
    "it": "Esterno|Non approvato da speedy005. Solo salvataggio, nessuna applicazione automatica.|Verifica dei file …|Non verificabile|Nessuna patch verificabile|Scegli cartella e salva|Chiudi|Salvato|Salvataggio non riuscito o file già esistente",
    "gr": "Εξωτερική πηγή|Χωρίς έγκριση από speedy005. Μόνο αποθήκευση, χωρίς αυτόματη εφαρμογή.|Έλεγχος αρχείων …|Μη επαληθευμένο|Δεν υπάρχουν επαληθεύσιμα αρχεία|Επιλογή φακέλου και αποθήκευση|Κλείσιμο|Αποθηκεύτηκε|Σφάλμα αποθήκευσης ή το αρχείο υπάρχει ήδη",
    "pl": "Zewnętrzne|Bez zatwierdzenia przez speedy005. Tylko zapis, bez automatycznego stosowania.|Sprawdzanie plików …|Niezweryfikowane|Brak łat do zweryfikowania|Wybierz folder i zapisz|Zamknij|Zapisano|Błąd zapisu lub plik już istnieje",
    "tr": "Harici|speedy005 onaylı değildir. Yalnızca kaydedilir, otomatik uygulanmaz.|Dosyalar denetleniyor …|Doğrulanamadı|Doğrulanabilir yama yok|Klasör seç ve kaydet|Kapat|Kaydedildi|Kayıt başarısız veya dosya zaten var",
}


def labels(lang):
    return TEXT.get("gr" if lang == "el" else lang, TEXT["en"]).split("|")


def source_label(lang):
    return f"{REPO} · {labels(lang)[0]}"


def oid(value):
    if not re.fullmatch("[0-9a-f]{40}", value):
        raise ValueError("Git ID")
    return value


def get(path, size=None):
    if not re.fullmatch(r"commits\?per_page=1|git/trees/[a-f0-9]{40}\?recursive=1|git/blobs/[a-f0-9]{40}", path):
        raise ValueError("endpoint")
    headers = {"Accept": "application/vnd.github.raw+json" if size else "application/vnd.github+json",
               "User-Agent": "OSCam-Public-Download", "X-GitHub-Api-Version": API_VERSION}
    req = Request(f"{API}/repos/{REPO}/{path}", headers=headers, method="GET")
    with build_opener(_NoRedirect()).open(req, timeout=8) as reply:
        data = reply.read((size or 2 * 1024 * 1024) + 1)
        if reply.getcode() != 200 or len(data) > (size or 2 * 1024 * 1024):
            raise ValueError("response")
    return data if size else json.loads(data)


def blob(row):
    size = row["size"]
    if row["type"] != "blob" or row["mode"] not in ("100644", "100755") or not 0 < size <= LIMIT:
        raise ValueError("blob")
    key = oid(row["sha"])
    data = get("git/blobs/" + key, size)
    if len(data) != size or hashlib.sha1(f"blob {size}\0".encode() + data).hexdigest() != key:
        raise ValueError("Git blob")
    return data


@dataclass(frozen=True)
class Candidate:
    path: str
    commit: str
    revision: str
    emu: int
    sha256: str
    data: bytes


def check_hunks(data, files):
    """Check declared line counts and file headers without running Git."""
    old = new = 0
    paths = iter(files)
    section = None
    changed = False
    for line in data.decode("utf-8-sig").split("\n"):
        line = line.rstrip("\r")
        if old or new:
            if line.startswith("\\ "):
                continue
            if not line or line[0] not in " +-":
                raise ValueError("short hunk")
            old -= line[0] != "+"
            new -= line[0] != "-"
            if min(old, new) < 0:
                raise ValueError("hunk count")
            changed |= line[0] in "+-"
        elif line.startswith("diff --git "):
            section = next(paths, None)
            if not section:
                raise ValueError("diff")
        elif section and line.startswith(("--- ", "+++ ")):
            expected = "a/"+section["base_path"] if line.startswith("--- ") else "b/"+section["path"]
            if line[4:].split("\t")[0] not in (expected, "/dev/null"):
                raise ValueError("path mismatch")
        elif section and line.startswith("@@"):
            match = _HUNK_RE.match(line)
            if not match:
                raise ValueError("hunk")
            old, new = int(match[2] or 1), int(match[4] or 1)
    if old or new or not changed:
        raise ValueError("incomplete diff")


def inspect_patch(name, commit, data):
    version, emu = published_patch_version(data)
    if not version or not re.fullmatch(r"\d+\.\d+\.\d+-[1-9][0-9]{0,9}-(802|803)", version):
        raise ValueError("header")
    revision = version.split("-")[1]
    header, sep, diff = data.partition(b"\ndiff --git ")
    if not sep or re.search(rb"(?im)^\s*patch version:", header.partition(b"\n")[2]):
        raise ValueError("ambiguous header")
    variants = re.findall(r"(?<!\d)(80[23])(?!\d)", name)
    revisions = re.findall(r"(?i)(?:^|[/_.-])r([0-9]+)(?!\d)", name)
    definitions = re.findall(rb'(?m)^\+\s*#\s*define\s+EMU_VERSION\s+"?(\d+)', diff)
    if any(v != str(emu) for v in variants) or any(v != revision for v in revisions) or any(int(v) != emu for v in definitions):
        raise ValueError("conflicting metadata")
    files = _parse_patch(data)
    if not any(f["hunk_headers"] for f in files):
        raise ValueError("empty diff")
    check_hunks(data, files)
    return Candidate(name, oid(commit), revision, emu, hashlib.sha256(data).hexdigest(), data)


def catalogue():
    # The first commit on the repository's default branch fixes the entire snapshot.
    entry, = get("commits?per_page=1")
    commit = oid(entry["sha"])
    tree = oid(entry["commit"]["tree"]["sha"])
    listing = get("git/trees/" + tree + "?recursive=1")
    if listing["truncated"] is not False or listing["sha"] != tree:
        raise ValueError("incomplete tree")
    rows = {r["path"]:r for r in listing["tree"]}
    names = sorted(n for n in rows if n.lower().endswith((".patch", ".diff")))
    if len(rows) != len(listing["tree"]) or len(names) > 24:
        raise ValueError("ambiguous or oversized tree")
    result, rejected = [], []
    budget = 32 * 1024 * 1024
    for name in names:
        if not re.fullmatch(r"[a-zA-Z0-9_+./() -]{1,220}", name) or set(name.split("/")) & {"", ".", ".."}:
            rejected.append("?")
            continue
        try:
            row = rows[name]
            budget -= row.get("size", 0)
            if budget < 0:
                raise ValueError("size")
            item = inspect_patch(name, commit, blob(row))
            side = rows.get(name + ".sha256")
            if side is not None:
                if side["size"] > 4096:
                    raise ValueError("checksum")
                line = blob(side).decode("ascii").strip()
                if line not in (item.sha256, item.sha256+"  "+Path(name).name, item.sha256+" *"+Path(name).name):
                    raise ValueError("SHA-256")
            result.append(item)
        except (ValueError, KeyError, TypeError, OSError):
            rejected.append(name)
    return result, rejected


def save(folder, item):
    if inspect_patch(item.path, item.commit, item.data) != item:
        raise ValueError("changed")
    folder = Path(folder)
    if not folder.is_absolute() or any(p.is_symlink() or getattr(p.lstat(), "st_file_attributes", 0) & 1024
                                       for p in (folder, *folder.parents)):
        raise ValueError("folder")
    path = folder / f"MOHAMED19OS-external-r{item.revision}-emu{item.emu}-{item.sha256[:12]}.patch"
    atomic_write_bytes(path, item.data, overwrite=False)
    if read_regular_file_nofollow(path, max_size=LIMIT) != item.data:
        raise ValueError("write verification")
    return path


def show_source(owner, lang):
    from PyQt6.QtCore import Qt, QRunnable, QThreadPool, QObject, pyqtSignal
    from PyQt6.QtWidgets import QLabel, QPushButton, QComboBox, QFileDialog
    from gui_screen_fit import AdaptiveDialog

    words = labels(lang)

    class Completed(QObject):
        ready = pyqtSignal(object)

    class Read(QRunnable):
        def __init__(self):
            super().__init__()
            self.events = Completed()

        def run(self):
            try:
                result = catalogue()
            except Exception:
                result = None
            self.events.ready.emit(result)

    class Source(AdaptiveDialog):
        def __init__(self):
            super().__init__(owner)
            self.setWindowTitle(source_label(lang))
            body = self.make_content()
            self.info = QLabel()
            self.choice = QComboBox()
            self.choice.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            self.choice.setMinimumContentsLength(12)
            self.details = QLabel()
            self.details.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self.save_button = QPushButton(words[5])
            self.save_button.setEnabled(False)
            close = QPushButton(words[6])
            close.clicked.connect(self.reject)
            for label in (self.info, self.details):
                label.setTextFormat(Qt.TextFormat.PlainText)
                label.setWordWrap(True)
            for widget in (self.info, self.choice, self.details, self.save_button, close):
                body.addWidget(widget)
            self.info.setText(f"https://github.com/{REPO}\n{words[1]}")
            self.details.setText(words[2])
            self.choice.currentIndexChanged.connect(self.render)
            self.save_button.clicked.connect(self.store)
            self.fit_content(540, 340)

        def loaded(self, result):
            items, rejected = result or ([], [])
            self.items = items
            if rejected:
                self.info.setText(self.info.text() + "\n" + words[3] + " · " + ", ".join(rejected))
            for item in items:
                self.choice.addItem(f"r{item.revision} · EMU {item.emu} · {item.path}")
            if not items:
                self.details.setText(words[4] if result else words[3])
            self.fit_content(540, 340)

        def render(self, index):
            self.save_button.setEnabled(index >= 0)
            if index >= 0:
                item = self.items[index]
                self.details.setText(f"{item.path}\nr{item.revision} · EMU {item.emu}\nGit {item.commit}\nSHA-256 {item.sha256}")

        def store(self):
            index = self.choice.currentIndex()
            if index < 0:
                return
            folder = QFileDialog.getExistingDirectory(self, words[5])
            if not folder:
                return
            try:
                path = save(folder, self.items[index])
            except (OSError, ValueError, RuntimeError):
                self.render(index)
                self.details.setText(words[8] + "\n" + self.details.text())
            else:
                self.details.setText(words[7] + "\n" + str(path))
                self.save_button.setEnabled(False)

    dialog = Source()
    worker = Read()
    worker.events.ready.connect(dialog.loaded, Qt.ConnectionType.QueuedConnection)
    QThreadPool.globalInstance().start(worker)
    try:
        dialog.exec()
    finally:
        dialog.deleteLater()
