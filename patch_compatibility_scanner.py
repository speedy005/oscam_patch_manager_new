"""Read-only compatibility scanner for Git and GNU unified patches."""

from button_icons import icon_button

import re
import shlex
from itertools import combinations
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QTextEdit, QFileDialog, QMessageBox
)


_SCANNER_DYNAMIC_TEXTS = {'de': {'findings': '{count} Auffälligkeit(en) gefunden:\n\n',
        'summary': '\n'
                   '\n'
                   'Geprüfte Patch-Dateien: {files}\n'
                   'Verglichene Hunk-Paare: {compared}\n'
                   '\n'
                   'Hinweis: Die Originaldateien wurden nicht verändert.'},
 'en': {'findings': '{count} finding(s) detected:\n\n',
        'summary': '\n'
                   '\n'
                   'Patch files checked: {files}\n'
                   'Hunk pairs compared: {compared}\n'
                   '\n'
                   'Note: Original files were not modified.'},
 'it': {'findings': 'Anomalie rilevate: {count}\n\n',
        'summary': '\n'
                   '\n'
                   'File patch verificati: {files}\n'
                   'Coppie di hunk confrontate: {compared}\n'
                   '\n'
                   'Nota: I file originali non sono stati modificati.'},
 'gr': {'findings': 'Ευρήματα που εντοπίστηκαν: {count}\n\n',
        'summary': '\n'
                   '\n'
                   'Αρχεία patch που ελέγχθηκαν: {files}\n'
                   'Ζεύγη hunk που συγκρίθηκαν: {compared}\n'
                   '\n'
                   'Σημείωση: Τα αρχικά αρχεία δεν τροποποιήθηκαν.'},
 'pl': {'findings': 'Liczba wykrytych nieprawidłowości: {count}\n\n',
        'summary': '\n'
                   '\n'
                   'Sprawdzone pliki patch: {files}\n'
                   'Porównane pary fragmentów: {compared}\n'
                   '\n'
                   'Uwaga: Oryginalne pliki nie zostały zmienione.'},
 'tr': {'findings': '{count} bulgu tespit edildi:\n\n',
        'summary': '\n'
                   '\n'
                   'Denetlenen yama dosyaları: {files}\n'
                   'Karşılaştırılan değişiklik bloğu çiftleri: {compared}\n'
                   '\n'
                   'Not: Orijinal dosyalar değiştirilmedi.'}}


_SCANNER_DYNAMIC_TEXTS.update({
    "es": {"findings": "Resultados encontrados: {count}\n\n",
           "summary": "\n\nParches analizados: {files}\nPares de bloques comparados: {compared}\n\nLos originales se conservaron intactos."},
    "pt": {"findings": "Ocorrências encontradas: {count}\n\n",
           "summary": "\n\nPatches analisados: {files}\nPares de blocos comparados: {compared}\n\nOs originais foram preservados."},
})

_EXTRA_TEXT = {
    "Patch-Kompatibilitätsprüfung": ("Compatibilidad de parches", "Compatibilidade de patches"),
    "Mehrere Unified-Diff-Patches gemeinsam auf Konflikte prüfen.": (
        "Buscar conflictos entre parches en formato diff unificado.",
        "Verificar conflitos entre patches no formato diff unificado."),
    "Patch-Dateien hinzufügen": ("Añadir parches", "Adicionar patches"),
    "Auswahl entfernen": ("Quitar selección", "Remover seleção"),
    "Kompatibilität prüfen": ("Comprobar compatibilidad", "Verificar compatibilidade"),
    "Prüfergebnisse erscheinen hier.": ("Aquí se mostrarán los resultados.", "Os resultados serão apresentados aqui."),
    "Schließen": ("Cerrar", "Fechar"),
    "Patch-Dateien auswählen": ("Seleccionar parches", "Selecionar patches"),
    "Hinweis": ("Aviso", "Aviso"),
    "Bitte mindestens zwei Patch-Dateien auswählen.": ("Selecciona al menos dos parches.", "Selecione pelo menos dois patches."),
    "Lesefehler:\n": ("Error de lectura:\n", "Erro de leitura:\n"),
    "DOPPELTE ÄNDERUNG": ("CAMBIO DUPLICADO", "ALTERAÇÃO DUPLICADA"),
    "Ausgangszeile: ": ("Línea original: ", "Linha original: "),
    "MÖGLICHER KONFLIKT": ("POSIBLE CONFLICTO", "POSSÍVEL CONFLITO"),
    "bis ": ("a ", "a "),
    "Keine überlappenden oder doppelten Änderungen erkannt.\nDas ist keine Garantie für vollständige Kompatibilität.": (
        "No se detectaron cambios superpuestos ni duplicados.\nEsto no garantiza la compatibilidad total.",
        "Não foram detetadas alterações sobrepostas ou duplicadas.\nIsto não garante compatibilidade total."),
    "Dateien (*.patch *.diff);;Alle Dateien (*)": (
        "Archivos (*.patch *.diff);;Todos los archivos (*)", "Ficheiros (*.patch *.diff);;Todos os ficheiros (*)"),
}
_EXTRA_TEXT["PATCH-KOMPATIBILITÄTSPRÜFUNG"] = tuple(
    title.upper() for title in _EXTRA_TEXT["Patch-Kompatibilitätsprüfung"])


def _scanner_dynamic_text(language, text_key, **kwargs):
    language = str(language).strip().lower()[:2]
    if language == "el":
        language = "gr"
    table = _SCANNER_DYNAMIC_TEXTS.get(
        language, _SCANNER_DYNAMIC_TEXTS["en"]
    )
    return table[text_key].format(**kwargs)


def _unified_name(header):
    # GNU diff separates the filename and timestamp with a tab.
    name = header[4:].split("\t", 1)[0]
    if name.startswith('"'):
        name, = shlex.split(name)
    if not name or name == "/dev/null":
        raise ValueError(header[:120])
    return name.removeprefix("./")


def _parse_patch(path):
    """Read Git and GNU unified diffs, without applying or opening target paths."""
    lines = Path(path).read_text(encoding="utf-8-sig", errors="replace").split("\n")
    files = []
    current = None
    pending_git = None
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if line.startswith("diff "):
            current = None
            pending_git = None
            if line.startswith("diff --git "):
                parts = shlex.split(line)
                if len(parts) == 4:
                    pending_git = parts[3].removeprefix("b/")
            continue
        if line.startswith("--- ") and i < len(lines) and lines[i].startswith("+++ "):
            old = line[4:].split("\t", 1)[0]
            new = lines[i][4:].split("\t", 1)[0]
            deletion = new == "/dev/null"
            name = _unified_name(line if deletion else lines[i])
            if (old.startswith("a/") or old == "/dev/null") and (new.startswith("b/") or deletion):
                name = name.removeprefix("a/" if deletion else "b/")
            current = {"path": pending_git or name, "hunks": []}
            files.append(current)
            pending_git = None
            i += 1
            continue
        if line.startswith(("Binary files ", "GIT binary patch")):
            raise ValueError(line[:120])
        if not line.startswith("@@"):
            continue
        match = re.match(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
        if current is None and pending_git:
            current = {"path": pending_git, "hunks": []}
            files.append(current)
            pending_git = None
        if not match or current is None:
            raise ValueError(f"@@ ({i})")
        old_left = int(match[2] or 1)
        new_left = int(match[4] or 1)
        changes = []
        current["hunks"].append(dict(old_start=int(match[1]), old_count=old_left,
                                     new_start=int(match[3]), new_count=new_left, changes=changes))
        # Consume the declared ranges. A removed line beginning with '-- '
        # followed by an added line beginning with '++ ' is ordinary content.
        while old_left or new_left:
            if i >= len(lines):
                raise ValueError(f"@@ ({i})")
            body = lines[i]
            i += 1
            if body.startswith("\\ "):
                continue
            if not body or body[0] not in " +-":
                raise ValueError(f"@@ ({i})")
            old_left -= body[0] != "+"
            new_left -= body[0] != "-"
            if min(old_left, new_left) < 0:
                raise ValueError(f"@@ ({i})")
            if body[0] != " ":
                changes.append(body)

    if not files or any(not item["hunks"] for item in files):
        raise ValueError("Unified diff (--- / +++ / @@)")
    return files


def _last_line(hunk):
    return hunk["old_start"] + max(0, hunk["old_count"] - 1)


def _overlap(a, b):
    """Check overlap in original-file coordinates."""
    a_start, a_count = a["old_start"], a["old_count"]
    b_start, b_count = b["old_start"], b["old_count"]

    if a_count == 0 and b_count == 0:
        return a_start == b_start
    if a_count == 0:
        return b_start <= a_start <= _last_line(b)
    if b_count == 0:
        return a_start <= b_start <= _last_line(a)

    return max(a_start, b_start) < min(
        a_start + a_count, b_start + b_count
    )


from module_view_dialog import ModuleViewDialog


class PatchCompatibilityDialog(ModuleViewDialog):
    """Read-only compatibility analysis of selected patch files."""

    def __init__(self, parent=None, language="de", colors=None):
        super().__init__(parent)
        normalized_language = str(language).strip().lower()[:2]
        if normalized_language == "el":
            normalized_language = "gr"
        self.language = normalized_language if normalized_language in _SCANNER_DYNAMIC_TEXTS else "en"
        self.colors = colors if isinstance(colors, dict) else {}
        self.patch_paths = []

        self.setWindowTitle(self._tr(
            "Patch-Kompatibilitätsprüfung",
            "Patch Compatibility Scanner"
        ))
        self.resize(850, 620)

        layout = self.make_content()

        title = QLabel(self._tr(
            "PATCH-KOMPATIBILITÄTSPRÜFUNG",
            "PATCH COMPATIBILITY SCANNER"
        ))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(title)

        info = QLabel(self._tr(
            "Mehrere Unified-Diff-Patches gemeinsam auf Konflikte prüfen.",
            "Check multiple unified-diff patches for conflicts."
        ))
        info.setWordWrap(True)
        layout.addWidget(info)

        self.file_list = QListWidget()
        layout.addWidget(self.file_list, 1)

        buttons = QHBoxLayout()
        self.add_button = icon_button('add', self._tr(
            "Patch-Dateien hinzufügen", "Add patch files"
        ))
        self.remove_button = icon_button('remove', self._tr(
            "Auswahl entfernen", "Remove selected"
        ))
        self.scan_button = icon_button('search', self._tr(
            "Kompatibilität prüfen", "Check compatibility"
        ))
        buttons.addWidget(self.add_button)
        buttons.addWidget(self.remove_button)
        buttons.addWidget(self.scan_button)
        layout.addLayout(buttons)

        self.results = QTextEdit()
        self.results.setReadOnly(True)
        self.results.setPlaceholderText(self._tr(
            "Prüfergebnisse erscheinen hier.",
            "Scan results will appear here."
        ))
        layout.addWidget(self.results, 2)

        close_button = icon_button('close', self._tr("Schließen", "Close"))
        close_button.clicked.connect(self.close)
        layout.addWidget(close_button)

        self.add_button.clicked.connect(self.add_files)
        self.remove_button.clicked.connect(self.remove_selected)
        self.scan_button.clicked.connect(self.scan)

        bg = self.colors.get("bg", "#1D1D1D")
        fg = self.colors.get("fg", "#DFFF00")
        hover = self.colors.get("hover", "#BFFF00")
        window_bg = self.colors.get("window_bg", "#2F2F2F")
        self.setStyleSheet(f"""
            QDialog {{ background-color: {window_bg}; color: {fg}; }}
            QLabel {{ color: {fg}; }}
            QListWidget, QTextEdit {{
                background-color: {bg}; color: {fg};
                border: 1px solid {hover}; border-radius: 6px;
                padding: 6px;
            }}
            QPushButton {{
                background-color: {bg}; color: {fg};
                border: 1px solid {hover}; border-radius: 6px;
                padding: 7px;
            }}
            QPushButton:hover {{
                background-color: {hover}; color: #000000;
            }}
        """)

    def _tr(self, de, en):
        translations = {
            "Patch-Kompatibilitätsprüfung": ["Verifica compatibilità patch", "Έλεγχος συμβατότητας patch", "Kontrola zgodności patchy", "Yama Uyumluluk Denetleyicisi"],
            "Mehrere Unified-Diff-Patches gemeinsam auf Konflikte prüfen.": ["Controlla più patch Unified-Diff per individuare conflitti.", "Έλεγχος πολλών patch Unified-Diff για συγκρούσεις.", "Sprawdź wiele patchy Unified-Diff pod kątem konfliktów.", "Birden fazla Unified-Diff yamasını çakışmalara karşı denetle."],
            "Patch-Dateien hinzufügen": ["Aggiungi file patch", "Προσθήκη αρχείων patch", "Dodaj pliki patch", "Yama dosyaları ekle"],
            "Auswahl entfernen": ["Rimuovi selezionati", "Αφαίρεση επιλεγμένων", "Usuń zaznaczone", "Seçilenleri kaldır"],
            "Kompatibilität prüfen": ["Verifica compatibilità", "Έλεγχος συμβατότητας", "Sprawdź zgodność", "Uyumluluğu denetle"],
            "Prüfergebnisse erscheinen hier.": ["I risultati appariranno qui.", "Τα αποτελέσματα θα εμφανιστούν εδώ.", "Wyniki pojawią się tutaj.", "Tarama sonuçları burada görünecek."],
            "Schließen": ["Chiudi", "Κλείσιμο", "Zamknij", "Kapat"],
            "Patch-Dateien auswählen": ["Seleziona file patch", "Επιλογή αρχείων patch", "Wybierz pliki patch", "Yama dosyalarını seç"],
            "Hinweis": ["Avviso", "Ειδοποίηση", "Uwaga", "Bilgi"],
            "Bitte mindestens zwei Patch-Dateien auswählen.": ["Seleziona almeno due file patch.", "Επιλέξτε τουλάχιστον δύο αρχεία patch.", "Wybierz co najmniej dwa pliki patch.", "Lütfen en az iki yama dosyası seçin."],
            "Lesefehler:\n": ["Errori di lettura:\n", "Σφάλματα ανάγνωσης:\n", "Błędy odczytu:\n", "Okuma hataları:\n"],
            "DOPPELTE ÄNDERUNG": ["MODIFICA DUPLICATA", "ΔΙΠΛΗ ΑΛΛΑΓΗ", "DUPLIKAT ZMIANY", "YİNELENEN DEĞİŞİKLİK"],
            "Ausgangszeile: ": ["Riga originale: ", "Αρχική γραμμή: ", "Linia oryginalna: ", "Orijinal satır: "],
            "MÖGLICHER KONFLIKT": ["POSSIBILE CONFLITTO", "ΠΙΘΑΝΗ ΣΥΓΚΡΟΥΣΗ", "MOŻLIWY KONFLIKT", "OLASI ÇAKIŞMA"],
            "bis ": ["a ", "έως ", "do ", "ile "],
            "Keine überlappenden oder doppelten Änderungen erkannt.\nDas ist keine Garantie für vollständige Kompatibilität.": [
                "Nessuna modifica sovrapposta o duplicata rilevata.\nCiò non garantisce la piena compatibilità.",
                "Δεν εντοπίστηκαν επικαλυπτόμενες ή διπλές αλλαγές.\nΑυτό δεν εγγυάται πλήρη συμβατότητα.",
                "Nie wykryto nakładających się ani zduplikowanych zmian.\nNie gwarantuje to pełnej zgodności.",
                "Örtüşen veya yinelenen değişiklik bulunamadı.\nBu, tam uyumluluğu garanti etmez."
            ],
            "Dateien (*.patch *.diff);;Alle Dateien (*)": [
                "File (*.patch *.diff);;Tutti i file (*)",
                "Αρχεία (*.patch *.diff);;Όλα τα αρχεία (*)",
                "Pliki (*.patch *.diff);;Wszystkie pliki (*)",
                "Dosyalar (*.patch *.diff);;Tüm dosyalar (*)"
            ],
        
            'PATCH-KOMPATIBILITÄTSPRÜFUNG': ['VERIFICA COMPATIBILITÀ PATCH', 'ΕΛΕΓΧΟΣ ΣΥΜΒΑΤΟΤΗΤΑΣ PATCH', 'KONTROLA ZGODNOŚCI PATCHY', 'YAMA UYUMLULUK DENETLEYİCİSİ'],
        }

        if self.language == "de":
            return de
        if self.language == "en":
            return en

        if self.language in ("es", "pt"):
            return _EXTRA_TEXT.get(de,(en,en))[int(self.language=="pt")]
        values = translations.get(de)
        if values:
            return values[{"it": 0, "gr": 1, "pl": 2, "tr": 3}[self.language]]
        return en

    def add_files(self):
        from paths import patch_selection_start
        from patch_names import EMU_FILTER
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            self._tr("Patch-Dateien auswählen", "Select patch files"),
            patch_selection_start(),
            EMU_FILTER + self._tr("Dateien (*.patch *.diff);;Alle Dateien (*)", "Files (*.patch *.diff);;All files (*)")
        )
        for path in paths:
            if path not in self.patch_paths:
                self.patch_paths.append(path)
                self.file_list.addItem(path)

    def remove_selected(self):
        for item in self.file_list.selectedItems():
            row = self.file_list.row(item)
            self.file_list.takeItem(row)
            if 0 <= row < len(self.patch_paths):
                self.patch_paths.pop(row)

    def scan(self):
        if len(self.patch_paths) < 2:
            QMessageBox.information(
                self,
                self._tr("Hinweis", "Notice"),
                self._tr(
                    "Bitte mindestens zwei Patch-Dateien auswählen.",
                    "Please select at least two patch files."
                )
            )
            return

        parsed = []
        errors = []

        for path in self.patch_paths:
            try:
                parsed.append((path, _parse_patch(path)))
            except Exception as exc:
                errors.append(f"{path}: {exc}")

        if errors:
            self.results.setPlainText(
                self._tr("Lesefehler:\n", "Read errors:\n")
                + "\n".join(errors)
            )
            return

        findings = []
        compared = 0

        for (path_a, files_a), (path_b, files_b) in combinations(parsed, 2):
            map_a = {}
            map_b = {}

            for entry in files_a:
                map_a.setdefault(entry["path"], []).extend(entry["hunks"])
            for entry in files_b:
                map_b.setdefault(entry["path"], []).extend(entry["hunks"])

            for filename in sorted(set(map_a) & set(map_b)):
                for hunk_a in map_a[filename]:
                    for hunk_b in map_b[filename]:
                        compared += 1
                        changes_a = hunk_a["changes"]
                        changes_b = hunk_b["changes"]

                        if changes_a and changes_a == changes_b and _overlap(hunk_a, hunk_b):
                            findings.append(
                                self._tr(
                                    "DOPPELTE ÄNDERUNG",
                                    "DUPLICATE CHANGE"
                                )
                                + f"\n{filename}\n"
                                + f"{Path(path_a).name} / {Path(path_b).name}\n"
                                + self._tr(
                                    "Ausgangszeile: ",
                                    "Original line: "
                                ) + str(hunk_a["old_start"])
                            )
                        elif _overlap(hunk_a, hunk_b):
                            findings.append(
                                self._tr(
                                    "MÖGLICHER KONFLIKT",
                                    "POSSIBLE CONFLICT"
                                )
                                + f"\n{filename}\n"
                                + f"{Path(path_a).name}: "
                                + f"{hunk_a['old_start']} "
                                + self._tr("bis ", "to ")
                                + f"{_last_line(hunk_a)}\n"
                                + f"{Path(path_b).name}: "
                                + f"{hunk_b['old_start']} "
                                + self._tr("bis ", "to ")
                                + f"{_last_line(hunk_b)}"
                            )

        if findings:
            result = _scanner_dynamic_text(
                self.language, "findings", count=len(findings)
            ) + "\n\n------------------------------\n\n".join(findings)
        else:
            result = self._tr(
                "Keine überlappenden oder doppelten Änderungen erkannt.\n"
                "Das ist keine Garantie für vollständige Kompatibilität.",
                "No overlapping or duplicate changes detected.\n"
                "This does not guarantee full compatibility."
            )

        summary = _scanner_dynamic_text(
            self.language, "summary",
            files=len(parsed), compared=compared
        )
        self.results.setPlainText(result + summary)
