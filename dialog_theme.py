"""Theme shared by WebIF Styles and patch automation dialogs."""

from PyQt6.QtGui import QColor


def apply_dialog_theme(dialog, colors, scale):
    def color(key, default):
        selected = QColor(colors.get(key, default))
        return selected.name() if selected.isValid() else default

    bg = color("bg", "#192233")
    fg = color("fg", "#FFFFFF")
    hover = color("hover", "#385875")
    active = color("active", "#101827")
    radius = round(6 * scale)
    pad = round(6 * scale)
    font = max(8, 10 * scale)
    window = color("window_bg", "#232A34")
    canvas_text = "#101827" if QColor(window).lightness() > 150 else "#FFFFFF"
    hover_text = "#101827" if QColor(hover).lightness() > 150 else "#FFFFFF"
    indicator = round(14 * scale)
    dialog.setStyleSheet(f"""
        QDialog, QMessageBox, QScrollArea, QWidget#webifStylesPage, QGroupBox {{ background: {window}; }}
        QPushButton {{ color: {fg}; border: 1px solid #8195AB; border-radius: {radius}px;
            padding: {pad}px; font-size: {font:g}pt;
            background: qlineargradient(x1:0,y1:0,x2:0,y2:1,stop:0 {bg},stop:1 {active}); }}
        QPushButton:hover {{ background: {hover}; color: {hover_text}; border-color: #FFFFFF; }}
        QPushButton:pressed {{ background: {active}; border-color: #8195AB; }}
        QPushButton:disabled {{ color: #A4AEB9; background: #303844; }}
        QLabel, QCheckBox, QGroupBox {{ color: {canvas_text}; font-size: {font:g}pt; }}
        QDialog#patchAutomationSettings QCheckBox {{ spacing: {pad}px; }}
        QDialog#patchAutomationSettings QCheckBox::indicator {{
            width: {indicator}px; height: {indicator}px; border-radius: {radius // 2}px;
            border: 2px solid {canvas_text}; background: {window};
        }}
        QDialog#patchAutomationSettings QCheckBox::indicator:checked {{
            background: {canvas_text}; border-color: {hover};
        }}
        QDialog#patchAutomationSettings QCheckBox::indicator:disabled {{
            background: {active}; border-color: #8195AB;
        }}
        QLineEdit, QComboBox, QSpinBox, QTabBar {{ font-size: {font:g}pt; }}
        QToolTip {{ background: #152338; color: #FFFFFF; border: 1px solid #8195AB; }}
    """)
