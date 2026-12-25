"""Read-only, offline Help Center for the existing Qt application."""
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QListWidget, QListWidgetItem, QSplitter,
                             QPlainTextEdit, QWidget)
from button_icons import icon_button
from help_content import labels, find_topics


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
        self._topics = {}
        root = QVBoxLayout(self)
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
        footer.addStretch(1)
        close_button = icon_button("close", close, self)
        close_button.clicked.connect(self.accept)
        footer.addWidget(close_button)
        root.addLayout(footer)
        self._apply_theme(colors or {})
        self.topic_list.currentItemChanged.connect(self._display_topic)
        self.search.textChanged.connect(self._filter)
        self._filter("")
        if available is not None:
            self.resize(min(980, int(available.width() * .94)),
                        min(690, int(available.height() * .9)))
        else:
            self.resize(900, 620)
        self.search.setFocus()

    def _apply_theme(self, colors):
        background = _color(colors.get("window_bg"), "#191d24")
        panel = _color(colors.get("bg"), "#27313e")
        foreground = _ink(background)
        panel_text = _ink(panel)
        # Keep the text readable even when the selected application theme is bright.
        self.setStyleSheet(
            f"QDialog#opmHelpCenter {{ background: {background}; color: {foreground}; }}"
            f"QDialog#opmHelpCenter QLabel {{ color: {foreground}; background: transparent; }}"
            "QLabel#helpHeading { font-size: 23px; font-weight: bold; }"
            "QLabel#helpArticleHeading { font-size: 17px; font-weight: bold; }"
            f"QDialog#opmHelpCenter QLineEdit, QDialog#opmHelpCenter QListWidget, "
            f"QDialog#opmHelpCenter QPlainTextEdit {{ background: {panel}; color: {panel_text}; "
            "border: 1px solid #7d8794; border-radius: 6px; padding: 8px; font-size: 14px; }"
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
