#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Public launcher for OSCam Patch Manager. Run: python main.py"""

if __name__ == "__main__":
    import sys
    launch_args = sys.argv[1:]
    if launch_args[:1] in (["--cli"], ["cli"]):
        from cli import main as cli_main
        raise SystemExit(cli_main(launch_args[1:]))
    from first_start import launch_entry
    raise SystemExit(launch_entry('main'))

import os
import platform
import faulthandler
import signal
import sys

# --- NEU: Skalierungsfaktor automatisch setzen ---
if "QT_SCALE_FACTOR" not in os.environ:
    os.environ["QT_SCALE_FACTOR"] = "1.0"
# ------------------------------------------------

if hasattr(signal, "SIGUSR1"):
    faulthandler.register(signal.SIGUSR1, file=sys.stderr, all_threads=True)

if platform.system() == "Windows":
    os.environ.setdefault("QT_QUICK_BACKEND", "software")
    os.environ.setdefault("QT_OPENGL", "software")
    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "0")

# PyQt-Fehler aus Signal- und Event-Callbacks sichtbar machen
import traceback
import json



_MAIN_ERROR_TEXTS = {'de': {'header': 'UNBEHANDELTE PYTHON-AUSNAHME IN QT', 'footer': 'ENDE DES FEHLERBERICHTS'},
 'en': {'header': 'UNHANDLED PYTHON EXCEPTION IN QT', 'footer': 'END OF ERROR REPORT'},
 'it': {'header': 'ECCEZIONE PYTHON NON GESTITA IN QT', 'footer': 'FINE DEL RAPPORTO DI ERRORE'},
 'gr': {'header': 'ΜΗ ΔΙΑΧΕΙΡΙΣΜΕΝΗ ΕΞΑΙΡΕΣΗ PYTHON ΣΤΟ QT', 'footer': 'ΤΕΛΟΣ ΑΝΑΦΟΡΑΣ ΣΦΑΛΜΑΤΟΣ'},
 'pl': {'header': 'NIEOBSŁUŻONY WYJĄTEK PYTHON W QT', 'footer': 'KONIEC RAPORTU BŁĘDU'},
 'tr': {'header': 'QT İÇİNDE İŞLENMEMİŞ PYTHON İSTİSNASI', 'footer': 'HATA RAPORUNUN SONU'}}

def _main_error_language():
    try:
        config_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "config.json"
        )
        with open(config_path, "r", encoding="utf-8-sig") as handle:
            config = json.load(handle)

        if not isinstance(config, dict):
            return "de"

        lang = str(config.get("language", "de")).strip().lower()[:2]

        if lang == "el":
            lang = "gr"

        return lang if lang in _MAIN_ERROR_TEXTS else "de"

    except (OSError, ValueError, TypeError, RecursionError):
        return "de"


def _qt_exception_hook(exc_type, exc_value, exc_tb):
    lang = _main_error_language()
    print(
        f"\n========== {_MAIN_ERROR_TEXTS[lang]['header']} ==========\n",
        file=sys.__stderr__,
        flush=True,
    )
    traceback.print_exception(
        exc_type, exc_value, exc_tb, file=sys.__stderr__
    )
    print(
        f"\n========== {_MAIN_ERROR_TEXTS[lang]['footer']} ==========\n",
        file=sys.__stderr__,
        flush=True,
    )

sys.excepthook = _qt_exception_hook

from startup import main
