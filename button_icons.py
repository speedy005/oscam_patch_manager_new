"""Platform-independent icons for patch manager buttons."""

from functools import lru_cache
import re

from PyQt6.QtCore import QEvent, QObject, QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPen, QPixmap, QPolygonF
from PyQt6.QtWidgets import (QApplication, QDialogButtonBox, QFileDialog, QListView,
                             QMessageBox, QPushButton)


# Polylines on a 24 x 24 canvas, shared by every interface theme.
GLYPHS = {
    "system_center": tuple(((x,y),(x+5,y),(x+5,y+5),(x,y+5),(x,y))
                           for x in (5,14) for y in (5,14)),
    "receiver_center": (((5,14),(19,14),(19,19),(5,19),(5,14)),
                        ((8,16.5),(8.2,16.5)), ((6,7),(9,5),(15,5),(18,7)),
                        ((9,10),(11,9),(13,9),(15,10))),

    "seasonal": (((12, 3), (14, 9), (21, 9), (16, 13), (18, 20),
                  (12, 16), (6, 20), (8, 13), (3, 9), (10, 9), (12, 3)),),
    "open": (((5, 18), (5, 7), (10, 7), (12, 9), (19, 9), (19, 11)),
             ((5, 18), (8, 12), (21, 12), (18, 18), (5, 18))),
    "file": (((7, 5), (14, 5), (18, 9), (18, 19), (7, 19), (7, 5)),
             ((14, 5), (14, 9), (18, 9)), ((10, 13), (15, 13)), ((10, 16), (15, 16))),
    "copy": (((8, 8), (17, 8), (17, 19), (8, 19), (8, 8)),
             ((5, 15), (5, 5), (14, 5))),
    "new": (((9, 5), (17, 5), (19, 7), (19, 19), (9, 19)),
            ((5, 9), (5, 15)), ((2, 12), (8, 12))),
    "refresh": (((18, 9), (15, 6), (9, 6), (6, 9), (6, 12)),
                ((14, 9), (18, 9), (18, 5)),
                ((6, 15), (9, 18), (15, 18), (18, 15), (18, 12)),
                ((10, 15), (6, 15), (6, 19))),
    "check": (((5, 12), (10, 17), (19, 7)),),
    "close": (((6, 6), (18, 18)), ((6, 18), (18, 6))),
    "download": (((12, 5), (12, 14)), ((8, 10), (12, 14), (16, 10)),
                 ((6, 15), (6, 19), (18, 19), (18, 15))),
    "upload": (((12, 15), (12, 5)), ((8, 9), (12, 5), (16, 9)),
               ((6, 15), (6, 19), (18, 19), (18, 15))),
    "save": (((5, 5), (17, 5), (19, 7), (19, 19), (5, 19), (5, 5)),
             ((9, 5), (9, 10), (15, 10), (15, 5)), ((9, 19), (9, 14), (15, 14), (15, 19))),
    "archive": (((5, 6), (19, 6), (19, 10), (5, 10), (5, 6)),
                ((6, 10), (6, 19), (18, 19), (18, 10)), ((10, 13), (14, 13))),
    "trash": (((5, 8), (19, 8)), ((9, 8), (9, 5), (15, 5), (15, 8)),
              ((7, 8), (8, 19), (16, 19), (17, 8)), ((12, 11), (12, 16))),
    "search": (((6, 8), (9, 5), (13, 5), (16, 8), (16, 12),
                (13, 15), (9, 15), (6, 12), (6, 8)), ((14, 14), (19, 19))),
    "edit": (((5, 19), (6, 14), (15, 5), (19, 9), (10, 18), (5, 19)),
             ((13, 7), (17, 11))),
    "lock": (((6, 11), (18, 11), (18, 19), (6, 19), (6, 11)),
             ((8, 11), (8, 8), (10, 5), (14, 5), (16, 8), (16, 11)), ((12, 14), (12, 16))),
    "branch": (((7, 5), (7, 19)), ((17, 5), (17, 9), (13, 13), (7, 13)),
               ((5, 5), (9, 5)), ((15, 5), (19, 5)), ((5, 19), (9, 19))),
    "chip": (((6, 6), (18, 6), (18, 18), (6, 18), (6, 6)),
             ((9, 9), (15, 9), (15, 15), (9, 15), (9, 9)),
             ((10, 3), (10, 6)), ((14, 3), (14, 6)), ((10, 18), (10, 21)), ((14, 18), (14, 21))),
    "settings": (((5, 7), (19, 7)), ((9, 5), (9, 9)),
                 ((5, 12), (19, 12)), ((15, 10), (15, 14)),
                 ((5, 17), (19, 17)), ((10, 15), (10, 19))),
    "scale": (((9, 5), (5, 5), (5, 9)), ((15, 5), (19, 5), (19, 9)),
              ((5, 15), (5, 19), (9, 19)), ((15, 19), (19, 19), (19, 15)),
              ((8, 16), (16, 8))),
    "info": (((12, 10), (12, 18)), ((12, 6), (12, 6.3))),
    "help": (((8, 8), (10, 6), (14, 6), (16, 8), (16, 10), (12, 13), (12, 14)),
             ((12, 18), (12, 18.3))),
    "play": (((8, 5), (19, 12), (8, 19), (8, 5)),),
    "pause": (((9, 6), (9, 18)), ((15, 6), (15, 18))),
    "stop": (((7, 7), (17, 7), (17, 17), (7, 17), (7, 7)),),
    "previous": (((6, 6), (6, 18)), ((17, 6), (9, 12), (17, 18), (17, 6))),
    "next": (((18, 6), (18, 18)), ((7, 6), (15, 12), (7, 18), (7, 6))),
    "music": (((10, 17), (10, 6), (18, 4), (18, 14)),
              ((10, 16), (6, 16), (5, 19), (9, 19), (10, 16)),
              ((18, 13), (14, 13), (13, 16), (17, 16), (18, 13))),
    "sun": (((9, 9), (15, 9), (15, 15), (9, 15), (9, 9)),
            ((12, 4), (12, 6)), ((12, 18), (12, 20)), ((4, 12), (6, 12)), ((18, 12), (20, 12))),
    "theme": (((12, 5), (17, 7), (19, 12), (17, 17), (12, 19),
               (7, 17), (5, 12), (7, 7), (12, 5), (12, 19)),),
    "chart": (((5, 5), (5, 19), (19, 19)), ((8, 15), (8, 13)), ((12, 15), (12, 9)), ((16, 15), (16, 6))),
    "clock": (((12, 5), (17, 7), (19, 12), (17, 17), (12, 19),
               (7, 17), (5, 12), (7, 7), (12, 5)), ((12, 8), (12, 12), (15, 14))),
    "terminal": (((5, 6), (19, 6), (19, 18), (5, 18), (5, 6)),
                 ((8, 9), (11, 12), (8, 15)), ((13, 15), (16, 15))),
    "compare": (((5, 8), (19, 8), (16, 5)), ((19, 16), (5, 16), (8, 19))),
    "award": (((8, 5), (16, 5), (16, 11), (12, 15), (8, 11), (8, 5)),
              ((8, 7), (5, 7), (5, 11), (8, 11)), ((16, 7), (19, 7), (19, 11), (16, 11)),
              ((12, 15), (12, 19)), ((8, 19), (16, 19))),
    "chat": (((5, 6), (19, 6), (19, 16), (11, 16), (7, 19), (7, 16), (5, 16), (5, 6)),
             ((9, 10), (15, 10)), ((9, 13), (13, 13))),
    "user": (((9, 6), (15, 6), (15, 11), (9, 11), (9, 6)),
             ((6, 19), (6, 16), (9, 14), (15, 14), (18, 16), (18, 19))),
    "add": (((6, 12), (18, 12)), ((12, 6), (12, 18))),
    "remove": (((6, 12), (18, 12)),),
}

ACTION_ICONS = {
    "seasonal": "seasonal",
    "patch_create": "new", "patch_renew": "refresh", "patch_check": "check",
    "patch_apply": "play", "patch_zip": "archive", "backup_old": "copy",
    "clean_folder": "trash", "change_old_dir": "open", "exit": "close",
    "git_status": "branch", "plugin_update": "download", "restart_tool": "refresh",
    "restart_tool_admin": "lock", "edit_patch_header": "edit", "github_emu_config": "settings",
    "github_upload_patch": "upload", "github_upload_emu": "upload", "source_upload": "upload",
    "oscam_emu_git_patch": "play", "oscam_emu_git_clear": "trash",
    "s3_menu": "terminal", "s4_menu": "terminal", "ncam_menu": "terminal",
    "fix_perms": "lock", "streamboard_checkout": "branch",
    "oscam_emu_revision": "branch", "s3_backup_renew": "copy", "webif_styles": "theme", "oscam_git_sync": "refresh", "patch_automation": "settings",
}


@lru_cache(maxsize=len(GLYPHS))
def button_icon(name):
    """Render a light glyph on its own dark tile for light and dark states."""
    icon = QIcon()
    for size in (12, 15, 16, 20, 24, 32, 40, 48, 64, 96):
        for mode, tile, border, ink in (
            (QIcon.Mode.Normal, "#142238", "#7993AD", "#FFFFFF"),
            (QIcon.Mode.Active, "#123955", "#8FE8FF", "#FFFFFF"),
            (QIcon.Mode.Disabled, "#30363F", "#7B8794", "#CFD6DF"),
        ):
            pixels = QPixmap(size, size)
            pixels.fill(Qt.GlobalColor.transparent)
            with QPainter(pixels) as painter:
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                painter.scale(size / 24, size / 24)
                painter.setPen(QPen(QColor(border), 1.35))
                shade = QLinearGradient(0, 1, 0, 23)
                shade.setColorAt(0, QColor(tile).lighter(130))
                shade.setColorAt(1, QColor(tile).darker(115))
                painter.setBrush(shade)
                painter.drawRoundedRect(QRectF(1, 1, 22, 22), 6, 6)
                painter.setPen(QPen(QColor(ink), 2.45, Qt.PenStyle.SolidLine,
                                    Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
                for line in GLYPHS[name]:
                    painter.drawPolyline(QPolygonF([QPointF(x, y) for x, y in line]))
            icon.addPixmap(pixels, mode)
    return icon


def set_button_icon(button, name, size=None):
    if button.property("icon_role") != name:
        button.setIcon(button_icon(name))
        button.setProperty("icon_role", name)
    if size is not None:
        button.setIconSize(QSize(size, size))


def dialog_icon_size(button, base):
    owner = button.window().parentWidget()
    while owner is not None:
        scaling = getattr(owner, "interface_scale", None)
        if scaling is not None:
            return min(round(base * scaling.percent / 100),
                       max(12, button.maximumWidth() - 12),
                       max(12, button.maximumHeight() - 8))
        owner = owner.parentWidget()
    return base


# Decorative prefixes from legacy button captions. Keep accessibility text and
# runtime labels intact, including status indicators such as warnings.
DECORATIVE_PREFIX = re.compile(
    r"^\s*(?:[🌐👤🛠🌓💾🌤🎵🎚📟🏆🤖🚀🔄🔍📌⚙🎨↻▶Ⅱ■]\uFE0F?\s*)+"
)


class IconButton(QPushButton):
    def initStyleOption(self, option):
        super().initStyleOption(option)
        caption = DECORATIVE_PREFIX.sub("", option.text)
        if caption:
            option.text = caption


def icon_button(name, *args):
    button = IconButton(*args)
    set_button_icon(button, name, 20)
    return button


def action_icon(key):
    return ACTION_ICONS.get(key, "file")


def _use_raster_computer_icon(dialog):
    """Avoid the oversized hicolor SVG filter buffer in Qt's places sidebar."""
    if QIcon.themeName() != "hicolor":
        return
    sidebar = dialog.findChild(QListView, "sidebar")
    model = sidebar.model() if sidebar is not None else None
    if model is None:
        return
    role = Qt.ItemDataRole.DecorationRole
    size = QSize(48, 48)
    for row in range(model.rowCount()):
        index = model.index(row, 0)
        icon = index.data(role)
        if (isinstance(icon, QIcon) and icon.name() == "computer"
                and size in icon.availableSizes()):
            raster = icon.pixmap(size, 1.0)
            if not raster.isNull():
                model.setData(index, QIcon(raster), role)


class DialogButtonIcons(QObject):
    def release(self):
        self.parent().removeEventFilter(self)
        button_icon.cache_clear()

    def eventFilter(self, button, event):
        if event.type() != QEvent.Type.Show:
            return False
        if isinstance(button, QFileDialog):
            _use_raster_computer_icon(button)
            return False
        if not isinstance(button, QPushButton):
            return False
        if button.property("icon_role"):
            if button.window().parentWidget() is not None:
                size = dialog_icon_size(button, 20)
                button.setIconSize(QSize(size, size))
            return False
        box = button.parentWidget()
        if isinstance(box, (QDialogButtonBox, QMessageBox)):
            standard = box.standardButton(button).name
            name = {
                "Ok": "check", "Yes": "check", "YesToAll": "check",
                "No": "close", "NoToAll": "close", "Cancel": "close",
                "Close": "close", "Abort": "close", "Discard": "trash",
                "Open": "open", "Save": "save", "SaveAll": "save",
                "Apply": "check", "Help": "help", "Retry": "refresh",
                "Reset": "refresh", "RestoreDefaults": "refresh", "Ignore": "next",
            }.get(standard)
            if name is None:
                name = {
                    "AcceptRole": "check", "RejectRole": "close", "YesRole": "check",
                    "NoRole": "close", "DestructiveRole": "trash", "HelpRole": "help",
                    "ResetRole": "refresh", "ApplyRole": "check",
                }.get(box.buttonRole(button).name, "settings")
            set_button_icon(button, name, dialog_icon_size(button, 20))
        return False


def install_dialog_button_icons():
    app = QApplication.instance()
    if not hasattr(app, "_dialog_button_icons"):
        event_filter = DialogButtonIcons(app)
        app._dialog_button_icons = event_filter
        app.installEventFilter(event_filter)
        app.aboutToQuit.connect(event_filter.release)
