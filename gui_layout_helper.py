from PyQt6.QtWidgets import QApplication, QSizePolicy, QAbstractButton
from PyQt6.QtGui import QFont
from gui_screen_fit import usable_size


def configure_window_layout(window, info_text, toolbar_buttons):
    """Bildschirmabhängige Fenster- und Konsoleneinstellungen."""

    screen = window.screen() or QApplication.primaryScreen()
    if screen is None:
        return

    available = screen.availableGeometry()
    limit = usable_size(available)
    sw = limit.width()
    sh = limit.height()

    if sw < 1 or sh < 1:
        return

    # Alle Buttons im Hauptfenster auf maximal 45 px begrenzen.
    for button in window.findChildren(QAbstractButton):
        button.setMinimumHeight(min(button.minimumHeight(), 45))
        button.setMaximumHeight(45)

    # Reserve room for the full row whenever it fits on the screen.
    # Otherwise use the preferred two-row width; the flow layout can wrap
    # individual tools while the final four buttons remain together.
    def row_width(buttons):
        widths = [max(button.minimumWidth(), button.sizeHint().width())
                  for button in buttons]
        return sum(widths) + max(0, len(widths) - 1) * 8 + 50

    full_width = row_width(toolbar_buttons)
    grouped_width = max(row_width(toolbar_buttons[:5]), row_width(toolbar_buttons[5:]))
    toolbar_width = full_width if full_width <= sw else grouped_width
    min_width = min(sw, max(1000, toolbar_width))
    min_height = min(sh, max(560, int(sh * 0.68)))

    window.setMinimumSize(min_width, min_height)

    # Logbereich flexibel und ausreichend hoch halten.
    info_text.setSizePolicy(
        QSizePolicy.Policy.Expanding,
        QSizePolicy.Policy.Expanding
    )
    info_text.setMinimumHeight(max(88, 4 * info_text.fontMetrics().lineSpacing() + 24))
    console_panel = getattr(window, 'console_panel', None)
    if console_panel is not None:
        console_panel.setMinimumHeight(0)

    # DPI-abhängige Grundschrift.
    dpi = screen.logicalDotsPerInchY()
    scale = dpi / 96.0 if dpi > 0 else 1.0

    font = QFont("Courier")
    font.setPointSize(max(10, min(14, round(10.5 * scale))))
    info_text.setFont(font)

    # Fenster passend zur verfügbaren Bildschirmfläche.
    width = min(sw, max(min_width, int(sw * 0.92)))
    height = min(sh, max(min_height, int(sh * 0.90)))

    x = available.x() + (sw - width) // 2
    y = available.y() + (sh - height) // 2

    window.setGeometry(x, y, width, height)
    # A smaller monitor must also work after a DPI change.
    window.setMinimumSize(min(640, sw), min(400, sh))
