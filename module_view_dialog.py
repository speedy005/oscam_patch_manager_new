"""Shared visual-only accessibility controls for Control Center module windows."""
from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtWidgets import (QFormLayout, QHBoxLayout, QLabel,
                             QPushButton, QTableView, QTextEdit, QPlainTextEdit, QWidget)
from gui_screen_fit import ScreenDialog
from help_content import language_key
from help_view_settings import FONT_LABELS, DEFAULT_FONT_PT, MIN_FONT_PT, MAX_FONT_PT, font_size
from module_view_preferences import (module_font, store_module_font,
                                     scaled_inline_style, module_font_rules)


class ModuleViewDialog(ScreenDialog):
    """Use the existing screen-fitting scroll area, with local text zoom only."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
        self.setSizeGripEnabled(True)

    def showEvent(self, event):
        if not getattr(self, "_module_font_ready", False):
            self._init_font_controls()
        super().showEvent(event)

    def _init_font_controls(self):
        self._module_font_ready = True
        self._module_settings = QSettings("OSCamPatchManager", "OSCamPatchManager")
        self._module_name = type(self).__name__
        parent = self.parentWidget()
        inherited = getattr(parent, "_font_pt", DEFAULT_FONT_PT)
        self._module_font_pt = module_font(self._module_settings, self._module_name, inherited)
        self._module_labels = FONT_LABELS[language_key(getattr(self, "language", "en"))]
        self._module_original_styles = []
        self._module_original_limits = []
        for widget in self.body.findChildren(QWidget):
            # Leave graphical status lamps alone; all surrounding text is scaled.
            if widget is getattr(self, "lamp", None):
                continue
            style = widget.styleSheet()
            if "font-size" in style.lower():
                self._module_original_styles.append((widget, style))
            if isinstance(widget, QLabel):
                widget.setWordWrap(True)
            if isinstance(widget, (QTextEdit, QPlainTextEdit)) and widget.maximumHeight() < 16777215:
                self._module_original_limits.append((widget, widget.maximumHeight()))
        for form in self.body.findChildren(QFormLayout):
            if form.rowWrapPolicy() != QFormLayout.RowWrapPolicy.WrapAllRows:
                form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)

        label, smaller, larger, reset = self._module_labels
        self._module_font_label = QLabel()
        self._module_font_label.setWordWrap(True)
        self._module_font_label.setAccessibleName(label)
        self._module_minus = QPushButton("A−")
        self._module_minus.setToolTip(smaller)
        self._module_minus.setAccessibleName(smaller)
        self._module_plus = QPushButton("A+")
        self._module_plus.setToolTip(larger)
        self._module_plus.setAccessibleName(larger)
        self._module_reset = QPushButton(reset)
        self._module_minus.clicked.connect(lambda: self._set_module_font(self._module_font_pt - 1))
        self._module_plus.clicked.connect(lambda: self._set_module_font(self._module_font_pt + 1))
        self._module_reset.clicked.connect(lambda: self._set_module_font(DEFAULT_FONT_PT))
        controls = QHBoxLayout()
        for button in (self._module_minus, self._module_plus, self._module_reset):
            controls.addWidget(button)
        controls.addStretch(1)
        layout = self.body.layout()
        layout.insertWidget(0, self._module_font_label)
        layout.insertLayout(1, controls)
        self._module_body_style = self.body.styleSheet()
        self._apply_module_font()

    def _set_module_font(self, value):
        self._module_font_pt = font_size(value)
        self._apply_module_font()
        store_module_font(self._module_settings, self._module_name, self._module_font_pt)

    def _apply_module_font(self):
        size = self._module_font_pt
        self._module_font_label.setText(f"{self._module_labels[0]}: {size} pt")
        self._module_minus.setEnabled(size > MIN_FONT_PT)
        self._module_plus.setEnabled(size < MAX_FONT_PT)
        self._module_reset.setEnabled(size != DEFAULT_FONT_PT)
        # Apply locally to content, never to the application or separate dialogs.
        self.body.setStyleSheet(self._module_body_style + "\n" + module_font_rules(size))
        for widget, style in self._module_original_styles:
            widget.setStyleSheet(scaled_inline_style(style, size))
        for widget, maximum in self._module_original_limits:
            widget.setMaximumHeight(max(maximum, widget.fontMetrics().lineSpacing() * 6 + 16))
        for kind in (QTextEdit, QPlainTextEdit):
            for widget in self.body.findChildren(kind):
                font = widget.font()
                font.setPointSize(size)
                widget.document().setDefaultFont(font)
        for table in self.body.findChildren(QTableView):
            header = table.verticalHeader()
            height = max(24, table.fontMetrics().lineSpacing() + 10)
            header.setMinimumSectionSize(height)
            header.setDefaultSectionSize(height)
        self.body.updateGeometry()
