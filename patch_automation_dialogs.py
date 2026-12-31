"""Localized Qt dialogs for patch automation and Git Sync."""

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import (
    QCheckBox, QDialog, QDialogButtonBox, QLabel, QLineEdit, QMessageBox,
    QStyle, QStyleOptionButton, QVBoxLayout,
)

from button_icons import dialog_icon_size, set_button_icon
from dialog_theme import apply_dialog_theme
from themes import current_diff_colors

CAPTIONS = {
    "de": ("OK", "Abbrechen", "Ja", "Nein"),
    "en": ("OK", "Cancel", "Yes", "No"),
    "es": ("Aceptar", "Cancelar", "Sí", "No"),
    "pt": ("OK", "Cancelar", "Sim", "Não"),
    "it": ("OK", "Annulla", "Sì", "No"),
    "pl": ("OK", "Anuluj", "Tak", "Nie"),
    "tr": ("Tamam", "İptal", "Evet", "Hayır"),
    "gr": ("Εντάξει", "Ακύρωση", "Ναι", "Όχι"),
}


class AutomationCheckBox(QCheckBox):
    """Keep the native checkbox interaction and draw a high-contrast check mark."""

    def __init__(self, owner, text, parent):
        super().__init__(text, parent)
        self.colors = getattr(owner, "current_diff_colors", current_diff_colors)

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self.isChecked():
            return

        option = QStyleOptionButton()
        self.initStyleOption(option)
        box = self.style().subElementRect(QStyle.SubElement.SE_CheckBoxIndicator, option, self)
        color = QColor(self.colors.get("window_bg", "#232A34"))
        if not self.isEnabled():
            active = QColor(self.colors.get("active", "#101827"))
            color = QColor("#101827" if active.lightness() > 150 else "#FFFFFF")

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(color, max(2.0, box.height() * 0.13),
                            Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                            Qt.PenJoinStyle.RoundJoin))
        painter.drawPolyline(QPolygonF([
            QPointF(box.left() + box.width() * x, box.top() + box.height() * y)
            for x, y in ((0.23, 0.53), (0.43, 0.72), (0.76, 0.31))
        ]))
        painter.end()


def style_dialog(owner, dialog):
    scale = getattr(getattr(owner, "interface_scale", None), "percent", 100) / 100
    apply_dialog_theme(dialog, getattr(owner, "current_diff_colors", current_diff_colors), scale)


def localize_buttons(owner, box):
    language = "gr" if owner.LANG == "el" else owner.LANG
    captions = CAPTIONS[language]
    standard = type(box).StandardButton
    for member, caption, icon in zip(
        (standard.Ok, standard.Cancel, standard.Yes, standard.No), captions,
        ("check", "close", "check", "close"),
    ):
        button = box.button(member)
        if button is not None:
            button.setText(caption)
            button.setToolTip(caption)
            set_button_icon(button, icon, dialog_icon_size(button, 20))


def message_dialog(owner, title, text, *, question=False):
    box = QMessageBox(owner)
    box.setWindowTitle(title)
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setText(text)
    standard = QMessageBox.StandardButton
    if question:
        box.setIcon(QMessageBox.Icon.Question)
        box.setStandardButtons(standard.Yes | standard.No)
        box.setDefaultButton(standard.No)
        box.setEscapeButton(standard.No)
    else:
        box.setIcon(QMessageBox.Icon.Warning)
        box.setStandardButtons(standard.Ok)
    style_dialog(owner, box)
    localize_buttons(owner, box)
    return box


def ask_confirmation(owner, title, text):
    box = message_dialog(owner, title, text, question=True)
    try:
        return box.exec() == QMessageBox.StandardButton.Yes
    finally:
        box.deleteLater()


def show_warning(owner, title, text):
    box = message_dialog(owner, title, text)
    try:
        box.exec()
    finally:
        box.deleteLater()


def request_password(owner, title, prompt):
    from gui_screen_fit import ScreenDialog
    dialog = ScreenDialog(owner)
    dialog.setWindowTitle(title)
    layout = dialog.make_content()
    label = QLabel(prompt, dialog)
    label.setWordWrap(True)
    edit = QLineEdit(dialog)
    edit.setEchoMode(QLineEdit.EchoMode.Password)
    edit.setAccessibleName(title)
    edit.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
    label.setBuddy(edit)
    buttons = QDialogButtonBox(
        QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, dialog
    )
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    layout.addWidget(label)
    layout.addWidget(edit)
    layout.addWidget(buttons)
    style_dialog(owner, dialog)
    localize_buttons(owner, buttons)
    edit.setFocus()
    try:
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        return edit.text() if accepted else "", accepted
    finally:
        dialog.deleteLater()
