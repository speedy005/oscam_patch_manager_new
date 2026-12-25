"""Small, platform-independent preferences for the Help Center only."""
from dataclasses import dataclass

DEFAULT_FONT_PT = 16
MIN_FONT_PT = 12
MAX_FONT_PT = 24
PREFIX = "help_center/"

# Larger/smaller/reset labels and accessible descriptions.
FONT_LABELS = {
    "de": ("Schriftgröße", "Schrift verkleinern", "Schrift vergrößern", "Standard"),
    "en": ("Text size", "Decrease text size", "Increase text size", "Default"),
    "gr": ("Μέγεθος κειμένου", "Μείωση μεγέθους κειμένου", "Αύξηση μεγέθους κειμένου", "Προεπιλογή"),
    "it": ("Dimensione testo", "Riduci dimensione testo", "Aumenta dimensione testo", "Predefinita"),
    "pl": ("Rozmiar tekstu", "Zmniejsz rozmiar tekstu", "Zwiększ rozmiar tekstu", "Domyślny"),
    "tr": ("Yazı boyutu", "Yazı boyutunu küçült", "Yazı boyutunu büyüt", "Varsayılan"),
}


def _integer(value, default):
    try:
        if isinstance(value, bool):
            return default
        return int(value)
    except (ValueError, TypeError, OverflowError):
        return default


def font_size(value):
    return min(MAX_FONT_PT, max(MIN_FONT_PT, _integer(value, DEFAULT_FONT_PT)))


def _dimension(value):
    value = _integer(value, 0)
    return value if 0 < value <= 32768 else 0


def _boolean(value):
    return str(value).strip().lower() in ("true", "1")


@dataclass(frozen=True)
class HelpViewPreferences:
    width: int = 0
    height: int = 0
    maximized: bool = False
    font_pt: int = DEFAULT_FONT_PT


def read_preferences(settings):
    return HelpViewPreferences(
        _dimension(settings.value(PREFIX + "width", 0)),
        _dimension(settings.value(PREFIX + "height", 0)),
        _boolean(settings.value(PREFIX + "maximized", False)),
        font_size(settings.value(PREFIX + "font_pt", DEFAULT_FONT_PT)),
    )


def write_preferences(settings, preferences):
    settings.setValue(PREFIX + "width", _dimension(preferences.width))
    settings.setValue(PREFIX + "height", _dimension(preferences.height))
    settings.setValue(PREFIX + "maximized", bool(preferences.maximized))
    settings.setValue(PREFIX + "font_pt", font_size(preferences.font_pt))
    settings.sync()


def screen_limits(screen_width, screen_height):
    # These are Qt logical pixels; allow room for native title bar and frame.
    return max(1, screen_width - 32), max(1, screen_height - 72)


def fitted_size(preferences, screen_width, screen_height):
    max_w, max_h = screen_limits(screen_width, screen_height)
    default_w = min(980, int(screen_width * .94))
    default_h = min(690, int(screen_height * .9))
    width = _dimension(preferences.width) or default_w
    height = _dimension(preferences.height) or default_h
    return (min(max_w, max(min(480, max_w), width)),
            min(max_h, max(min(340, max_h), height)))
