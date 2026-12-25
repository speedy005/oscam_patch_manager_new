"""Presentation-only helpers for Control Center module fonts."""
import re
from help_view_settings import DEFAULT_FONT_PT, font_size

PREFIX = "cyber_center/modules/"
_FONT = re.compile(r"(?<![\w-])font-size\s*:\s*(\d+(?:\.\d+)?)\s*(px|pt)\s*;", re.I)


def font_key(module_name):
    return PREFIX + module_name + "/font_pt"


def module_font(settings, module_name, inherited=DEFAULT_FONT_PT):
    return font_size(settings.value(font_key(module_name), font_size(inherited)))


def store_module_font(settings, module_name, value):
    settings.setValue(font_key(module_name), font_size(value))
    settings.sync()


def scaled_inline_style(style, base_font):
    """Preserve colors and other declarations while enlarging legacy text."""
    base = font_size(base_font)
    def replace(match):
        original = float(match[1]) * (.75 if match[2].lower() == "px" else 1)
        # Keep distinctive titles larger than ordinary text, not tiny legacy labels.
        extra = max(0, round(original - 12))
        return f"font-size: {min(42, base + extra)}pt;"
    return _FONT.sub(replace, style)


def module_font_rules(value):
    base = font_size(value)
    return (
        "QLabel, QAbstractButton, QGroupBox, QLineEdit, QComboBox, QSpinBox, "
        "QDoubleSpinBox, QTextEdit, QPlainTextEdit, QAbstractItemView, QHeaderView, "
        "QProgressBar, QTabBar, QToolTip "
        f"{{ font-size: {base}pt; }}"
        f"QHeaderView::section {{ font-size: {base}pt; }}"
    )
