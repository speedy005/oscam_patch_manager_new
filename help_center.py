"""Read-only, offline Help Center for the existing Qt application."""
from PyQt6.QtCore import QSettings, QTimer, Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QListWidget, QListWidgetItem, QSplitter,
                             QPlainTextEdit, QWidget, QPushButton)
from button_icons import icon_button
from help_content import labels, find_topics, language_key
from help_view_settings import (DEFAULT_FONT_PT, MIN_FONT_PT, MAX_FONT_PT,
                                FONT_LABELS, HelpViewPreferences, font_size,
                                read_preferences, write_preferences,
                                fitted_size, screen_limits)


def _color(value, default):
    candidate = QColor(str(value))
    return candidate.name() if candidate.isValid() else default


def _ink(background):
    color = QColor(background)
    luminance = .2126 * color.redF() + .7152 * color.greenF() + .0722 * color.blueF()
    return "#131820" if luminance > .56 else "#edf2fa"


class HelpCenterDialog(QDialog):
    def __init__(self, owner, language="en", version="", colors=None):
        super().__init__(owner)
        self.language = language
        button, title, _, hint, topic_label, empty, close, note = labels(language)
        self._empty = empty
        self.setObjectName("opmHelpCenter")
        self.setWindowTitle(f"{title} · OSCam Patch Manager")
        self.setPalette(owner.palette())
        self.setSizeGripEnabled(True)
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        self._view_settings = QSettings("speedy005", "OSCamPatchManager")
        self._preferences = read_preferences(self._view_settings)
        self._font_pt = self._preferences.font_pt
        self._colors = dict(colors or {})
        self._initial_size = None
        self._auto_fitted_size = None
        self._topics = {}
        from PyQt6.QtWidgets import QFrame, QWidget
        from gui_screen_fit import ControlScrollArea
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.scroll = ControlScrollArea(self)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setWidgetResizable(True)
        content = QWidget()
        root = QVBoxLayout(content)
        self.scroll.setWidget(content)
        outer.addWidget(self.scroll)
        root.setContentsMargins(16, 16, 16, 16)
        root.setSpacing(10)

        heading = QLabel(title)
        heading.setObjectName("helpHeading")
        heading.setWordWrap(True)
        root.addWidget(heading)
        version_label = QLabel(f"OSCam Patch Manager NEW · v{version}")
        version_label.setWordWrap(True)
        root.addWidget(version_label)
        note_label = QLabel(note)
        note_label.setWordWrap(True)
        root.addWidget(note_label)

        self.search = QLineEdit()
        self.search.setPlaceholderText(hint)
        self.search.setAccessibleName(hint)
        self.search.setClearButtonEnabled(True)
        root.addWidget(self.search)

        screen = owner.screen()
        available = screen.availableGeometry() if screen is not None else None
        vertical = available is not None and available.width() < 780
        splitter = QSplitter(Qt.Orientation.Vertical if vertical else Qt.Orientation.Horizontal)
        sidebar = QWidget()
        left = QVBoxLayout(sidebar)
        left.setContentsMargins(0, 0, 0, 0)
        left.addWidget(QLabel(topic_label))
        self.topic_list = QListWidget()
        self.topic_list.setAccessibleName(topic_label)
        self.topic_list.setWordWrap(True)
        left.addWidget(self.topic_list)
        splitter.addWidget(sidebar)

        article = QWidget()
        right = QVBoxLayout(article)
        right.setContentsMargins(0, 0, 0, 0)
        self.article_title = QLabel()
        self.article_title.setObjectName("helpArticleHeading")
        self.article_title.setWordWrap(True)
        self.body = QPlainTextEdit()
        self.body.setReadOnly(True)
        self.body.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        self.body.setAccessibleName(title)
        # Plain text: no links, command execution or external document loading.
        right.addWidget(self.article_title)
        right.addWidget(self.body, 1)
        splitter.addWidget(article)
        splitter.setChildrenCollapsible(False)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([160, 280] if vertical else [250, 580])
        root.addWidget(splitter, 1)

        footer = QHBoxLayout()
        size_label, smaller_tip, larger_tip, reset_label = FONT_LABELS[language_key(language)]
        self.font_label = QLabel()
        self.font_label.setObjectName("helpZoomLabel")
        self.font_label.setAccessibleName(size_label)
        footer.addWidget(self.font_label)
        self.font_smaller = QPushButton("A−")
        self.font_smaller.setToolTip(smaller_tip)
        self.font_smaller.setAccessibleName(smaller_tip)
        self.font_smaller.clicked.connect(lambda: self._set_text_size(self._font_pt - 1))
        footer.addWidget(self.font_smaller)
        self.font_larger = QPushButton("A+")
        self.font_larger.setToolTip(larger_tip)
        self.font_larger.setAccessibleName(larger_tip)
        self.font_larger.clicked.connect(lambda: self._set_text_size(self._font_pt + 1))
        footer.addWidget(self.font_larger)
        self.font_reset = QPushButton(reset_label)
        self.font_reset.clicked.connect(lambda: self._set_text_size(DEFAULT_FONT_PT))
        footer.addWidget(self.font_reset)
        footer.addStretch(1)
        close_button = icon_button("close", close, self)
        close_button.clicked.connect(self.accept)
        footer.addWidget(close_button)
        root.addLayout(footer)
        self._set_text_size(self._font_pt)
        self.topic_list.currentItemChanged.connect(self._display_topic)
        self.search.textChanged.connect(self._filter)
        self._filter("")
        if available is not None:
            limit_w, limit_h = screen_limits(available.width(), available.height())
            self.setMinimumSize(min(320, limit_w), min(180, limit_h))
            self._initial_size = fitted_size(
                self._preferences, available.width(), available.height())
        else:
            self._initial_size = fitted_size(self._preferences, 1024, 768)
        self.resize(*self._initial_size)
        self._auto_fitted_size = self._initial_size
        if self._preferences.maximized:
            self.setWindowState(self.windowState() | Qt.WindowState.WindowMaximized)
        self.finished.connect(self._save_view_preferences)
        self.search.setFocus()

    def showEvent(self, event):
        super().showEvent(event)
        if not getattr(self, "_screen_connection", False) and self.windowHandle() is not None:
            self.windowHandle().screenChanged.connect(self._queue_screen_fit)
            self._screen_connection = True
        self._queue_screen_fit()

    def _queue_screen_fit(self, *_):
        QTimer.singleShot(0, self._fit_current_screen)

    def _fit_current_screen(self):
        if not self.isVisible() or self.isMaximized() or self.isFullScreen():
            return
        screen = self.screen()
        if screen is None:
            return
        area = screen.availableGeometry()
        max_w, max_h = screen_limits(area.width(), area.height())
        self.setMinimumSize(min(320, max_w), min(180, max_h))
        width, height = min(self.width(), max_w), min(self.height(), max_h)
        if (width, height) != (self.width(), self.height()):
            self.resize(width, height)
            self._auto_fitted_size = (width, height)
        frame = self.frameGeometry()
        x = max(area.left(), min(frame.left(), area.right() - frame.width() + 1))
        y = max(area.top(), min(frame.top(), area.bottom() - frame.height() + 1))
        if (x, y) != (frame.left(), frame.top()):
            self.move(self.pos().x() + x - frame.left(),
                      self.pos().y() + y - frame.top())

    def _save_view_preferences(self, *_):
        maximized = self.isMaximized()
        normal = self.normalGeometry()
        if maximized:
            width, height = ((normal.width(), normal.height()) if normal.isValid()
                             else self._initial_size)
        else:
            width, height = self.width(), self.height()
        # A screen-imposed size reduction should not erase a larger saved size.
        if ((width, height) == self._auto_fitted_size
                and self._preferences.width and self._preferences.height):
            width, height = self._preferences.width, self._preferences.height
        write_preferences(self._view_settings, HelpViewPreferences(
            width, height, maximized, self._font_pt))

    def _set_text_size(self, value):
        self._font_pt = font_size(value)
        label = FONT_LABELS[language_key(self.language)][0]
        self.font_label.setText(f"{label}: {self._font_pt} pt")
        self.font_smaller.setEnabled(self._font_pt > MIN_FONT_PT)
        self.font_larger.setEnabled(self._font_pt < MAX_FONT_PT)
        self.font_reset.setEnabled(self._font_pt != DEFAULT_FONT_PT)
        self._apply_theme(self._colors)

    def _apply_theme(self, colors):
        background = _color(colors.get("window_bg"), "#191d24")
        panel = _color(colors.get("bg"), "#27313e")
        foreground = _ink(background)
        panel_text = _ink(panel)
        # Keep the text readable even when the selected application theme is bright.
        body_pt = self._font_pt
        nav_pt = max(12, body_pt - 2)
        label_pt = max(12, body_pt - 3)
        self.setStyleSheet(
            f"QDialog#opmHelpCenter {{ background: {background}; color: {foreground}; }}"
            f"QDialog#opmHelpCenter QLabel {{ color: {foreground}; background: transparent; "
            f"font-size: {label_pt}pt; }}"
            f"QLabel#helpHeading {{ font-size: {min(26, body_pt+4)}pt; font-weight: bold; }}"
            f"QLabel#helpArticleHeading {{ font-size: {body_pt+2}pt; font-weight: bold; }}"
            f"QDialog#opmHelpCenter QLineEdit, QDialog#opmHelpCenter QListWidget, "
            f"QDialog#opmHelpCenter QPlainTextEdit {{ background: {panel}; color: {panel_text}; "
            "border: 1px solid #7d8794; border-radius: 6px; padding: 8px; }"
            f"QDialog#opmHelpCenter QLineEdit, QDialog#opmHelpCenter QListWidget "
            f"{{ font-size: {nav_pt}pt; }}"
            f"QDialog#opmHelpCenter QPlainTextEdit {{ font-size: {body_pt}pt; }}"
            "QLabel#helpZoomLabel { font-size: 13pt; }"
            "QDialog#opmHelpCenter QPushButton { font-size: 13pt; }"
            "QDialog#opmHelpCenter QListWidget::item { padding: 7px; }"
            "QDialog#opmHelpCenter QListWidget::item:selected { background: #245d8c; color: white; }"
        )

    def _filter(self, query):
        previous = self.topic_list.currentItem()
        wanted = previous.data(Qt.ItemDataRole.UserRole) if previous is not None else None
        items = find_topics(self.language, query)
        self._topics = {key: (title, body) for key, title, body in items}
        self.topic_list.blockSignals(True)
        self.topic_list.clear()
        selected = 0
        for row, (key, title, _) in enumerate(items):
            item = QListWidgetItem(title)
            item.setData(Qt.ItemDataRole.UserRole, key)
            self.topic_list.addItem(item)
            if key == wanted:
                selected = row
        if items:
            self.topic_list.setCurrentRow(selected)
        self.topic_list.blockSignals(False)
        self._display_topic(self.topic_list.currentItem(), None)

    def _display_topic(self, item, previous):
        value = self._topics.get(item.data(Qt.ItemDataRole.UserRole)) if item is not None else None
        if value is None:
            self.article_title.setText(self._empty)
            self.body.clear()
            return
        title, body = value
        self.article_title.setText(title)
        self.body.setPlainText(body)
        self.body.verticalScrollBar().setValue(0)


def show_help_center(owner, version, colors):
    dialog = HelpCenterDialog(owner, getattr(owner, "LANG", "en"), version, colors)
    dialog.exec()
