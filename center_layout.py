"""Reflow translated action buttons in the available viewport, including after a monitor change."""
from PyQt6.QtCore import QEvent, Qt
from PyQt6.QtWidgets import QGridLayout, QWidget, QSizePolicy
from button_icons import button_icon


def configure_window(dialog, icon):
    dialog.setWindowIcon(button_icon(icon))
    dialog.setWindowFlag(Qt.WindowType.WindowMaximizeButtonHint, True)
    dialog.setSizeGripEnabled(True)


class ActionGrid(QWidget):
    def __init__(self, buttons, columns=2):
        super().__init__()
        self.buttons = buttons
        self.limit = columns
        self.columns = 0
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(8)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        for button in buttons:
            button.setParent(self)
            button.setAutoDefault(False)
            if not button.toolTip():
                button.setToolTip(button.text())
        self.reflow(1)

    def reflow(self, columns):
        if columns == self.columns:
            return
        self.columns = columns
        while self.grid.count():
            self.grid.takeAt(0)
        for i in range(self.limit):
            self.grid.setColumnStretch(i, int(i < columns))
        for i, button in enumerate(self.buttons):
            span = columns if i == len(self.buttons)-1 and i % columns == 0 else 1
            self.grid.addWidget(button, i//columns, i%columns, 1, span)
        self.updateGeometry()

    def eventFilter(self, viewport, event):
        if event.type() in (QEvent.Type.Resize, QEvent.Type.Show):
            self.fit(viewport.width())
        return super().eventFilter(viewport, event)

    def fit(self, width):
        widest = max(b.sizeHint().width() for b in self.buttons)
        columns = max(1, (width - 32) // (widest + self.grid.spacing()))
        self.reflow(min(columns, self.limit, len(self.buttons)))

    def showEvent(self, event):
        super().showEvent(event)
        from PyQt6.QtWidgets import QScrollArea
        parent = self.parentWidget()
        while parent is not None and not isinstance(parent, QScrollArea):
            parent = parent.parentWidget()
        viewport = parent.viewport() if parent else self.window()
        viewport.installEventFilter(self)
        self.fit(viewport.width())
