"""Find a native Git that supports both OSCam merge preparation modes."""

from dataclasses import dataclass
from functools import lru_cache
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

# Only for machine-readable Git output. Never change the GUI or user config.
def machine_git_env(**extra):
    return dict(os.environ, LC_ALL="C", LANG="C", LANGUAGE="C",
                GIT_NO_REPLACE_OBJECTS="1", **extra)


# Git diffs passed to git apply must not inherit presentation preferences.
PATCH_DIFF = ("diff", "--binary", "--full-index", "--no-color", "--no-ext-diff",
              "--no-textconv", "--no-renames", "--src-prefix=a/", "--dst-prefix=b/",
              "--unified=3", "--diff-algorithm=myers", "--submodule=short",
              "--ignore-submodules=none")


MINIMUM_GIT = (2, 40)
MINIMUM_GIT_TEXT = ".".join(map(str, MINIMUM_GIT))
_VERSION = re.compile(r"^git version (\d+)\.(\d+)(?:[.\s]|$)")

_MESSAGES = {
    "de": ("Git {minimum} oder neuer mit Unterstützung für beide Merge-Verfahren ist erforderlich. Öffne den Programmstarter, um Git zu installieren oder zu aktualisieren.",
           "Git installieren oder aktualisieren?", "Prüft die Git-Version und beide Merge-Verfahren.", "Kein kompatibles Git gefunden.", "Git-Kandidat übersprungen."),
    "en": ("Git {minimum} or newer with support for both merge modes is required. Open the application launcher to install or update Git.",
           "Install or update Git?", "Checks the Git version and both merge modes.", "No compatible Git was found.", "Git candidate skipped."),
    "it": ("È richiesto Git {minimum} o successivo con supporto per entrambe le modalità di merge. Apri il programma di avvio per installare o aggiornare Git.",
           "Installare o aggiornare Git?", "Verifica la versione di Git ed entrambe le modalità di merge.", "Nessuna versione compatibile di Git trovata.", "Installazione Git ignorata."),
    "pl": ("Wymagany jest Git {minimum} lub nowszy z obsługą obu trybów scalania. Otwórz program uruchamiający, aby zainstalować lub zaktualizować Git.",
           "Zainstalować lub zaktualizować Git?", "Sprawdza wersję Git i oba tryby scalania.", "Nie znaleziono zgodnej wersji Git.", "Pominięto instalację Git."),
    "tr": ("Her iki birleştirme kipini destekleyen Git {minimum} veya daha yeni bir sürüm gerekli. Git’i kurmak veya güncellemek için uygulama başlatıcısını açın.",
           "Git kurulsun veya güncellensin mi?", "Git sürümünü ve her iki birleştirme kipini denetler.", "Uyumlu Git bulunamadı.", "Git adayı atlandı."),
    "gr": ("Απαιτείται Git {minimum} ή νεότερο με υποστήριξη και των δύο τρόπων συγχώνευσης. Ανοίξτε την εκκίνηση της εφαρμογής για εγκατάσταση ή ενημέρωση του Git.",
           "Εγκατάσταση ή ενημέρωση του Git;", "Ελέγχει την έκδοση του Git και τους δύο τρόπους συγχώνευσης.", "Δεν βρέθηκε συμβατή έκδοση του Git.", "Η υποψήφια εγκατάσταση Git παραλείφθηκε."),
}

_APT_TOO_OLD = {
    "de": "APT bietet Git {candidate} an. Für diese Anwendung ist Git {minimum} oder neuer erforderlich. Wähle eine bereits installierte kompatible Git-Version über PATH oder aktualisiere die Distribution.",
    "en": "APT offers Git {candidate}. This application requires Git {minimum} or later. Select an installed compatible Git through PATH or upgrade the distribution.",
    "it": "APT offre Git {candidate}. L’applicazione richiede Git {minimum} o successivo. Seleziona un’installazione compatibile tramite PATH oppure aggiorna la distribuzione.",
    "pl": "APT oferuje Git {candidate}. Aplikacja wymaga Git {minimum} lub nowszego. Wskaż zgodną instalację przez PATH albo uaktualnij dystrybucję.",
    "tr": "APT, Git {candidate} sunuyor. Uygulama Git {minimum} veya daha yeni bir sürüm gerektiriyor. PATH üzerinden uyumlu bir kurulum seçin veya dağıtımı yükseltin.",
    "gr": "Το APT προσφέρει Git {candidate}. Η εφαρμογή απαιτεί Git {minimum} ή νεότερο. Επιλέξτε συμβατό Git μέσω του PATH ή αναβαθμίστε τη διανομή.",
}

_APT_GUIDE = {
    "de": ("Hinweise zur Git-Aktualisierung anzeigen?",
           "Aktualisiere bei Bedarf die Paketlisten der bereits eingerichteten, vertrauenswürdigen Quellen mit sudo apt update. Prüfe danach apt-cache policy git und starte die Anwendung erneut. Bietet deine Distribution weiterhin nur ein älteres Git an, nutze eine vom Administrator geprüfte native Git-Installation über PATH oder wechsle auf eine unterstützte Ubuntu-Version mit neuerem Git."),
    "en": ("Show Git update instructions?",
           "If needed, refresh the lists for your existing trusted repositories with sudo apt update. Then check apt-cache policy git and restart the application. If your distribution still offers an older Git, use an administrator-verified native Git through PATH or move to a supported Ubuntu release with newer Git."),
    "it": ("Mostrare le istruzioni per aggiornare Git?",
           "Se necessario, aggiorna gli elenchi delle fonti attendibili già configurate con sudo apt update. Poi controlla apt-cache policy git e riavvia l’applicazione. Se la distribuzione offre ancora una versione precedente, usa tramite PATH un Git nativo verificato dall’amministratore oppure passa a una versione supportata di Ubuntu con Git più recente."),
    "pl": ("Wyświetlić instrukcję aktualizacji Git?",
           "W razie potrzeby odśwież listy skonfigurowanych zaufanych repozytoriów poleceniem sudo apt update. Następnie sprawdź apt-cache policy git i uruchom aplikację ponownie. Jeśli dystrybucja nadal oferuje starszą wersję, wskaż w PATH natywny Git sprawdzony przez administratora albo przejdź na wspierane wydanie Ubuntu z nowszym Git."),
    "tr": ("Git güncelleme talimatları gösterilsin mi?",
           "Gerekirse yapılandırılmış güvenilir kaynakların listelerini sudo apt update ile yenileyin. Ardından apt-cache policy git çıktısını kontrol edip uygulamayı yeniden başlatın. Dağıtım hâlâ eski Git sunuyorsa PATH üzerinden yönetici tarafından doğrulanmış yerel Git kullanın veya daha yeni Git içeren desteklenen bir Ubuntu sürümüne geçin."),
    "gr": ("Να εμφανιστούν οι οδηγίες ενημέρωσης Git;",
           "Αν χρειάζεται, ανανεώστε τις λίστες των ήδη ρυθμισμένων έμπιστων αποθετηρίων με sudo apt update. Έπειτα ελέγξτε το apt-cache policy git και επανεκκινήστε την εφαρμογή. Αν η διανομή προσφέρει ακόμη παλαιότερη έκδοση, επιλέξτε μέσω PATH εγγενές Git επαληθευμένο από διαχειριστή ή μεταβείτε σε υποστηριζόμενη έκδοση Ubuntu με νεότερο Git."),
}


def apt_guide(language):
    return _APT_GUIDE.get(language, _APT_GUIDE["en"])


def apt_requirement_text(language, candidate):
    return _APT_TOO_OLD.get(language, _APT_TOO_OLD["en"]).format(
        candidate=candidate, minimum=MINIMUM_GIT_TEXT)


def git_text(language, key):
    index = ("required", "install", "tooltip", "missing", "rejected").index(key)
    return _MESSAGES.get(language, _MESSAGES["en"])[index].format(minimum=MINIMUM_GIT_TEXT)


@dataclass(frozen=True)
class GitInstallation:
    path: str
    version: str
    compatible: bool


def git_candidates():
    """Enumerate absolute PATH candidates and common system installations."""
    windows = os.name == "nt"
    file = "git.exe" if windows else "git"
    directories = [Path(path.strip('"')) for path in os.environ.get("PATH", "").split(os.pathsep)]
    if windows:
        for variable in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "LOCALAPPDATA"):
            if base := os.environ.get(variable):
                root = Path(base)
                if variable == "LOCALAPPDATA":
                    root /= "Programs"
                directories.extend(root / "Git" / sub for sub in ("cmd", "bin"))
    else:
        directories.extend(map(Path, ("/usr/local/bin", "/usr/bin", "/bin", "/opt/homebrew/bin")))
    seen = set()
    for directory in directories:
        if not directory.is_absolute():
            continue
        path = directory / file
        try:
            identity = os.path.normcase(os.path.realpath(path))
        except OSError:
            continue
        if identity not in seen and path.is_file() and os.access(path, os.X_OK):
            seen.add(identity)
            yield str(path)


@lru_cache(maxsize=32)
def _probe(path, file_identity):
    # The disposable repository must not inherit the caller's Git index,
    # object store, templates, configuration injection or signing preferences.
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    reported = ""
    try:
        with TemporaryDirectory(prefix="oscam-git-check-") as directory:
            def run(*args, data=None):
                result = subprocess.run(
                    [path, *args], cwd=directory, env=env, input=data, capture_output=True,
                    encoding="utf-8", errors="replace", timeout=8, check=True,
                )
                return result.stdout.strip()

            reported = run("--version")
            match = _VERSION.match(reported)
            if not match or tuple(map(int, match.groups())) < MINIMUM_GIT:
                return GitInstallation(path, reported, False)
            run("init", "--quiet", "--template=", "--object-format=sha1")
            blob = run("hash-object", "-w", "--stdin", data="OSCam Git test\n")
            left = f"100644 blob {blob}\tleft\n"
            right = f"100644 blob {blob}\tright\n"
            empty = run("mktree", data="")
            left_tree = run("mktree", data=left)
            right_tree = run("mktree", data=right)
            expected = run("mktree", data=left + right)

            def commit(tree, *parents):
                return run("-c", "user.name=OSCam Git check", "-c", "user.email=check@localhost",
                           "-c", "commit.gpgSign=false", "commit-tree", tree, *parents, "-m", "Git check")

            base = commit(empty)
            ours, theirs = commit(left_tree, "-p", base), commit(right_tree, "-p", base)
            merged = run("-c", "merge.conflictStyle=merge", "merge-tree", "--write-tree", ours, theirs)
            referenced = run("merge-tree", "--write-tree", "--allow-unrelated-histories",
                             f"--merge-base={base}", ours, theirs)
            return GitInstallation(path, reported, merged == referenced == expected)
    except (OSError, subprocess.SubprocessError):
        return GitInstallation(path, reported, False)


def select_git():
    """Return the first compatible native executable and diagnostics for skipped ones."""
    rejected = []
    for path in git_candidates():
        try:
            state = Path(path).stat()
        except OSError:
            continue
        candidate = _probe(path, (state.st_dev, state.st_ino, state.st_size,
                                  state.st_mtime_ns, state.st_ctime_ns))
        if candidate.compatible:
            return candidate, tuple(rejected)
        rejected.append(candidate)
    return None, tuple(rejected)


def activate_git(candidate):
    """Use the verified Git for commands and child processes that search PATH."""
    directory = str(Path(candidate.path).parent)
    path = os.environ.get("PATH", "")
    if path.split(os.pathsep, 1)[0] != directory:
        os.environ["PATH"] = directory + os.pathsep + path
