"""OSCam Patch Diff Viewer - DE / EN / IT / GR / PL / TR."""

from button_icons import icon_button

import os
import html
import difflib
import subprocess

from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QTabWidget, QWidget, QLabel, QLineEdit, QPushButton,
    QFileDialog, QTextBrowser, QMessageBox
)


from gui_screen_fit import ScreenDialog


class PatchDiffViewer(ScreenDialog):

    def __init__(self, parent=None, language="de"):
        super().__init__(parent)
        normalized_language = str(language).strip().lower()[:2]
        if normalized_language == "el":
            normalized_language = "gr"
        self.lang = normalized_language if normalized_language in ("de", "en", "it", "gr", "pl", "tr", "es", "pt") else "en"
        self.report = ""
        self.resize(1000, 700)
        self.build_ui()
        self.translate_ui()
        self.working_tree(normalized_language)
        from system_tools import style_tools
        self.setProperty('receiverLayout',True)
        style_tools(parent or self,self)
        self._settings = QSettings("speedy005", "OSCamPatchManager")
        saved = self._settings.value("patch_diff/geometry")
        if saved:
            try:
                self.center_on_show = not self.restoreGeometry(saved)
            except (TypeError, RuntimeError):
                self.center_on_show = True
        self.finished.connect(self._save_geometry)

    def _save_geometry(self, _result):
        self._settings.setValue("patch_diff/geometry", self.saveGeometry())
        self._settings.sync()

    def t(self, de, en):
        translations = {
            'Patch A:': {'en': 'Patch A:', 'it': 'Patch A:', 'gr': 'Patch A:', 'pl': 'Patch A:', 'tr': 'Yama A:'},
             'Patch B:': {'en': 'Patch B:', 'it': 'Patch B:', 'gr': 'Patch B:', 'pl': 'Patch B:', 'tr': 'Yama B:'},
             'Repository:': {'en': 'Repository:',
                             'it': 'Repository:',
                             'gr': 'Αποθετήριο:',
                             'pl': 'Repozytorium:',
                             'tr': 'Depo:'},
             'Commit / Branch A:': {'en': 'Commit / Branch A:',
                                    'it': 'Commit / Branch A:',
                                    'gr': 'Commit / Κλάδος A:',
                                    'pl': 'Commit / Gałąź A:',
                                    'tr': 'Commit / Dal A:'},
             'Commit / Branch B:': {'en': 'Commit / Branch B:',
                                    'it': 'Commit / Branch B:',
                                    'gr': 'Commit / Κλάδος B:',
                                    'pl': 'Commit / Gałąź B:',
                                    'tr': 'Commit / Dal B:'},
             'Patch (*.patch *.diff);;Alle Dateien (*)': {'en': 'Patch (*.patch *.diff);;All files (*)',
                                                          'it': 'Patch (*.patch *.diff);;Tutti i file (*)',
                                                          'gr': 'Patch (*.patch *.diff);;Όλα τα αρχεία (*)',
                                                          'pl': 'Patch (*.patch *.diff);;Wszystkie pliki (*)',
                                                          'tr': 'Yama (*.patch *.diff);;Tüm dosyalar (*)'},
            "Bitte zwei vorhandene Patch-Dateien auswählen.": {
                "en": "Please select two existing patch files.",
                "it": "Seleziona due file patch esistenti.",
                "gr": "Επιλέξτε δύο υπάρχοντα αρχεία patch.",
                "pl": "Wybierz dwa istniejące pliki patch.",
                "tr": "Lütfen mevcut iki yama dosyası seçin.",
            },
            "Repository und beide Commits/Branches angeben.": {
                "en": "Enter the repository and both commits/branches.",
                "it": "Inserisci il repository e entrambi i commit/branch.",
                "gr": "Εισαγάγετε το αποθετήριο και τα δύο commit/branch.",
                "pl": "Podaj repozytorium oraz oba commity/branche.",
                "tr": "Depoyu ve her iki commit/branch bilgisini girin.",
            },
            "Git-Vergleich fehlgeschlagen:\\n": {
                "en": "Git comparison failed:\\n",
                "it": "Confronto Git non riuscito:\\n",
                "gr": "Η σύγκριση Git απέτυχε:\\n",
                "pl": "Porównanie Git nie powiodło się:\\n",
                "tr": "Git karşılaştırması başarısız oldu:\\n",
            },
            "Keine Unterschiede gefunden.": {
                "en": "No differences found.",
                "it": "Nessuna differenza trovata.",
                "gr": "Δεν βρέθηκαν διαφορές.",
                "pl": "Nie znaleziono różnic.",
                "tr": "Fark bulunamadı.",
            },
            "Bitte zuerst einen Vergleich ausführen.": {
                "en": "Please run a comparison first.",
                "it": "Esegui prima un confronto.",
                "gr": "Εκτελέστε πρώτα μια σύγκριση.",
                "pl": "Najpierw uruchom porównanie.",
                "tr": "Lütfen önce bir karşılaştırma yapın.",
            },
            "HTML-Bericht speichern": {
                "en": "Save HTML report",
                "it": "Salva rapporto HTML",
                "gr": "Αποθήκευση αναφοράς HTML",
                "pl": "Zapisz raport HTML",
                "tr": "HTML raporunu kaydet",
            },
            "Gespeichert: ": {
                "en": "Saved: ",
                "it": "Salvato: ",
                "gr": "Αποθηκεύτηκε: ",
                "pl": "Zapisano: ",
                "tr": "Kaydedildi: ",
            },
            "Patch vergleichen": {
                "en": "Compare patches",
                "it": "Confronta patch",
                "gr": "Σύγκριση patch",
                "pl": "Porównaj patche",
                "tr": "Yamaları karşılaştır",
            },
            "Patch-Datei auswählen": {
                "en": "Select patch file",
                "it": "Seleziona file patch",
                "gr": "Επιλογή αρχείου patch",
                "pl": "Wybierz plik patch",
                "tr": "Yama dosyası seç",
            },
            "Git-Repository auswählen": {
                "en": "Select Git repository",
                "it": "Seleziona repository Git",
                "gr": "Επιλογή αποθετηρίου Git",
                "pl": "Wybierz repozytorium Git",
                "tr": "Git deposu seç",
            },
        }
        import re
        stats = re.fullmatch(
            r"Dateien: (\d+) \| Hinzugefügt: (\d+) \| Entfernt: (\d+)",
            de
        )
        if stats:
            files, added, removed = stats.groups()
            templates = {
                "de": "Dateien: {} | Hinzugefügt: {} | Entfernt: {}",
                "en": "Files: {} | Added: {} | Removed: {}",
                "it": "File: {} | Aggiunti: {} | Rimossi: {}",
                "gr": "Αρχεία: {} | Προστέθηκαν: {} | Αφαιρέθηκαν: {}",
                "pl": "Pliki: {} | Dodano: {} | Usunięto: {}",
                "tr": "Dosyalar: {} | Eklenen: {} | Kaldırılan: {}",
            }
            return templates.get(self.lang, templates["en"]).format(
                files, added, removed
            )
        return de if self.lang == "de" else translations.get(de, {}).get(self.lang, en)

    def build_ui(self):
        layout = self.make_content()

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # PATCH DATEIEN
        patch_tab = QWidget()
        patch_layout = QVBoxLayout(patch_tab)
        patch_form = QFormLayout()

        self.patch_a = QLineEdit()
        self.patch_b = QLineEdit()

        patch_form.addRow(self.t("Patch A:", "Patch A:"), self.file_row(self.patch_a))
        patch_form.addRow(self.t("Patch B:", "Patch B:"), self.file_row(self.patch_b))
        patch_layout.addLayout(patch_form)

        self.patch_button = icon_button('open')
        self.patch_button.clicked.connect(self.compare_patches)
        patch_layout.addWidget(self.patch_button)

        self.tabs.addTab(patch_tab, "")

        # GIT COMMITS
        git_tab = QWidget()
        git_layout = QVBoxLayout(git_tab)
        git_form = QFormLayout()

        self.repo = QLineEdit()
        self.commit_a = QLineEdit()
        self.commit_b = QLineEdit()

        git_form.addRow(self.t("Repository:", "Repository:"), self.repo_row())
        git_form.addRow(self.t("Commit / Branch A:", "Commit / Branch A:"), self.commit_a)
        git_form.addRow(self.t("Commit / Branch B:", "Commit / Branch B:"), self.commit_b)

        git_layout.addLayout(git_form)

        self.git_button = icon_button('branch')
        self.git_button.clicked.connect(self.compare_commits)
        git_layout.addWidget(self.git_button)

        self.tabs.addTab(git_tab, "")

        self.status = QLabel()
        layout.addWidget(self.status)

        self.output = QTextBrowser()
        self.output.setStyleSheet(
            "QTextBrowser {background:#111820;color:#e6edf3;"
            "border:1px solid #39434d;font-family:Consolas;}"
        )
        layout.addWidget(self.output, 1)

        buttons = QHBoxLayout()
        buttons.addStretch()

        self.export_button = icon_button('download')
        self.export_button.clicked.connect(self.export_html)

        self.close_button = icon_button('close')
        self.close_button.clicked.connect(self.close)

        buttons.addWidget(self.export_button)
        buttons.addWidget(self.close_button)
        layout.addLayout(buttons)

    def file_row(self, edit):
        widget = QWidget()
        row = QHBoxLayout(widget)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(edit)

        button = icon_button("open")
        button.setFixedWidth(40)
        button.setToolTip(self.t("Patch-Datei auswählen", "Select patch file"))
        button.setAccessibleName(button.toolTip())
        button.clicked.connect(lambda: self.choose_file(edit))
        row.addWidget(button)
        return widget

    def repo_row(self):
        widget = QWidget()
        row = QHBoxLayout(widget)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(self.repo)

        button = icon_button("open")
        button.setFixedWidth(40)
        button.setToolTip(self.t("Git-Repository auswählen", "Select Git repository"))
        button.setAccessibleName(button.toolTip())
        button.clicked.connect(self.choose_repo)
        row.addWidget(button)
        return widget

    def choose_file(self, edit):
        from paths import patch_selection_start
        from patch_names import EMU_FILTER
        path, _ = QFileDialog.getOpenFileName(
            self,
            self.t("Patch-Datei auswählen", "Select patch file"),
            patch_selection_start(edit.text()),
            EMU_FILTER + self.t("Patch (*.patch *.diff);;Alle Dateien (*)", "Patch (*.patch *.diff);;All files (*)")
        )
        if path:
            edit.setText(path)

    def choose_repo(self):
        path = QFileDialog.getExistingDirectory(
            self, self.t("Git-Repository auswählen", "Select Git repository"),
            self.repo.text() or os.path.dirname(os.path.realpath(__file__))
        )
        if path:
            self.repo.setText(path)

    def compare_patches(self):
        a = self.patch_a.text().strip()
        b = self.patch_b.text().strip()

        if not os.path.isfile(a) or not os.path.isfile(b):
            self.error(self.t(
                "Bitte zwei vorhandene Patch-Dateien auswählen.",
                "Please select two existing patch files."
            ))
            return

        try:
            with open(a, encoding="utf-8", errors="replace") as f:
                old = f.readlines()
            with open(b, encoding="utf-8", errors="replace") as f:
                new = f.readlines()

            diff = list(difflib.unified_diff(
                old, new,
                fromfile=os.path.basename(a),
                tofile=os.path.basename(b),
                lineterm=""
            ))

            added = sum(x.startswith("+") and not x.startswith("+++")
                        for x in diff)
            removed = sum(x.startswith("-") and not x.startswith("---")
                          for x in diff)

            self.show_diff(diff, 1, added, removed)

        except Exception as exc:
            self.error(str(exc))

    def git(self, args):
        result = subprocess.run(
            ["git", "-C", self.repo.text().strip(), *args],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace"
        )
        if result.returncode:
            raise RuntimeError(result.stderr.strip() or result.stdout.strip())
        return result.stdout

    def compare_commits(self):
        repo = self.repo.text().strip()
        a = self.commit_a.text().strip()
        b = self.commit_b.text().strip()

        if not os.path.isdir(repo) or not a or not b:
            self.error(self.t(
                "Repository und beide Commits/Branches angeben.",
                "Enter the repository and both commits/branches."
            ))
            return

        try:
            self.git(["rev-parse", "--verify", a + "^{commit}"])
            self.git(["rev-parse", "--verify", b + "^{commit}"])

            diff = self.git([
                "diff", "--no-ext-diff", "--no-color",
                "--find-renames", a, b, "--"
            ])

            files = self.git([
                "diff", "--name-only", a, b, "--"
            ]).splitlines()

            stats = self.git(["diff", "--numstat", a, b, "--"])

            added = removed = 0
            for line in stats.splitlines():
                parts = line.split("\t")
                if len(parts) >= 2:
                    try:
                        added += int(parts[0])
                        removed += int(parts[1])
                    except ValueError:
                        pass

            self.show_diff(diff.splitlines(), len(files), added, removed)

        except Exception as exc:
            self.error(
                self.t("Git-Vergleich fehlgeschlagen:\n",
                       "Git comparison failed:\n") + str(exc)
            )

    def show_diff(self, lines, files, added, removed):
        output = []

        for line in lines:
            safe = html.escape(line or " ")

            if line.startswith(("+++", "---", "@@", "diff ", "index ")):
                css = "header"
            elif line.startswith("+"):
                css = "added"
            elif line.startswith("-"):
                css = "removed"
            else:
                css = "normal"

            output.append(f'<div class="{css}">{safe}</div>')

        if not output:
            output.append(self.t(
                "Keine Unterschiede gefunden.",
                "No differences found."
            ))

        self.report = """
        <!DOCTYPE html>
        <html><head><meta charset="utf-8">
        <style>
        body {background:#111820;color:#e6edf3;font-family:Consolas,monospace}
        div {white-space:pre-wrap}
        .added {color:#7ee787;background:#14251b}
        .removed {color:#ff7b72;background:#2b1719}
        .header {color:#79c0ff;font-weight:bold}
        </style></head><body>
        """ + "\n".join(output) + "</body></html>"

        self.output.setHtml(self.report)

        self.status.setText(self.t(
            f"Dateien: {files} | Hinzugefügt: {added} | Entfernt: {removed}",
            f"Files: {files} | Added: {added} | Removed: {removed}"
        ))

    def export_html(self):
        if not self.report:
            self.error(self.t(
                "Bitte zuerst einen Vergleich ausführen.",
                "Please run a comparison first."
            ))
            return

        path, _ = QFileDialog.getSaveFileName(
            self, self.t("HTML-Bericht speichern", "Save HTML report"),
            "patch_diff_report.html", "HTML (*.html)"
        )

        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(self.report)
                self.status.setText(
                    self.t("Gespeichert: ", "Saved: ") + path
                )
            except Exception as exc:
                self.error(str(exc))

    def error(self, message):
        QMessageBox.warning(
            self, self.t("Patch vergleichen", "Compare patches"), message
        )

    def translate_ui(self):
        ui = {
            "de": {
                "title": "OSCam Patch-Diff-Viewer",
                "patch_tab": "Patch-Dateien vergleichen",
                "git_tab": "Git-Commits vergleichen",
                "patch_button": "PATCHES VERGLEICHEN",
                "git_button": "COMMITS VERGLEICHEN",
                "export": "HTML-BERICHT EXPORTIEREN",
                "close": "SCHLIESSEN",
                "status": "Zwei Patch-Dateien oder Git-Commits vergleichen.",
            },
            "en": {
                "title": "OSCam Patch Diff Viewer",
                "patch_tab": "Compare patch files",
                "git_tab": "Compare Git commits",
                "patch_button": "COMPARE PATCHES",
                "git_button": "COMPARE COMMITS",
                "export": "EXPORT HTML REPORT",
                "close": "CLOSE",
                "status": "Compare two patch files or Git commits.",
            },
            "it": {
                "title": "Visualizzatore differenze patch OSCam",
                "patch_tab": "Confronta file patch",
                "git_tab": "Confronta commit Git",
                "patch_button": "CONFRONTA PATCH",
                "git_button": "CONFRONTA COMMIT",
                "export": "ESPORTA RAPPORTO HTML",
                "close": "CHIUDI",
                "status": "Confronta due file patch o commit Git.",
            },
            "gr": {
                "title": "Προβολή διαφορών patch OSCam",
                "patch_tab": "Σύγκριση αρχείων patch",
                "git_tab": "Σύγκριση Git commit",
                "patch_button": "ΣΥΓΚΡΙΣΗ PATCH",
                "git_button": "ΣΥΓΚΡΙΣΗ COMMIT",
                "export": "ΕΞΑΓΩΓΗ ΑΝΑΦΟΡΑΣ HTML",
                "close": "ΚΛΕΙΣΙΜΟ",
                "status": "Συγκρίνετε δύο αρχεία patch ή Git commit.",
            },
            "pl": {
                "title": "Przeglądarka różnic patch OSCam",
                "patch_tab": "Porównaj pliki patch",
                "git_tab": "Porównaj commity Git",
                "patch_button": "PORÓWNAJ PATCHE",
                "git_button": "PORÓWNAJ COMMITY",
                "export": "EKSPORTUJ RAPORT HTML",
                "close": "ZAMKNIJ",
                "status": "Porównaj dwa pliki patch lub commity Git.",
            },
            "tr": {
                "title": "OSCam Yama Fark Görüntüleyici",
                "patch_tab": "Yama dosyalarını karşılaştır",
                "git_tab": "Git commit'lerini karşılaştır",
                "patch_button": "YAMALARI KARŞILAŞTIR",
                "git_button": "COMMIT'LERİ KARŞILAŞTIR",
                "export": "HTML RAPORUNU DIŞA AKTAR",
                "close": "KAPAT",
                "status": "İki yama dosyasını veya Git commit'ini karşılaştırın.",
            },
        }
        ui['es']=dict(title='Comparador de parches OSCam',patch_tab='Comparar parches',git_tab='Comparar commits',
                      patch_button='COMPARAR PARCHES',git_button='COMPARAR COMMITS',export='EXPORTAR HTML',
                      close='CERRAR',status='Comparar dos parches o commits de Git.')
        ui['pt']=dict(title='Comparador de patches OSCam',patch_tab='Comparar patches',git_tab='Comparar commits',
                      patch_button='COMPARAR PATCHES',git_button='COMPARAR COMMITS',export='EXPORTAR HTML',
                      close='FECHAR',status='Comparar dois patches ou commits do Git.')
        t = ui.get(self.lang, ui["en"])
        self.setWindowTitle(t["title"])
        self.tabs.setTabText(0, t["patch_tab"])
        self.tabs.setTabText(1, t["git_tab"])
        self.patch_button.setText(t["patch_button"])
        self.git_button.setText(t["git_button"])
        self.export_button.setText(t["export"])
        self.close_button.setText(t["close"])
        self.status.setText(t["status"])

    def working_tree(self, language):
        from PyQt6.QtWidgets import QComboBox
        from cam_text import TEXT
        from center_layout import ActionGrid
        from pathlib import Path
        import auto_diff
        t=TEXT.get(language,TEXT['en'])
        page=QWidget()
        layout=QVBoxLayout(page)
        self.work_path=QLineEdit()
        mode=QComboBox()
        mode.addItems([t['working343']+' ↔ Index','Index ↔ HEAD',t['working343']+' ↔ HEAD'])
        layout.addWidget(self.work_path)
        layout.addWidget(mode)
        pick=QPushButton(t['repo343'])
        extra=QPushButton(t['new343'])
        show=QPushButton(t['preview343'])
        write=QPushButton(t['export343'])
        layout.addWidget(ActionGrid([pick,extra,show,write],2))
        self.tabs.addTab(page,'Auto-Diff')
        self.auto_review=None
        self.auto_extra=()
        write.setEnabled(False)

        def clear(*_):
            self.auto_review=None
            self.auto_extra=()
            write.setEnabled(False)
            extra.setEnabled(mode.currentIndex()!=1)
            extra.setText(t['new343'])
            self.output.clear()
            self.report=''

        def choose():
            path=QFileDialog.getExistingDirectory(self,pick.text(),self.work_path.text())
            if path:
                self.work_path.setText(path)

        def include():
            root=Path(self.work_path.text())
            clear()
            if not root.is_absolute() or not root.is_dir():
                self.status.setText(t['git343'])
                return
            names,_=QFileDialog.getOpenFileNames(self,t['new343'],str(root))
            try:
                self.auto_extra=tuple(Path(n).relative_to(root).as_posix() for n in names)
            except ValueError:
                self.status.setText(t['reject343'])
                return
            extra.setText(f"{t['new343']} ({len(names)})")

        def perform(export):
            from datetime import datetime
            from secrets import token_hex
            from hashlib import sha256
            try:
                if export:
                    current=self.auto_review
                    if not current:
                        return
                    folder=QFileDialog.getExistingDirectory(self,t['export343'])
                    if not folder or self.auto_review!=current:
                        return
                    dest=Path(folder)/('diff-'+current.head[:10]+'-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+token_hex(5)+'.patch')
                    from receiver_dialog import ask
                    self.LANG=language if language in TEXT else 'en'
                    if ask(self,t['export343'],dest.name+'\nSHA-256 '+sha256(current.data).hexdigest()):
                        auto_diff.save(current,dest)
                        clear()
                        self.status.setText(t['done']+' · '+dest.name)
                else:
                    write.setEnabled(False)
                    self.auto_review=None
                    self.output.clear()
                    result=auto_diff.preview(self.work_path.text(),mode.currentIndex(),self.auto_extra)
                    self.auto_review=result
                    summary=[line for line in result.data.decode().splitlines() if line.startswith(('diff --git ','new file mode ','deleted file mode '))]
                    self.output.setPlainText(mode.currentText()+'\nHEAD '+result.head+'\nIndex SHA-256 '+result.index+
                                             '\n'+'\n'.join(summary)+'\n\n'+result.data.decode())
                    self.status.setText('✓ git apply --check · '+str(len(result.data))+' B')
                    write.setEnabled(True)
            except auto_diff.Problem as exc:
                clear()
                self.status.setText(t[str(exc)])
            except (OSError,ValueError,subprocess.SubprocessError):
                clear()
                self.status.setText(t['save_error' if export else 'git343'])

        def switch(index):
            if index==2 or self.auto_review is not None:
                clear()
                self.status.setText(t['preview343'] if index==2 else '')
            self.export_button.setVisible(index!=2)
        self.work_path.textChanged.connect(clear)
        mode.currentIndexChanged.connect(clear)
        pick.clicked.connect(choose)
        extra.clicked.connect(include)
        show.clicked.connect(lambda:perform(False))
        write.clicked.connect(lambda:perform(True))
        self.tabs.currentChanged.connect(switch)
