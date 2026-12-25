"""Presentation-only closing sweep, started after the existing idle guard."""
EXIT_DURATION_MS = 1100
EXIT_HOLD_MS = 100
EXIT_CAPTIONS = {
    "de": "Programm wird beendet …",
    "en": "Closing application …",
    "it": "Chiusura dell'applicazione …",
    "gr": "Κλείσιμο εφαρμογής …",
    "pl": "Zamykanie programu …",
    "tr": "Uygulama kapatılıyor …",
}


def exit_caption(language):
    lang = str(language or "en").strip().lower()[:2]
    return EXIT_CAPTIONS.get("gr" if lang == "el" else lang, EXIT_CAPTIONS["en"])


def animate_exit(owner, quit_callback, *, animation_factory=None, schedule=None):
    """Show one visual sweep, without claiming to measure shutdown progress."""
    if animation_factory is None or schedule is None:
        from PyQt6.QtCore import QTimer, QVariantAnimation
        animation_factory = animation_factory or QVariantAnimation
        schedule = schedule or QTimer.singleShot

    if getattr(owner, "_exit_animation", None) is not None:
        return
    bar = getattr(owner, "progress_bar", None)
    if bar is None:
        schedule(EXIT_DURATION_MS, quit_callback)
        return

    hide = getattr(owner, "hide_final_label", None)
    if callable(hide):
        hide()
    for name in ("_idle_anim", "_idle_sleep_timer", "idle_blink_timer"):
        timer = getattr(owner, name, None)
        if timer is not None:
            timer.stop()

    bar.setRange(0, 100)
    bar.setInvertedAppearance(False)
    bar.setFormat(exit_caption(getattr(owner, "LANG", "en")))
    bar.setTextVisible(True)
    bar.setStyleSheet(
        "QProgressBar { background: #10151C; color: white; font-weight: bold; "
        "border: 1px solid #444444; border-radius: 6px; text-align: center; }"
        "QProgressBar::chunk { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, "
        "stop:0 #FF0000, stop:0.2 #FF7F00, stop:0.4 #FFFF00, "
        "stop:0.6 #00FF00, stop:0.8 #0000FF, stop:1 #8B00FF); border-radius: 5px; }"
    )
    bar.setValue(0)
    bar.show()

    animation = animation_factory(owner)
    owner._exit_animation = animation
    animation.setStartValue(0)
    animation.setEndValue(100)
    animation.setDuration(EXIT_DURATION_MS)
    animation.valueChanged.connect(lambda value: bar.setValue(int(value)))

    def finish():
        bar.setValue(100)
        schedule(EXIT_HOLD_MS, quit_callback)

    animation.finished.connect(finish)
    animation.start()
