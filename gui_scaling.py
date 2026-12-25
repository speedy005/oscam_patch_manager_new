"""Live scaling for the Patch Manager's main window."""

import re
from weakref import WeakKeyDictionary

from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QAbstractButton, QDialog, QDialogButtonBox, QGridLayout, QLabel,
    QLayout, QMessageBox, QPushButton, QSlider, QVBoxLayout, QWidget,
)

from config_manager import save_config


MIN_PERCENT = 75
MAX_PERCENT = 200
DEFAULT_PERCENT = 100
UNLIMITED = 16777215
STYLE_LENGTH = re.compile(r"(?<![\w.])(-?\d+(?:\.\d+)?)(px|pt)\b")


def scale_percent(value):
    try:
        return max(MIN_PERCENT, min(MAX_PERCENT, int(value)))
    except (ValueError, TypeError, OverflowError):
        return DEFAULT_PERCENT


class InterfaceScale:
    def __init__(self, window, content, percent):
        self.window = window
        self.content = content
        self.percent = scale_percent(percent)
        self.metrics = WeakKeyDictionary()

    def apply(self, percent):
        self.percent = scale_percent(percent)
        self.refresh()

    def refresh(self, *, baseline=False):
        factor = 1 if baseline else self.percent / DEFAULT_PERCENT

        def length(value):
            if value in (-1, 0, UNLIMITED):
                return value
            return min(UNLIMITED, max(1, round(value * factor)))

        def update(obj, key, current, setter, transform):
            state = self.metrics.setdefault(obj, {})
            base, last = state.get(key, (current, current))
            if current != last:
                base = current
            scaled = transform(base)
            if scaled != current:
                setter(scaled)
            state[key] = (base, scaled)

        def stylesheet(style):
            return STYLE_LENGTH.sub(
                lambda match: f"{float(match[1]) * factor:g}{match[2]}", style
            ) if factor != 1 else style

        def font_size(base):
            font = QFont(base)
            if factor != 1:
                if font.pixelSize() > 0:
                    font.setPixelSize(length(font.pixelSize()))
                elif font.pointSizeF() > 0:
                    font.setPointSizeF(max(1, font.pointSizeF() * factor))
            return font

        widgets = [self.window, self.content, *self.content.findChildren(QWidget)]
        for widget in widgets:
            if widget is not self.window and widget.window() is not self.window:
                continue
            if widget.testAttribute(Qt.WidgetAttribute.WA_SetFont):
                update(widget, "font", widget.font(), widget.setFont, font_size)
            update(widget, "style", widget.styleSheet(), widget.setStyleSheet, stylesheet)
            if widget is self.window:
                continue
            # Setting a minimum can also change the maximum. Read both
            # bounds before applying either, and widen the range first.
            minimum, maximum = widget.minimumSize(), widget.maximumSize()
            scaled_bounds = {}
            for key, size in (("minimum", minimum), ("maximum", maximum)):
                update(widget, key, (size.width(), size.height()),
                       lambda values, key=key: scaled_bounds.update({key: values}),
                       lambda values: tuple(map(length, values)))
            if scaled_bounds:
                low = scaled_bounds.get("minimum", (minimum.width(), minimum.height()))
                high = scaled_bounds.get("maximum", (maximum.width(), maximum.height()))
                widget.setMaximumSize(*map(max, low, high))
                widget.setMinimumSize(*low)
            if isinstance(widget, QAbstractButton):
                size = widget.iconSize()
                update(widget, "icon", size, widget.setIconSize,
                       lambda base: base if factor == 1 else base * factor)

        for layout in self.content.findChildren(QLayout):
            parent = layout.parentWidget()
            if parent is None or parent.window() is not self.window:
                continue
            margins = layout.getContentsMargins()
            update(layout, "margins", margins, lambda values: layout.setContentsMargins(*values),
                   lambda values: tuple(map(length, values)))
            if isinstance(layout, QGridLayout):
                update(layout, "h_gap", layout.horizontalSpacing(), layout.setHorizontalSpacing, length)
                update(layout, "v_gap", layout.verticalSpacing(), layout.setVerticalSpacing, length)
            else:
                update(layout, "gap", layout.spacing(), layout.setSpacing, length)


def show_scaling_settings(window):
    scaling = window.interface_scale
    previous = scaling.percent
    texts = window.TEXT
    dialog = QDialog(window)
    dialog.setWindowTitle(texts["ui_scale_title"])
    # Keep dialog control metrics independent of the main-window preview.
    # A comfortably sized handle remains usable with every theme.
    dialog.setStyleSheet("""
        QLabel { font-size: 13pt; }
        QPushButton {
            font-size: 13pt; min-height: 34px; max-height: 46px;
            padding: 4px 12px;
        }
        QSlider::groove:horizontal {
            height: 10px; background: #394652; border-radius: 5px;
        }
        QSlider::sub-page:horizontal {
            background: #36BCD9; border-radius: 5px;
        }
        QSlider::add-page:horizontal {
            background: #394652; border-radius: 5px;
        }
        QSlider::handle:horizontal {
            background: #E8F7FF; border: 2px solid #269FC0;
            width: 26px; height: 26px; margin: -9px 0;
            border-radius: 14px;
        }
        QSlider::handle:horizontal:hover, QSlider::handle:horizontal:pressed {
            background: #75E5FF; border: 2px solid #FFFFFF;
        }
    """)
    layout = QVBoxLayout(dialog)
    layout.setContentsMargins(16, 16, 16, 16)
    layout.setSpacing(12)
    label = QLabel(dialog)
    layout.addWidget(label)

    slider = QSlider(Qt.Orientation.Horizontal, dialog)
    slider.setRange(MIN_PERCENT, MAX_PERCENT)
    slider.setSingleStep(1)
    slider.setPageStep(5)
    slider.setTracking(False)
    slider.setMinimumHeight(44)
    slider.setCursor(Qt.CursorShape.PointingHandCursor)
    slider.setValue(previous)
    label.setBuddy(slider)
    slider.setAccessibleName(texts["ui_scale_button"])
    layout.addWidget(slider)
    slider.setFocus()

    def update_label(value):
        label.setText(texts["ui_scale_preview"].format(percent=value))

    def preview(value):
        update_label(value)
        if scaling.percent != value:
            scaling.apply(value)

    # Dragging updates the label without rebuilding the entire main window.
    # With tracking disabled, valueChanged fires on release; keyboard and
    # page-step changes still preview immediately.
    update_label(previous)
    slider.sliderMoved.connect(update_label)
    slider.valueChanged.connect(preview)

    # Give the reset text its own full-width row so translations cannot clip.
    reset = QPushButton(texts["ui_scale_reset"], dialog)
    reset.clicked.connect(lambda: slider.setValue(DEFAULT_PERCENT))
    layout.addWidget(reset)
    buttons = QDialogButtonBox(
        QDialogButtonBox.StandardButton.Save
        | QDialogButtonBox.StandardButton.Cancel,
        parent=dialog,
    )
    buttons.button(QDialogButtonBox.StandardButton.Save).setText(texts["save"])
    buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(texts["cancel"])
    layout.addWidget(buttons)
    dialog.ensurePolished()
    layout.activate()
    dialog.setFixedSize(dialog.sizeHint().expandedTo(QSize(480, 200)))

    def save():
        value = slider.value()
        preview(value)
        if value == previous:
            dialog.accept()
            return
        if not save_config({"ui_scale_percent": value}, silent=True):
            QMessageBox.warning(dialog, texts["ui_scale_title"], texts["ui_scale_save_error"])
            return
        window.current_config["ui_scale_percent"] = value
        window.cfg["ui_scale_percent"] = value
        dialog.accept()

    buttons.accepted.connect(save)
    buttons.rejected.connect(dialog.reject)
    if dialog.exec() != QDialog.DialogCode.Accepted and scaling.percent != previous:
        scaling.apply(previous)
