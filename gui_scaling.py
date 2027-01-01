"""Live scaling for the Patch Manager's main window."""

import re
from weakref import WeakKeyDictionary

from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QAbstractButton, QCheckBox, QDialog, QDialogButtonBox, QGridLayout, QLabel,
    QLayout, QMessageBox, QPushButton, QSlider, QWidget,
)

from config_manager import save_config
from gui_screen_fit import AdaptiveDialog


MIN_PERCENT = 50
MAX_PERCENT = 200
DEFAULT_PERCENT = 100
UNLIMITED = 16777215
STYLE_LENGTH = re.compile(r"(?<![\w.])(-?\d+(?:\.\d+)?)(px|pt)\b")


def scale_percent(value):
    try:
        return max(MIN_PERCENT, min(MAX_PERCENT, int(value)))
    except (ValueError, TypeError, OverflowError):
        return DEFAULT_PERCENT


def initial_percent(screen, saved):
    if saved is not None or screen is None:
        return scale_percent(saved)
    # availableGeometry already accounts for Qt's device pixel ratio.
    area = screen.availableGeometry()
    dpi = max(96, screen.logicalDotsPerInch())
    # The compact layout still needs room for the translated action rows.
    height = 1170 if area.height() <= 800 else 960
    fit = min(area.width() / 1740, area.height() / height, 1)
    return scale_percent(round(100 * fit * 96 / dpi))


def fit_percent(current, available, minimum):
    ratio = min(available.width() / max(1, minimum.width()),
                available.height() / max(1, minimum.height()))
    if ratio >= 1:
        return current
    return scale_percent(int(current * ratio))


class InterfaceScale:
    def __init__(self, window, content, percent):
        self.window = window
        self.content = content
        self.automatic = percent is None
        self.percent = initial_percent(window.screen(), percent)
        self.metrics = WeakKeyDictionary()
        self.console = ConsoleScale(window.info_text)

    def fit_initial_layout(self):
        if not self.automatic or not self.window.isVisible():
            return
        screen = self.window.screen()
        if not screen:
            return
        # Measure actual Qt layout hints after polishing. Do not divide the
        # available logical pixels by devicePixelRatio a second time.
        available = screen.availableGeometry().size()
        initial = initial_percent(screen, None)
        if self.percent != initial:
            self.apply(initial)
        else:
            self.window._fit_all_button_texts()
        for _ in range(3):
            self.content.layout().activate()
            minimum = self.content.minimumSizeHint()
            # Flow rows and wrapped labels can exceed the nominal minimum.
            wrapped = self.content.heightForWidth(max(available.width(), minimum.width()))
            minimum.setHeight(max(minimum.height(), wrapped))
            target = fit_percent(self.percent, available, minimum)
            if target == self.percent:
                break
            self.percent = target
            self.window._fit_all_button_texts()

    def apply(self, percent):
        self.percent = scale_percent(percent)
        if self.percent == DEFAULT_PERCENT:
            self.refresh(baseline=True)
        self.window._fit_all_button_texts()

    def refresh(self, *, baseline=False):
        factor = 1 if baseline else self.percent / DEFAULT_PERCENT

        if not baseline or self.percent == DEFAULT_PERCENT:
            self.console.apply(self.percent)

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
            if scaled != current and setter is not None:
                setter(scaled)
            state[key] = (base, scaled)
            return scaled

        def stylesheet(style):
            def scaled(match):
                value = float(match[1]) * factor
                if re.search(r"font-size\s*:\s*$", style[:match.start()], re.I):
                    floor = 8.5 if match[2] == "pt" else 11
                    value = max(value, min(float(match[1]), floor))
                return f"{value:g}{match[2]}"
            return STYLE_LENGTH.sub(scaled, style) if factor != 1 else style

        def font_size(base):
            font = QFont(base)
            if factor != 1:
                if font.pixelSize() > 0:
                    font.setPixelSize(max(min(11, font.pixelSize()), length(font.pixelSize())))
                elif font.pointSizeF() > 0:
                    font.setPointSizeF(max(min(8.5, font.pointSizeF()), font.pointSizeF() * factor))
            return font

        widgets = [self.window, self.content, *self.content.findChildren(QWidget)]
        for widget in widgets:
            if widget is not self.window and widget.window() is not self.window:
                continue
            if widget is not self.console.editor and widget.testAttribute(Qt.WidgetAttribute.WA_SetFont):
                update(widget, "font", widget.font(), widget.setFont, font_size)
            frames = getattr(self.window, "_blink_frames", None)
            current = widget.styleSheet()
            if frames and widget is frames[1] and current in frames[-2:]:
                # Scale the visible style once, even during a transparent phase.
                hidden, visible = frames[-2:]
                scaled = update(widget, "style", visible, None, stylesheet)
                transparent = re.sub(r"""(?<![\w-])color\s*:\s*[^;'"}]+""",
                                     "color: transparent", scaled, flags=re.I)
                self.window._blink_frames = (*frames[:-2], transparent, scaled)
                target = transparent if current == hidden else scaled
                if current != target:
                    widget.setStyleSheet(target)
            else:
                update(widget, "style", current, widget.setStyleSheet, stylesheet)
            if widget is self.window:
                continue
            # Setting a minimum can also change the maximum. Read both
            # bounds before applying either, and widen the range first.
            minimum, maximum = widget.minimumSize(), widget.maximumSize()
            # A layout can reset only the height. Never adopt the already
            # scaled width as a new baseline when that happens.
            bounds = []
            for key, size in (("minimum", minimum), ("maximum", maximum)):
                bounds.append([update(widget, (key, axis), value, None, length)
                               for axis, value in enumerate((size.width(), size.height()))])
            low, high = bounds
            if minimum != QSize(*low) or maximum != QSize(*high):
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
            def gap(base):
                return max(3, length(base)) if base > 2 else length(base)

            if isinstance(layout, QGridLayout):
                update(layout, "h_gap", layout.horizontalSpacing(), layout.setHorizontalSpacing, gap)
                update(layout, "v_gap", layout.verticalSpacing(), layout.setVerticalSpacing, gap)
            else:
                update(layout, "gap", layout.spacing(), layout.setSpacing, gap)


def show_scaling_settings(window):
    scaling = window.interface_scale
    previous = scaling.percent
    texts = window.TEXT
    dialog = AdaptiveDialog(window, controls=True)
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
    layout = dialog.make_content()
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

    previous_banner = window.current_config.get("show_build_banner", True)
    banner = QCheckBox(texts["show_build_banner"], dialog)
    banner.setChecked(previous_banner)
    banner.toggled.connect(window._set_build_banner_visible)
    layout.addWidget(banner)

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
    dialog.fit_content(480, 200)

    def save():
        value = slider.value()
        preview(value)
        updates = {}
        if value != previous or (scaling.automatic and banner.isChecked() == previous_banner):
            updates["ui_scale_percent"] = value
        if banner.isChecked() != previous_banner:
            updates["show_build_banner"] = banner.isChecked()
        if updates and not save_config(updates, silent=True):
            QMessageBox.warning(dialog, texts["ui_scale_title"], texts["ui_scale_save_error"])
            return
        if "ui_scale_percent" in updates:
            scaling.automatic = False
        window.current_config.update(updates)
        window.cfg.update(updates)
        if "show_build_banner" in updates:
            window._set_build_banner_visible(banner.isChecked())
        dialog.accept()

    buttons.accepted.connect(save)
    buttons.rejected.connect(dialog.reject)
    if dialog.exec() != QDialog.DialogCode.Accepted:
        window._set_build_banner_visible(previous_banner)
        if scaling.percent != previous:
            scaling.apply(previous)


class ConsoleScale:
    """Scale explicit rich text in place, preserving links, selections and log anchors."""

    def __init__(self, editor):
        from PyQt6.QtCore import QTimer
        self.document = editor.document()
        self.editor = editor
        self.pending = 0
        self.timer = QTimer(editor)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.flush)
        self.document.contentsChange.connect(self.changed)

    def changed(self, position, removed, added):
        if added and not getattr(self, "busy", False):
            self.pending = position if self.pending is None else min(self.pending, position)
            if not self.timer.isActive():
                self.timer.start(0)

    def apply(self, percent):
        font = self.editor.font()
        font.setPointSizeF(max(8.5, 11 * percent / 100))
        if self.editor.font() != font:
            self.editor.setFont(font)
        if self.document.defaultFont() != font:
            self.document.setDefaultFont(font)
        self.flush()

    def flush(self):
        from PyQt6.QtGui import QTextCursor, QTextFormat
        if self.pending is None:
            return
        self.timer.stop()
        block = self.document.findBlock(self.pending)
        self.pending = None
        prop = QTextFormat.Property
        edits = []
        while block.isValid():
            it = block.begin()
            while not it.atEnd():
                fragment = it.fragment()
                it += 1
                fmt = fragment.charFormat()
                # Let the document font control size, preserving all other rich text.
                sizes = (prop.FontPixelSize, prop.FontPointSize, prop.FontSizeAdjustment)
                if any(fmt.hasProperty(key) for key in sizes):
                    for key in sizes:
                        fmt.clearProperty(key)
                    edits.append((fragment.position(), fragment.length(), fmt))
            block = block.next()
        if not edits:
            return
        self.busy = True
        cursor = QTextCursor(self.document)
        cursor.beginEditBlock()
        try:
            for start, count, delta in edits:
                cursor.setPosition(start)
                cursor.setPosition(start + count, QTextCursor.MoveMode.KeepAnchor)
                cursor.setCharFormat(delta)
        finally:
            cursor.endEditBlock()
            self.busy = False
