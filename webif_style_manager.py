"""Desktop controls for OSCam WebIF styles and receiver profiles."""

from pathlib import Path
from uuid import uuid4

from PyQt6.QtCore import QStandardPaths, QThread, QUrl, Qt, pyqtSignal
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QFileDialog, QFormLayout, QGroupBox, QHBoxLayout,
    QInputDialog, QLabel, QLineEdit, QMessageBox, QScrollArea, QSpinBox,
    QTabWidget, QVBoxLayout, QWidget,
)

from button_icons import icon_button
from dialog_theme import apply_dialog_theme
from gui_screen_fit import ControlScrollArea, ScreenDialog
from paths import CONFIG_FILE
from webif_style_profiles import ReceiverProfiles
from webif_style_texts import text
from webif_style_transfer import (
    Backups, Receiver, StyleError, TRANSPORTS, Vault, catalogue, css_name, download,
    install_style, receiver_directories, receiver_directory_entries, receiver_files,
    read_css, receiver_file_path, remote_path, restore_backup, write_local,
)


class StyleOperation(QThread):
    result = pyqtSignal(object)
    failure = pyqtSignal(str)

    def __init__(self, owner, action):
        super().__init__(owner)
        self.action = action

    def run(self):
        try:
            self.result.emit(self.action())
        except StyleError as error:
            self.failure.emit(str(error))
        except Exception:
            self.failure.emit("error")


class WebIFStyleManager(ScreenDialog):
    def __init__(self, owner, colors, directory=None):
        super().__init__(owner, Qt.WindowType.Window | Qt.WindowType.WindowMinMaxButtonsHint
                         | Qt.WindowType.WindowCloseButtonHint)
        self.setSizeGripEnabled(True)
        self.language = owner.LANG
        location = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.GenericDataLocation)
        self.directory = Path(directory) if directory is not None else Path(location) / "OSCamPatchManager" / "webif-styles"
        self.operation = None
        self.local_styles = []
        self.profiles = {}
        config_path = Path(CONFIG_FILE) if directory is None else self.directory / "config.json"
        self.profile_store = ReceiverProfiles(
            config_path, vault_factory=Vault, legacy_path=self.directory / "profiles.json"
        )
        self.style_settings = {}
        self.loaded_profile_id = None
        self.setWindowTitle(self.t("title"))
        self.font_scale = getattr(getattr(owner, "interface_scale", None), "percent", 100) / 100
        factor = max(0.8, self.font_scale)
        self.resize(round(790 * factor), round(710 * factor))
        apply_dialog_theme(self, colors, self.font_scale)
        self.tabs = QTabWidget()
        self.status = QLabel()
        self.status.setWordWrap(True)
        layout = QVBoxLayout(self)
        layout.addWidget(self.tabs)
        layout.addWidget(self.status)
        layout.addWidget(self.button("close", "close", self.reject))
        self._styles_page()
        self._receiver_page()
        self.load_style_settings()
        self._load_profiles()
        self.style.currentIndexChanged.connect(self.remember_style)
        self.target.editingFinished.connect(self.remember_target)
        self.patch_design.toggled.connect(lambda value: self.remember_setting("patch_design", value))
        self.activate.toggled.connect(lambda value: self.remember_setting("activate", value))

    def t(self, key):
        return text(self.language, key)

    def button(self, role, label, callback):
        label = self.t(label)
        button = icon_button(role, label)
        button.setToolTip(label)
        button.clicked.connect(callback)
        return button

    def page(self, name):
        scroll = ControlScrollArea()
        scroll.setWidgetResizable(True)
        page = QWidget()
        page.setObjectName("webifStylesPage")
        scroll.setWidget(page)
        self.tabs.addTab(scroll, self.t(name))
        return QVBoxLayout(page)

    @staticmethod
    def row(layout, *widgets):
        row = QHBoxLayout()
        for widget in widgets:
            row.addWidget(widget)
        layout.addLayout(row)

    def _styles_page(self):
        layout = self.page("styles")
        self.style = QComboBox()
        self.style.addItem(self.t("original"), None)
        layout.addWidget(self.style)
        self.row(layout, self.button("refresh", "catalog", self.refresh_catalogue),
                 self.button("open", "local", self.choose_css),
                 self.button("download", "download", self.save_css))
        layout.addWidget(self.button("play", "preview", self.open_preview))
        from cam_text import TEXT
        designer = icon_button('theme', TEXT[self.language]['design339'])
        designer.clicked.connect(self.open_designer)
        layout.addWidget(designer)
        self.patch_design = QCheckBox(self.t("patch_design"))
        self.patch_design.setToolTip(self.t("patch_design_tip"))
        layout.addWidget(self.patch_design)
        layout.addStretch()

    def _receiver_page(self):
        layout = self.page("receiver")
        self.saved_profile = QComboBox()
        self.saved_profile.addItem(self.t("new"), None)
        self.saved_profile.setToolTip(self.t("profile_tip"))
        self.saved_profile.setAccessibleName(self.t("profile"))
        self.saved_profile.currentIndexChanged.connect(self.choose_profile)
        self.profile_count = QLabel()
        self.profile_count.setWordWrap(True)
        self.password_status = QLabel()
        self.password_status.setWordWrap(True)
        self.name, self.host, self.username, self.password, self.config, self.target = (
            QLineEdit() for _ in range(6))
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setToolTip(self.t("password_tip"))
        self.config.setText("/etc/tuxbox/config/oscam")
        self.target.setPlaceholderText(self.t("target_required"))
        self.protocol = QComboBox()
        self.protocol.addItems(("SFTP", "FTPS", "FTP"))
        self.port = QSpinBox()
        self.port.setRange(1, 65535)
        self.port.setValue(22)
        self.protocol.currentTextChanged.connect(lambda value: self.port.setValue(TRANSPORTS[value]))
        for signal in (self.host.textChanged, self.username.textChanged,
                       self.protocol.currentTextChanged, self.port.valueChanged):
            signal.connect(lambda *_: self.password.clear())
        self.webif_port = QSpinBox()
        self.webif_port.setRange(0, 65535)
        self.webif_tls = QCheckBox("HTTPS")
        self.activate = QCheckBox(self.t("activate"))

        selector = QFormLayout()
        selector.addRow(self.t("profile"), self.saved_profile)
        selector.addRow(self.profile_count)
        selector.addRow(self.password_status)
        layout.addLayout(selector)
        layout.addWidget(self.button("settings", "manage", self.toggle_profiles))
        self.row(layout, self.button("check", "test", self.test_connection),
                 self.button("upload", "upload", self.upload_style))

        self.profile_editor = QGroupBox(self.t("manage"))
        editor = QVBoxLayout(self.profile_editor)
        self.profile_editor.hide()
        form = QFormLayout()
        for key, widget in (("name", self.name), ("host", self.host),
                            ("protocol", self.protocol), ("port", self.port),
                            ("user", self.username), ("password", self.password),
                            ("config", self.config), ("webif", self.webif_port)):
            form.addRow(self.t(key), widget)
        form.addRow(self.webif_tls)
        editor.addLayout(form)
        self.row(editor, self.button("new", "new", self.new_profile),
                 self.button("save", "save", self.save_profile))
        self.row(editor, self.button("copy", "duplicate", self.duplicate_profile),
                 self.button("trash", "remove", self.delete_profile))
        editor.addWidget(self.button("open", "pick_config", lambda: self.browse_remote(self.config)))
        layout.addWidget(self.profile_editor)

        target_form = QFormLayout()
        target_form.addRow(self.t("target"), self.target)
        target_form.addRow(self.activate)
        layout.addLayout(target_form)
        self.row(layout, self.button("open", "pick", lambda: self.browse_remote(self.target)),
                 self.button("archive", "backup", self.backup_receiver),
                 self.button("refresh", "restore", self.restore_receiver))
        layout.addWidget(self.button("refresh", "restart", self.restart))
        layout.addStretch()

    def start(self, action, done=None):
        if self.operation is not None:
            return
        self.tabs.setEnabled(False)
        self.status.setText(self.t("busy"))
        worker = StyleOperation(self, action)
        self.operation = worker
        worker.result.connect(lambda result: self.success(result, done))
        worker.failure.connect(self.message)
        worker.finished.connect(self.finish)
        worker.start()

    def finish(self):
        self.operation.deleteLater()
        self.operation = None
        self.tabs.setEnabled(True)

    def reject(self):
        if self.operation is None:
            super().reject()

    def closeEvent(self, event):
        if self.operation is not None:
            event.ignore()
        else:
            super().closeEvent(event)

    def message(self, key):
        self.status.setText(self.t(key))

    def success(self, result, done):
        self.message("ok")
        if done is not None:
            done(result)

    def confirm(self, key):
        if key == "ftp_confirm":
            return self.confirm_receiver(self.t(key))
        return QMessageBox.question(self, self.windowTitle(), self.t(key),
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                    QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes

    def confirm_receiver(self, prompt):
        box = QMessageBox(QMessageBox.Icon.Question, self.windowTitle(), prompt,
                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, self)
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.button(QMessageBox.StandardButton.Yes).setText(self.t("dialog_yes"))
        box.button(QMessageBox.StandardButton.No).setText(self.t("dialog_no"))
        box.setDefaultButton(QMessageBox.StandardButton.No)
        return box.exec() == QMessageBox.StandardButton.Yes

    def open_designer(self):
        dialog = LocalDesigner(self)
        if dialog.exec() and dialog.exported is not None:
            path = dialog.exported
            if path not in self.local_styles:
                self.local_styles.append(path)
                self.style.addItem(path.name, path)
        dialog.deleteLater()

    def open_preview(self):
        from qt_webengine_runtime import preview_runtime_error

        reason = preview_runtime_error()
        if reason is not None:
            self.message(reason)
            return
        try:
            from webif_style_preview import WebIFStylePreview
        except ImportError:
            self.message("preview_dependency")
            return
        preview = WebIFStylePreview(self, self.style.currentIndex())
        try:
            preview.exec()
        finally:
            preview.dispose()
            preview.deleteLater()

    def load_style_settings(self):
        try:
            self.style_settings = self.profile_store.settings()
        except StyleError as error:
            self.message(str(error))
            return
        self.patch_design.setChecked(self.style_settings.get("patch_design") is True)
        self.activate.setChecked(self.style_settings.get("activate") is True)
        style = self.style_settings.get("style")
        if isinstance(style, dict) and style.get("kind") == "local" and isinstance(style.get("path"), str):
            path = Path(style["path"])
            if path.is_file():
                self.local_styles.append(path)
                self.style.addItem(path.name, path)
                self.style.setCurrentIndex(self.style.count() - 1)

    def remember_setting(self, key, value, *, identifier=None):
        try:
            self.profile_store.set_setting(key, value, identifier=identifier)
        except (OSError, StyleError, ValueError, TypeError):
            self.message("profile_invalid")
            return
        if identifier is None:
            self.style_settings[key] = value
        else:
            self.style_settings.setdefault(key, {})[identifier] = value

    def remember_style(self):
        selection = self.style.currentData()
        if isinstance(selection, Path):
            value = {"kind": "local", "path": str(selection)}
        elif selection is not None:
            value = {"kind": "github", "path": selection.path}
        else:
            value = {"kind": "original"}
        self.remember_setting("style", value)

    def remember_target(self):
        if self.loaded_profile_id is not None:
            target = self.target.text().strip()
            try:
                target = remote_path(target) if target else ""
            except StyleError:
                return
            self.remember_setting("targets", target, identifier=self.loaded_profile_id)

    def refresh_catalogue(self):
        def done(styles):
            saved = self.style_settings.get("style")
            blocked = self.style.blockSignals(True)
            try:
                self.style.clear()
                self.style.addItem(self.t("original"), None)
                for path in self.local_styles:
                    self.style.addItem(path.name, path)
                    if saved == {"kind": "local", "path": str(path)}:
                        self.style.setCurrentIndex(self.style.count() - 1)
                for style in styles:
                    self.style.addItem(style.path, style)
                    if saved == {"kind": "github", "path": style.path}:
                        self.style.setCurrentIndex(self.style.count() - 1)
            finally:
                self.style.blockSignals(blocked)
        self.start(catalogue, done)

    def choose_css(self):
        path, _ = QFileDialog.getOpenFileName(self, self.t("local"), "", "CSS (*.css)")
        if path:
            path = Path(path)
            try:
                css_name(path.name)
                read_css(path)
            except (StyleError, OSError):
                self.message("css_invalid")
                return
            self.local_styles.append(path)
            self.style.addItem(path.name, path)
            self.style.setCurrentIndex(self.style.count() - 1)

    @staticmethod
    def content(selection):
        return read_css(selection) if isinstance(selection, Path) else download(selection)

    def save_css(self):
        selection = self.style.currentData()
        if selection is None:
            self.message("css_invalid")
            return
        path, _ = QFileDialog.getSaveFileName(self, self.t("download"), selection.name, "CSS (*.css)")
        if path:
            self.start(lambda: write_local(Path(path), self.content(selection)))

    def _load_profiles(self, selected=None):
        try:
            self.profiles, last = self.profile_store.load()
        except StyleError as error:
            self.message(str(error))
            return
        self.saved_profile.blockSignals(True)
        self.saved_profile.clear()
        self.saved_profile.addItem(self.t("new"), None)
        for profile in self.profiles.values():
            self.saved_profile.addItem(profile.name, profile.id)
        index = self.saved_profile.findData(selected or last) if selected or last else 0
        self.saved_profile.setCurrentIndex(max(0, index))
        self.saved_profile.blockSignals(False)
        self.profile_count.setText(self.t("profile_count").format(count=len(self.profiles)))
        self.load_profile()

    def choose_profile(self):
        identifier = self.saved_profile.currentData()
        if identifier is not None:
            try:
                self.profile_store.select(identifier)
            except (OSError, StyleError) as error:
                self.message(str(error) if isinstance(error, StyleError) else "error")
        self.load_profile()
        if identifier is None:
            self.profile_editor.show()

    def toggle_profiles(self):
        self.profile_editor.setHidden(not self.profile_editor.isHidden())

    def new_profile(self):
        self.saved_profile.setCurrentIndex(0)
        self.load_profile()
        self.name.setFocus()

    def load_profile(self):
        self.password.clear()
        profile = self.profiles.get(self.saved_profile.currentData())
        if profile is not None:
            self.name.setText(profile.name)
            self.host.setText(profile.host)
            self.protocol.setCurrentText(profile.protocol)
            self.port.setValue(profile.port)
            self.username.setText(profile.username)
            self.config.setText(profile.config_dir)
            self.webif_port.setValue(profile.webif_port)
            self.webif_tls.setChecked(profile.webif_tls)
        else:
            for field in (self.name, self.host, self.username):
                field.clear()
            self.protocol.setCurrentText("SFTP")
            self.port.setValue(22)
            self.config.setText("/etc/tuxbox/config/oscam")
            self.webif_port.setValue(0)
            self.webif_tls.setChecked(False)
        self.loaded_profile_id = profile.id if profile is not None else None
        targets = self.style_settings.get("targets", {})
        target = targets.get(self.loaded_profile_id) if isinstance(targets, dict) else None
        try:
            self.target.setText(remote_path(target) if target else "")
        except StyleError:
            self.target.clear()
        if profile is None:
            self.password_status.clear()
        else:
            try:
                status = "password_saved" if self.profile_store.password_saved(profile.id) else "password_not_saved"
            except StyleError:
                status = "vault"
            self.password_status.setText(self.t(status))

    def profile(self):
        return Receiver(self.saved_profile.currentData() or uuid4().hex, self.name.text().strip(),
                        self.protocol.currentText(), self.host.text().strip(), self.port.value(),
                        self.username.text().strip(), remote_path(self.config.text().strip()),
                        self.webif_port.value(), self.webif_tls.isChecked())

    def save_profile(self):
        try:
            profile = self.profile()
        except StyleError as error:
            self.message(str(error))
            return
        password = self.password.text()
        old = self.profiles.get(profile.id)
        self.start(lambda: self.profile_store.save(profile, password, old), self._load_profiles)

    def duplicate_profile(self):
        identifier = self.saved_profile.currentData()
        original = self.profiles.get(identifier)
        if original is None:
            self.message("select_profile")
            return
        name, accepted = QInputDialog.getText(self, self.t("duplicate"), self.t("name"),
                                               text=self.t("copy_name").format(name=original.name))
        if accepted and name.strip():
            self.start(lambda: self.profile_store.duplicate(identifier, name.strip()), self._load_profiles)

    def delete_profile(self):
        identifier = self.saved_profile.currentData()
        if identifier is None:
            self.message("select_profile")
        elif self.confirm("remove_confirm"):
            self.start(lambda: self.profile_store.delete(identifier), self._load_profiles)

    def remote(self, action, done=None, *, encrypted_backup=False):
        try:
            profile = self.profile()
            old = self.profiles.get(profile.id)
            password = self.password.text()
            if not password and (old is None or old.endpoint()[:4] != profile.endpoint()[:4]):
                raise StyleError("password_missing")
        except StyleError as error:
            self.message(str(error))
            return
        if profile.protocol == "FTP" and not self.confirm("ftp_confirm"):
            return

        def perform():
            vault = self.profile_store.vault_factory() if encrypted_backup or not password else None
            secret = password or vault.get(profile.id)
            if not secret:
                raise StyleError("password_missing")
            with receiver_files(profile, secret) as files:
                backups = Backups(self.directory / "receiver-backups", vault) if encrypted_backup else None
                return action(files, profile, backups)
        self.start(perform, done)

    def test_connection(self):
        self.browse_remote(self.config)

    def browse_remote(self, field):
        try:
            folder = remote_path(field.text().strip() or self.config.text().strip())
        except StyleError as error:
            self.message(str(error))
            return

        def done(choices):
            if not choices:
                self.message("folder_unavailable")
                return
            picker = QInputDialog(self)
            picker.setWindowTitle(self.windowTitle())
            picker.setLabelText(self.t("pick"))
            picker.setComboBoxItems(choices)
            picker.setOkButtonText(self.t("dialog_select"))
            picker.setCancelButtonText(self.t("dialog_cancel"))
            if picker.exec() == QDialog.DialogCode.Accepted:
                field.setText(picker.textValue())
                if field is self.target:
                    self.remember_target()

        self.remote(lambda files, profile, _: receiver_directories(files, folder, profile.config_dir), done)

    def upload_style(self):
        selection = self.style.currentData()
        activate = self.activate.isChecked() or selection is None
        try:
            target = self.target.text().strip()
            if not target:
                raise StyleError("target_required")
            folder = remote_path(target)
            if activate and folder != remote_path(self.config.text().strip()):
                raise StyleError("activation_folder")
        except StyleError as error:
            self.message(str(error))
            return

        prompt = self.t("original_info" if selection is None else "upload_folder")
        if selection is not None and activate:
            prompt += "\n" + self.t("activate")
        if not self.confirm_receiver(f"{prompt}\n\n{folder}"):
            return

        def deploy(files, profile, backups):
            if receiver_directory_entries(files, folder) is None:
                raise StyleError("folder_unavailable")
            return install_style(files, profile, backups, folder,
                                 selection.name if selection else None,
                                 self.content(selection) if selection else None, activate)
        self.remote(deploy, encrypted_backup=True)

    def backup_receiver(self):
        selected = self.style.currentData()
        folder = self.target.text().strip() or self.config.text().strip()

        def backup(files, profile, backups):
            paths = [receiver_file_path(profile.config_dir, "oscam.conf")]
            if selected:
                paths.append(receiver_file_path(folder, css_name(selected.name)))
            content = {path: files.read(path) for path in paths}
            if content[paths[0]] is None:
                raise StyleError("conf_invalid")
            return backups.save(profile, content)
        self.remote(backup, encrypted_backup=True)

    def restore_receiver(self):
        try:
            profile = self.profile()
        except StyleError as error:
            self.message(str(error))
            return
        paths = Backups(self.directory / "receiver-backups", None).list(profile)
        if not paths:
            self.message("backup_invalid")
            return
        selected, accepted = QInputDialog.getItem(self, self.windowTitle(), self.t("restore"),
                                                    [path.name for path in paths], editable=False)
        if accepted and self.confirm("restore"):
            path = next(path for path in paths if path.name == selected)
            self.remote(lambda files, profile, backups: restore_backup(files, profile, backups, path),
                        encrypted_backup=True)

    def restart(self):
        try:
            profile = self.profile()
            if not profile.webif_port:
                raise StyleError("profile_invalid")
        except StyleError as error:
            self.message(str(error))
            return
        if self.confirm("restart_confirm"):
            QDesktopServices.openUrl(QUrl(profile.restart_page()))


def designer_css(background, foreground, accent, size):
    import re
    if (type(size) is not int or not 10 <= size <= 32 or
            not all(re.fullmatch(r'#[0-9a-fA-F]{6}', color)
                    for color in (background, foreground, accent))):
        raise ValueError('css_invalid')
    return (f"body, table, td, input, select, textarea {{ background-color: {background}; "
            f"color: {foreground}; font-size: {size}px; }}\n"
            f"a, a:visited, th {{ color: {accent}; }}\n"
            f"th {{ background-color: {background}; }}\n"
            "a:hover { text-decoration: underline; }\n").encode('ascii')


def export_design(path, colors, size):
    css_name(path.name)
    data = designer_css(*colors, size)
    with path.open('xb') as stream:
        stream.write(data)


class LocalDesigner(ScreenDialog):
    def __init__(self, owner):
        from cam_text import TEXT
        from PyQt6.QtWidgets import QPushButton
        super().__init__(owner)
        self.labels = TEXT[owner.language]
        self.setWindowTitle(self.labels['design339'])
        self.colors = ['#0d2149', '#ffffff', '#fbbf24']
        self.exported = None
        layout = QVBoxLayout(self)
        form = QFormLayout()
        layout.addLayout(form)
        self.swatches = []
        for index, key in enumerate(('bg339', 'fg339', 'accent339')):
            button = QPushButton()
            button.clicked.connect(lambda _, i=index: self.pick(i))
            form.addRow(self.labels[key], button)
            self.swatches.append(button)
        self.pixels = QSpinBox()
        self.pixels.setRange(10, 32)
        self.pixels.setSuffix(' px')
        self.pixels.setValue(16)
        form.addRow(self.labels['size339'], self.pixels)
        self.sample = QLabel()
        self.sample.setTextFormat(Qt.TextFormat.RichText)
        self.sample.setWordWrap(True)
        layout.addWidget(self.sample)
        self.pixels.valueChanged.connect(self.render)
        self.render()
        save = icon_button('download', self.labels['export339'])
        save.clicked.connect(self.save)
        layout.addWidget(save)
        close = QPushButton(self.labels['close'])
        close.clicked.connect(self.reject)
        layout.addWidget(close)

    def pick(self, index):
        from PyQt6.QtGui import QColor
        from PyQt6.QtWidgets import QColorDialog
        color = QColorDialog.getColor(QColor(self.colors[index]), self)
        if color.isValid():
            self.colors[index] = color.name()
            self.render()

    def render(self):
        for button, color in zip(self.swatches, self.colors):
            button.setText(color)
        bg, fg, accent = self.colors
        self.sample.setStyleSheet(f"background-color:{bg}; color:{fg}; "
                                  f"font-size:{self.pixels.value()}px; padding:12px;")
        self.sample.setText(f'OSCam WebIF<br><span style="color:{accent}">Status · WebIF</span>')

    def save(self):
        name, _ = QFileDialog.getSaveFileName(
            self, self.labels['export339'], 'oscam-design.css', 'CSS (*.css)',
            options=QFileDialog.Option.DontConfirmOverwrite)
        if not name:
            return
        try:
            export_design(Path(name), self.colors, self.pixels.value())
        except (OSError, StyleError, ValueError):
            QMessageBox.warning(self, self.windowTitle(), self.labels['failed339'])
            return
        self.exported = Path(name)
        self.accept()
