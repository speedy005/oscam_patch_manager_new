"""Localized, read-only Patch Doctor dialog."""
from __future__ import annotations

from pathlib import Path

from button_icons import icon_button
from gui_screen_fit import ScreenDialog
from gui_diagnostic_text import diagnostic
from patch_doctor_service import PatchDoctorError, inspect_patch
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QTextEdit, QVBoxLayout,
)


LANGUAGES = ("de", "en", "it", "gr", "pl", "tr")
TEXT = {
    "de": {"title":"Patch Doctor – Nur-Lese-Analyse", "intro":"Patch-Herkunft, Base-/Target-Trees, Index-Hashes und Hunks prüfen. Es wird nichts angewendet oder aufgelöst.", "repo":"Git-Repository", "patch":"Patch-Datei", "file_filter":"Patch (*.patch *.diff);;Alle Dateien (*)", "base":"Base-Commit (vollständige ID)", "target":"Patch-Ziel-Commit (optional, vollständige ID)", "comparison":"Vergleichs-Commit (optional, vollständige ID)", "comparison_tree":"Vergleichs-Tree", "changed":"Datei im Vergleichs-Commit geändert", "overlap":"Mögliche Hunk-Überlappungen", "analyze":"Nur lesend analysieren", "browse_repo":"Repository auswählen", "browse_patch":"Patch auswählen", "close":"Schließen", "missing":"Repository, Patch und vollständigen Base-Commit angeben.", "failed":"Analyse fehlgeschlagen", "source":"Quelle", "sha":"Patch SHA256", "base_tree":"Base Tree", "target_tree":"Target Tree", "none":"nicht geprüft", "file":"Datei", "old":"Index alt", "new":"Index neu", "base_blob":"Base-Blob", "target_blob":"Target-Blob", "base_status":"Base-Abgleich", "target_status":"Target-Abgleich", "hunks":"Hunks", "warnings":"Hinweise", "readonly":"Nur-Lese-Bericht: kein Checkout, Apply, Resolve, Commit oder Push.", "exact":"exakt", "prefix":"Präfix stimmt", "mismatch":"Abweichung", "missing_blob":"Blob fehlt", "no_index":"kein Index", "absent":"erwartet abwesend", "not_checked":"nicht geprüft"},
    "en": {"title":"Patch Doctor – Read-only analysis", "intro":"Inspect patch provenance, base/target trees, index hashes, and hunks. Nothing is applied or resolved.", "repo":"Git repository", "patch":"Patch file", "file_filter":"Patch (*.patch *.diff);;All files (*)", "base":"Base commit (full ID)", "target":"Patch target commit (optional, full ID)", "comparison":"Comparison commit (optional, full ID)", "comparison_tree":"Comparison tree", "changed":"File changed in comparison commit", "overlap":"Possible hunk overlaps", "analyze":"Analyze read-only", "browse_repo":"Select repository", "browse_patch":"Select patch", "close":"Close", "missing":"Enter a repository, patch, and full base commit ID.", "failed":"Analysis failed", "source":"Source", "sha":"Patch SHA256", "base_tree":"Base tree", "target_tree":"Target tree", "none":"not checked", "file":"File", "old":"Index old", "new":"Index new", "base_blob":"Base blob", "target_blob":"Target blob", "base_status":"Base match", "target_status":"Target match", "hunks":"Hunks", "warnings":"Notes", "readonly":"Read-only report: no checkout, apply, resolve, commit, or push.", "exact":"exact", "prefix":"prefix match", "mismatch":"mismatch", "missing_blob":"blob missing", "no_index":"no index", "absent":"expected absent", "not_checked":"not checked"},
    "it": {"title":"Patch Doctor – Analisi in sola lettura", "intro":"Esamina provenienza della patch, alberi base/target, hash index e hunk. Non applica né risolve nulla.", "repo":"Repository Git", "patch":"File patch", "file_filter":"Patch (*.patch *.diff);;Tutti i file (*)", "base":"Commit base (ID completo)", "target":"Commit target della patch (facoltativo, ID completo)", "comparison":"Commit di confronto (facoltativo, ID completo)", "comparison_tree":"Albero di confronto", "changed":"File modificato nel commit di confronto", "overlap":"Possibili sovrapposizioni di hunk", "analyze":"Analizza in sola lettura", "browse_repo":"Seleziona repository", "browse_patch":"Seleziona patch", "close":"Chiudi", "missing":"Indica repository, patch e ID completo del commit base.", "failed":"Analisi non riuscita", "source":"Origine", "sha":"SHA256 patch", "base_tree":"Albero base", "target_tree":"Albero target", "none":"non verificato", "file":"File", "old":"Index precedente", "new":"Index nuovo", "base_blob":"Blob base", "target_blob":"Blob target", "base_status":"Corrispondenza base", "target_status":"Corrispondenza target", "hunks":"Hunk", "warnings":"Note", "readonly":"Report di sola lettura: nessun checkout, apply, resolve, commit o push.", "exact":"esatto", "prefix":"prefisso corrispondente", "mismatch":"non corrisponde", "missing_blob":"blob mancante", "no_index":"nessun index", "absent":"assenza prevista", "not_checked":"non verificato"},
    "gr": {"title":"Patch Doctor – Ανάλυση μόνο για ανάγνωση", "intro":"Έλεγχος προέλευσης patch, δέντρων base/target, hash index και hunk. Δεν εφαρμόζεται ούτε επιλύεται τίποτα.", "repo":"Αποθετήριο Git", "patch":"Αρχείο patch", "file_filter":"Patch (*.patch *.diff);;Όλα τα αρχεία (*)", "base":"Commit βάσης (πλήρες ID)", "target":"Commit-στόχος patch (προαιρετικό, πλήρες ID)", "comparison":"Commit σύγκρισης (προαιρετικό, πλήρες ID)", "comparison_tree":"Δέντρο σύγκρισης", "changed":"Το αρχείο άλλαξε στο commit σύγκρισης", "overlap":"Πιθανές επικαλύψεις hunk", "analyze":"Ανάλυση μόνο για ανάγνωση", "browse_repo":"Επιλογή αποθετηρίου", "browse_patch":"Επιλογή patch", "close":"Κλείσιμο", "missing":"Δώστε αποθετήριο, patch και πλήρες ID commit βάσης.", "failed":"Η ανάλυση απέτυχε", "source":"Πηγή", "sha":"SHA256 patch", "base_tree":"Δέντρο βάσης", "target_tree":"Δέντρο στόχου", "none":"δεν ελέγχθηκε", "file":"Αρχείο", "old":"Παλαιό index", "new":"Νέο index", "base_blob":"Blob βάσης", "target_blob":"Blob στόχου", "base_status":"Ταίριασμα βάσης", "target_status":"Ταίριασμα στόχου", "hunks":"Hunk", "warnings":"Σημειώσεις", "readonly":"Αναφορά μόνο ανάγνωσης: χωρίς checkout, apply, resolve, commit ή push.", "exact":"ακριβές", "prefix":"ταιριάζει το πρόθεμα", "mismatch":"ασυμφωνία", "missing_blob":"λείπει blob", "no_index":"χωρίς index", "absent":"αναμενόταν απουσία", "not_checked":"δεν ελέγχθηκε"},
    "pl": {"title":"Patch Doctor – Analiza tylko do odczytu", "intro":"Sprawdź pochodzenie patcha, drzewa base/target, hashe index i hunki. Nic nie jest stosowane ani rozwiązywane.", "repo":"Repozytorium Git", "patch":"Plik patcha", "file_filter":"Patch (*.patch *.diff);;Wszystkie pliki (*)", "base":"Commit bazowy (pełny identyfikator)", "target":"Commit docelowy patcha (opcjonalny, pełny identyfikator)", "comparison":"Commit porównawczy (opcjonalny, pełny identyfikator)", "comparison_tree":"Drzewo porównawcze", "changed":"Plik zmieniony w commicie porównawczym", "overlap":"Możliwe nakładanie się hunków", "analyze":"Analizuj tylko do odczytu", "browse_repo":"Wybierz repozytorium", "browse_patch":"Wybierz patch", "close":"Zamknij", "missing":"Podaj repozytorium, patch i pełny identyfikator bazowego commita.", "failed":"Analiza nie powiodła się", "source":"Źródło", "sha":"SHA256 patcha", "base_tree":"Drzewo bazowe", "target_tree":"Drzewo docelowe", "none":"nie sprawdzono", "file":"Plik", "old":"Stary index", "new":"Nowy index", "base_blob":"Blob bazowy", "target_blob":"Blob docelowy", "base_status":"Zgodność bazy", "target_status":"Zgodność celu", "hunks":"Hunki", "warnings":"Uwagi", "readonly":"Raport tylko do odczytu: bez checkout, apply, resolve, commit ani push.", "exact":"dokładnie", "prefix":"zgodny prefiks", "mismatch":"niezgodność", "missing_blob":"brak bloba", "no_index":"brak index", "absent":"oczekiwany brak", "not_checked":"nie sprawdzono"},
    "tr": {"title":"Patch Doctor – Salt okunur analiz", "intro":"Yama kaynağını, base/target ağaçlarını, index hashlerini ve hunkları inceleyin. Hiçbir şey uygulanmaz veya çözülmez.", "repo":"Git deposu", "patch":"Yama dosyası", "file_filter":"Patch (*.patch *.diff);;Tüm dosyalar (*)", "base":"Base commit (tam kimlik)", "target":"Yama hedef commit (isteğe bağlı, tam kimlik)", "comparison":"Karşılaştırma commit (isteğe bağlı, tam kimlik)", "comparison_tree":"Karşılaştırma ağacı", "changed":"Dosya karşılaştırma commitinde değişti", "overlap":"Olası hunk örtüşmeleri", "analyze":"Salt okunur analiz et", "browse_repo":"Depo seç", "browse_patch":"Yama seç", "close":"Kapat", "missing":"Depo, yama ve tam base commit kimliğini girin.", "failed":"Analiz başarısız", "source":"Kaynak", "sha":"Yama SHA256", "base_tree":"Base ağacı", "target_tree":"Target ağacı", "none":"denetlenmedi", "file":"Dosya", "old":"Eski index", "new":"Yeni index", "base_blob":"Base blob", "target_blob":"Target blob", "base_status":"Base eşleşmesi", "target_status":"Target eşleşmesi", "hunks":"Hunklar", "warnings":"Notlar", "readonly":"Salt okunur rapor: checkout, apply, resolve, commit veya push yok.", "exact":"tam", "prefix":"önek eşleşmesi", "mismatch":"uyuşmuyor", "missing_blob":"blob eksik", "no_index":"index yok", "absent":"yokluğu bekleniyor", "not_checked":"denetlenmedi"},
}


from module_view_dialog import ModuleViewDialog


class PatchDoctorDialog(ModuleViewDialog):
    def __init__(self, parent=None, language="de", colors=None):
        super().__init__(parent)
        lang = str(language).strip().lower()[:2]
        self.language = "gr" if lang == "el" else (lang if lang in LANGUAGES else "en")
        self.colors = colors if isinstance(colors, dict) else {}
        self.setWindowTitle(self.t("title"))
        self.resize(1100, 760)
        layout = self.make_content()
        self.intro = QLabel(self.t("intro"))
        self.intro.setWordWrap(True)
        layout.addWidget(self.intro)
        form = QFormLayout()
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
        self.repository = QLineEdit()
        self.patch = QLineEdit()
        self.base_commit = QLineEdit()
        self.target_commit = QLineEdit()
        self.comparison_commit = QLineEdit()
        form.addRow(self.t("repo"), self._browse_row(self.repository, False))
        form.addRow(self.t("patch"), self._browse_row(self.patch, True))
        form.addRow(self.t("base"), self.base_commit)
        form.addRow(self.t("target"), self.target_commit)
        form.addRow(self.t("comparison"), self.comparison_commit)
        layout.addLayout(form)
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setMinimumHeight(140)
        self.output.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        layout.addWidget(self.output, 1)
        buttons = QHBoxLayout()
        self.analyze_button = icon_button("search", self.t("analyze"))
        self.analyze_button.setObjectName("patchDoctorAnalyze")
        self.close_button = icon_button("close", self.t("close"))
        self.close_button.setObjectName("patchDoctorClose")
        buttons.addWidget(self.analyze_button)
        buttons.addStretch(1)
        buttons.addWidget(self.close_button)
        layout.addLayout(buttons)
        self.analyze_button.clicked.connect(self.analyze)
        self.close_button.clicked.connect(self.close)
        bg = self.colors.get("bg", "#1D1D1D")
        fg = self.colors.get("fg", "#DFFF00")
        hover = self.colors.get("hover", "#BFFF00")
        window_bg = self.colors.get("window_bg", "#2F2F2F")
        self.setStyleSheet(f"""
            QDialog, QWidget#scrollBody {{ background-color: {window_bg}; color: {fg}; }}
            QLabel {{ color: {fg}; }}
            QLineEdit, QTextEdit {{ background-color: {bg}; color: {fg};
                border: 1px solid {hover}; border-radius: 6px; padding: 6px; }}
            QPushButton {{ color: {fg}; background-color: {bg};
                border: 1px solid {hover}; border-radius: 6px; padding: 7px 10px; }}
            QPushButton:hover {{ color: {window_bg}; background-color: {hover}; }}
        """)

    def t(self, key):
        return TEXT[self.language][key]

    def _browse_row(self, edit, file_mode):
        row = QHBoxLayout()
        row.addWidget(edit)
        button = icon_button("open", self.t("browse_patch" if file_mode else "browse_repo"))
        button.setToolTip(button.text())
        if file_mode:
            button.clicked.connect(self._choose_patch)
        else:
            button.clicked.connect(self._choose_repo)
        row.addWidget(button)
        return row

    def _choose_repo(self):
        value = QFileDialog.getExistingDirectory(self, self.t("browse_repo"), self.repository.text())
        if value:
            self.repository.setText(value)

    def _choose_patch(self):
        from paths import patch_selection_start
        from patch_names import EMU_FILTER
        value, _ = QFileDialog.getOpenFileName(
            self, self.t("browse_patch"), patch_selection_start(self.patch.text()),
            EMU_FILTER + self.t("file_filter"),
        )
        if value:
            self.patch.setText(value)

    def analyze(self):
        repo = self.repository.text().strip()
        patch = self.patch.text().strip()
        base = self.base_commit.text().strip()
        target = self.target_commit.text().strip() or None
        comparison = self.comparison_commit.text().strip() or None
        if not repo or not patch or not base:
            QMessageBox.information(self, self.t("title"), self.t("missing"))
            return
        try:
            report = inspect_patch(patch, repo, base, target, comparison)
        except PatchDoctorError as exc:
            QMessageBox.warning(self, self.t("failed"), diagnostic(self.language, str(exc)))
            return
        self.output.setPlainText(self._format(report))

    def _status(self, value):
        return {
            "exact": self.t("exact"), "prefix": self.t("prefix"),
            "mismatch": self.t("mismatch"), "missing": self.t("missing_blob"),
            "no-index": self.t("no_index"), "expected-absent": self.t("absent"),
            "not-checked": self.t("not_checked"),
        }.get(value, value)

    def _format(self, report):
        lines = [
            self.t("readonly"),
            f"{self.t('source')}: {diagnostic(self.language, report.source)}",
            f"{self.t('repo')}: {report.repository}",
            f"{self.t('sha')}: {report.patch_sha256}",
            f"{self.t('base')}: {report.base_commit}",
            f"{self.t('base_tree')}: {report.base_tree}",
        ]
        if report.target_commit:
            lines.extend((f"{self.t('target')}: {report.target_commit}",
                          f"{self.t('target_tree')}: {report.target_tree}"))
        else:
            lines.append(f"{self.t('target_tree')}: {self.t('none')}")
        if report.comparison_commit:
            lines.extend((f"{self.t('comparison')}: {report.comparison_commit}",
                          f"{self.t('comparison_tree')}: {report.comparison_tree}"))
        else:
            lines.append(f"{self.t('comparison_tree')}: {self.t('none')}")
        lines.append("")
        for finding in report.files:
            lines.extend((f"{self.t('file')}: {finding.path}",
                          f"  {self.t('base_status')}: {self._status(finding.base_match)}",
                          f"  {self.t('old')}: {finding.index_old or self.t('no_index')}",
                          f"  {self.t('base_blob')}: {finding.base_blob or self.t('none')}",
                          f"  {self.t('target_status')}: {self._status(finding.target_match)}",
                          f"  {self.t('new')}: {finding.index_new or self.t('no_index')}",
                          f"  {self.t('target_blob')}: {finding.target_blob or self.t('none')}",
                          f"  {self.t('hunks')}: {len(finding.hunk_headers)}",
                          f"  {self.t('changed')}: {diagnostic(self.language, 'yes' if finding.comparison_changed else 'no') if report.comparison_commit else self.t('not_checked')}",
                          f"  {self.t('overlap')}: {len(finding.overlap_hunks)}"))
            for item in finding.overlap_hunks:
                patch, _, other = item.removeprefix("patch ").partition(" overlaps comparison ")
                template = diagnostic(self.language, "patch {patch} overlaps comparison {other}")
                lines.append(f"    {self.t('overlap')}: " + template.format(patch=patch, other=other))
            for line in finding.hunk_preview.splitlines():
                lines.append(diagnostic(self.language, line) if line == "[preview truncated]" else line)
            lines.append("")
        lines.append(self.t("warnings") + ":")
        lines.extend(f"• {diagnostic(self.language, warning)}" for warning in report.warnings)
        return "\n".join(lines)
