"""Nonblocking builder front end shared by Windows/WSL and Linux."""
import os
from pathlib import Path
import re
import shutil
import sys
from PyQt6.QtCore import QProcess, QUrl, Qt
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (QFileDialog, QGridLayout, QLabel, QLineEdit, QPlainTextEdit,
                             QProgressBar, QPushButton)
from gui_screen_fit import AdaptiveDialog, usable_size
from system_tools import style_tools
from cam_text import TEXT
from multi_text import TEXT as LABELS
from button_icons import icon_button
from center_layout import configure_window
import multi_build


def command(action, paths):
    script = str(Path(multi_build.__file__).resolve())
    args = [action, *(value or "-" for value in paths)]
    if os.name == "nt":
        wsl = shutil.which("wsl.exe")
        if not wsl:
            raise FileNotFoundError("WSL")
        return [wsl, "--exec", "sh", "-ec",
                'p=$(wslpath -a "$1"); shift; exec python3 -I -u "$p" "$@"',
                "builder", script, *args]
    return [sys.executable, "-I", "-u", script, *args]


class Builder(AdaptiveDialog):
    def __init__(self, owner, parent):
        super().__init__(owner)
        self.setParent(parent, self.windowFlags())
        self.interface_scale = getattr(owner, "interface_scale", None)
        self.LANG = owner.LANG
        self.t = {**TEXT[self.LANG], **LABELS[self.LANG]}
        self.setWindowTitle("OSCam · "+self.t["title"])
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
        self.setSizeGripEnabled(True)
        self.program = owner.app_paths.install_dir.resolve()
        self.output = None
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.proc.readyReadStandardOutput.connect(self.drain)
        self.proc.finished.connect(self.finished)
        self.proc.errorOccurred.connect(lambda _: self.log.appendPlainText(self.t["failed"]+" · "+self.proc.errorString()))
        self.proc.stateChanged.connect(self.refresh)
        layout = self.make_content()
        self.body.setObjectName("camPage")
        self.guide = icon_button("help", self.t["help"])
        self.guide.setAutoDefault(False)
        self.guide.setToolTip(self.t["help"]+" (F1)")
        self.guide.setShortcut("F1")
        self.guide.clicked.connect(self.show_help)
        layout.addWidget(self.guide)
        self.warning = QLabel("⚠ "+self.t["warning"]+" · OpenSSL\nMipsel 1.0.0k · SH4 0.9.8 · GigaBlue 3.2.6")
        self.warning.setWordWrap(True)
        self.warning.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.warning)
        self.grid = QGridLayout()
        self.grid.setHorizontalSpacing(10)
        self.grid.setVerticalSpacing(6)
        layout.addLayout(self.grid)
        self.paths = {}
        self.buttons = {}
        for variant in [*multi_build.VARIANTS, multi_build.GIGA_VARIANT]:
            arch, mode = variant.split("-", 1)
            self.t[variant] = arch+" · "+self.t["static" if mode == "Static" else "dynamic"]
        self.rows = []
        for key in ("workspace", "source", "tools"):
            edit = self.paths[key] = QLineEdit()
            edit.setAccessibleName(self.t[key])
            edit.setMinimumWidth(120)
            edit.setReadOnly(key == "source")
            edit.textChanged.connect(edit.setToolTip)
            self.rows.append([self.button(key), edit])
        self.rows.append([self.button("check"), self.button("install")])
        for arch in multi_build.TARGETS:
            self.rows.append([self.button(name) for name in multi_build.VARIANTS if name.startswith(arch)])
        self.t["install_giga"] = "GigaBlue · "+self.t["install"]
        self.rows.extend([[self.button("all")], [self.button("install_giga")],
                          [self.button(multi_build.GIGA_VARIANT)], [self.button("open"), self.button("export")],
                          [self.button("stop"), self.button("close")]])
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        layout.addWidget(self.progress)
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setAccessibleName(self.t["build_log"])
        self.log.setMaximumBlockCount(4000)
        self.log.setMinimumHeight(100)
        layout.addWidget(self.log, 1)
        style_tools(owner, self)
        for button in self.buttons.values():
            button.ensurePolished()
            button.setMinimumSize(button.sizeHint())
        self.columns = 0
        self.arrange()
        self.fit_content(870, 680)
        for button in self.buttons.values():
            button.setMinimumSize(button.sizeHint())
        self.arrange()
        self.prefs = None
        config = getattr(owner.app_paths, "config_dir", None)
        if config and not Path(config).resolve().is_relative_to(self.program):
            from PyQt6.QtCore import QSettings
            self.prefs = QSettings(str(Path(config)/"multi-builder.ini"), QSettings.Format.IniFormat)
            for key, field in self.paths.items():
                field.setText(self.prefs.value(key, "", type=str))
                field.textChanged.connect(lambda text, name=key: self.prefs.setValue(name, text))
            from PyQt6.QtCore import QSize
            size = self.prefs.value("windowSize")
            if isinstance(size, QSize) and not size.isEmpty():
                self.resize(size.boundedTo(usable_size(self.screen().availableGeometry())))
                self.arrange()
        self.paths["workspace"].textChanged.connect(self.workspace_changed)
        self.refresh()

    def workspace_changed(self):
        self.output = None
        self.refresh()

    def hideEvent(self, event):
        if self.prefs is not None:
            size = self.normalGeometry().size() if self.isMaximized() else self.size()
            if not size.isEmpty():
                self.prefs.setValue("windowSize", size)
                self.prefs.sync()
        super().hideEvent(event)

    def workspace_path(self, value):
        from custom_build import directory
        from receiver_dialog import ask
        path = Path(value) if value else Path.home() / "OSCam-Builder"
        if not path.is_absolute() or ".." in path.parts:
            raise ValueError(self.t["workspace"])
        if not path.exists():
            parent = directory(path.parent, self.program)
            target = parent / path.name
            if target.is_symlink() or target.is_relative_to(self.program):
                raise ValueError(self.t["workspace"])
            if not ask(self, self.t["create_workspace"], str(target)):
                return None
            if directory(path.parent, self.program) != parent:
                raise ValueError(self.t["workspace"])
            target.mkdir(mode=0o700)
            path = target
        result = directory(path, self.program)
        self.paths["workspace"].setText(str(result))
        return result

    def show_help(self):
        dialog = AdaptiveDialog(self)
        configure_window(dialog, "help")
        dialog.setWindowTitle(self.t["help"])
        content = dialog.make_content()
        text = QPlainTextEdit()
        text.setReadOnly(True)
        text.setPlainText("\n\n".join(f"{i}. {self.t['step'+str(i)]}" for i in range(1, 4))+"\n\n"+self.t["feedback"])
        content.addWidget(text, 1)
        close = icon_button("close", self.t["close"])
        close.clicked.connect(dialog.accept)
        content.addWidget(close)
        style_tools(self, dialog)
        dialog.fit_content(620, 420)
        dialog.exec()
        dialog.deleteLater()

    def button(self, key):
        btn = self.buttons[key] = QPushButton(self.t[key])
        btn.setToolTip(btn.text())
        btn.setObjectName(key)
        btn.setAutoDefault(False)
        btn.clicked.connect(lambda: self.act(key))
        return btn

    def arrange(self):
        widest = max(w.minimumWidth() for row in self.rows if len(row)>1 for w in row)
        cols = 2 if self.width() >= 2 * widest + 64 else 1
        if self.columns == cols:
            return
        self.columns = cols
        while self.grid.count():
            self.grid.takeAt(0)
        index = 0
        for row in self.rows:
            for j, widget in enumerate(row):
                self.grid.addWidget(widget, index+j//cols, j%cols, 1, cols if len(row)==1 else 1)
            index += (len(row)+cols-1)//cols

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "columns"):
            self.arrange()

    def busy(self):
        return self.proc.state() != QProcess.ProcessState.NotRunning

    def reject(self):
        if not self.busy():
            super().reject()

    def closeEvent(self, event):
        if self.busy():
            event.ignore()
        else:
            super().closeEvent(event)

    def refresh(self, *_):
        for key, btn in self.buttons.items():
            ready = key not in ("open", "export") or self.output is not None
            btn.setEnabled(self.busy() if key == "stop" else ready and not self.busy())
        for edit in self.paths.values():
            edit.setEnabled(not self.busy())

    def drain(self, final=False):
        self.pending += bytes(self.proc.readAllStandardOutput())
        lines = self.pending.split(b"\n")
        self.pending = lines.pop()
        if final and self.pending:
            lines.append(self.pending)
            self.pending = b""
        for raw in lines:
            line = raw.decode("utf8", "replace").rstrip()
            if re.fullmatch(r"@progress [0-9]{1,3}", line):
                self.progress.setValue(int(line.split()[1]))
            elif re.fullmatch(r"@output Binaries-[a-zA-Z0-9_-]+", line):
                self.output = self.workspace/line.split()[1]
                self.log.appendPlainText(str(self.output))
            elif re.fullmatch(r"@tools SDK-GB-[a-zA-Z0-9_-]+", line):
                # The optional SDK is discovered by workspace without replacing the selected standard SDK.
                self.log.appendPlainText(str(self.workspace/line.split()[1]))
            elif re.fullmatch(r"@tools SDK-[a-zA-Z0-9_-]+", line):
                self.paths["tools"].setText(str(self.workspace/line.split()[1]))
                self.log.appendPlainText(self.paths["tools"].text())
            elif line.startswith("@error "):
                key, _, rest = line[7:].partition(" ")
                variant, _, detail = rest.partition(" ")
                label = self.t[variant] if variant in self.buttons else ""
                self.log.appendPlainText(" · ".join(filter(None, (self.t.get(key, self.t["failed"]), label, detail))))
            else:
                marker, _, detail = line.partition(" ")
                if marker in (">>>", "OK") and detail in self.buttons:
                    line = self.t["start" if marker == ">>>" else "done"]+" · "+self.t[detail]
                elif re.fullmatch(r"(ARM|Mipsel|SH4) ELF32 LE (Static|Non-Static) [0-9a-f]{64}", line):
                    line = line.replace("Non-Static", self.t["dynamic"]).replace("Static", self.t["static"])
                self.log.appendPlainText(line)

    def finished(self, code, status):
        self.drain(True)
        state = "cancelled" if code == 130 else "done" if code == 0 and status == QProcess.ExitStatus.NormalExit else "failed"
        self.log.appendPlainText(self.t[state]+" · "+self.t["exit_code"]+" · "+str(code))
        self.refresh()

    def act(self, key):
        from receiver_dialog import ask
        from custom_build import directory
        try:
            if key == "stop":
                self.proc.write(b"cancel\n")
                return
            if self.busy():
                return
            if key == "close":
                self.reject()
                return
            if key in self.paths:
                field = self.paths[key]
                name = QFileDialog.getExistingDirectory(self, self.t[key], field.text())
                if name:
                    field.setText(str(directory(name, self.program)))
                    if key == "workspace":
                        self.output = None
                        self.refresh()
                return
            if key == "open":
                QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.output)))
                return
            if key == "export":
                path = QFileDialog.getSaveFileName(self, self.t[key], str(self.output)+".zip", "ZIP (*.zip)")[0]
                if path:
                    multi_build.export(self.output, Path(path))
                    self.log.appendPlainText(path)
                return
            paths = [edit.text() for edit in self.paths.values()]
            if paths[1] and key in ("check","all",multi_build.GIGA_VARIANT,*multi_build.VARIANTS):
                from multi_conflicts import warnings
                alerts=warnings(paths[1],self.t)
                if alerts:
                    self.log.appendPlainText(self.t["conflicts"]+"\n"+"\n".join(alerts))
                    if key!="check" and not ask(self,self.t["conflicts"],
                            "\n".join(alerts[:4])+"\n\n"+self.t["unchanged"]):
                        return
            if key != "check":
                workspace = self.workspace_path(paths[0])
                if workspace is None:
                    return
                self.workspace = workspace
                paths[0] = str(workspace)
                if key in ("install", "install_giga"):
                    paths[2] = ""
                    from multi_setup import ARCHIVES
                    details = "\n".join([paths[0], *ARCHIVES, "simplebuild.dedyn.io · github.com/openssl",
                                         "OpenSSL 3.5.10", self.t["warning"]+" · Mipsel 1.0.0k / SH4 0.9.8"])
                    if key == "install_giga":
                        from multi_setup import GIGA, GIGA_SHA, GIGA_URL
                        details = "\n".join([paths[0], GIGA, GIGA_URL, "SHA-256 "+GIGA_SHA,
                                             self.t["dynamic"]+" · GLIBC 2.38 · OpenSSL 3.2.6"])
                    if not ask(self, self.t[key], details):
                        return
                else:
                    directory(paths[1], self.program)
                    if not ask(self, self.t["trust_build"], "\n".join([self.t[key], *paths])):
                        return
                    self.output = None
            args = command(key, paths)
            self.pending = b""
            self.progress.setValue(0)
            self.proc.setWorkingDirectory(str(self.program))
            self.proc.start(args[0], args[1:])
        except (ValueError, RuntimeError, OSError, TypeError) as error:
            message = "exists" if isinstance(error, FileExistsError) else "missing" if isinstance(error, FileNotFoundError) else "build_fail"
            self.log.appendPlainText(self.t[message]+" "+str(error))
