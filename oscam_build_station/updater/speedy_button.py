"""Qt binding for a configured SpeedyNitro update operation."""

from http.client import HTTPConnection, HTTPException
import json
import logging
import time

from PyQt6.QtCore import QEvent, QObject, QThread, QUrl, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QMessageBox



logger = logging.getLogger(__name__)


def _check_forwarded_backend(expected_program):
    deadline = time.monotonic() + 8
    while time.monotonic() < deadline:
        connection = HTTPConnection("127.0.0.1", 8765, timeout=1)
        try:
            connection.request("GET", "/api/backend")
            response = connection.getresponse()
            body = response.read(16385)
            if response.status == 200 and len(body) <= 16384:
                payload = json.loads(body)
                if (
                    isinstance(payload, dict) and payload.get("version") == "0.1.3"
                    and (payload.get("path") == expected_program if expected_program is not None
                         else isinstance(payload.get("path"), str)
                              and payload["path"].endswith("/.local/opt/speedy/speedy_oscam_build"))
                ):
                    logger.info("Windows HTTP 200: 0.1.3, %s", expected_program)
                    return
        except (OSError, ValueError, HTTPException):
            pass
        finally:
            connection.close()
        time.sleep(0.2)
    raise RuntimeError("Das geprüfte SpeedyNitro-Backend ist über Windows nicht erreichbar.")


class _UpdateWorker(QThread):
    completed = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, operation, parent):
        super().__init__(parent)
        self.operation = operation

    def run(self):
        try:
            result = self.operation()
        except Exception as error:
            self.failed.emit(str(error))
        else:
            self.completed.emit(result)


class SpeedyUpdateButton(QObject):
    completed = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, button, operation, *, confirm=None, expected_user=None):
        super().__init__(button)
        self.button = button
        self.operation = operation
        self.confirm = confirm
        self.expected_program = (
            f"/home/{expected_user}/.local/opt/speedy/speedy_oscam_build" if expected_user else None
        )
        self.button_text = button.text()
        self.worker = None
        self.button.clicked.connect(self.start)
        self.window = button.window()
        self.window.installEventFilter(self)

    def eventFilter(self, watched, event):
        if watched is self.window and event.type() == QEvent.Type.Close and self.worker:
            event.ignore()
            return True
        return super().eventFilter(watched, event)

    @pyqtSlot()
    def start(self):
        if self.worker is not None:
            return
        if self.confirm is not None:
            confirmed = self.confirm()
            logger.info("SpeedyNitro-Dialog bestätigt: %s", confirmed)
            if not confirmed:
                return
        self.button.setEnabled(False)
        self.button.setText("SpeedyNitro wird geprüft …")
        self.button.setToolTip("WSL-Launcher läuft. Ein Update kann mehrere Minuten dauern.")
        self.worker = _UpdateWorker(self._run, self)
        self.worker.completed.connect(self._operation_completed)
        self.worker.failed.connect(self._operation_failed)
        self.worker.finished.connect(self._finished)
        self.worker.start()

    def _run(self):
        logger.info("WSL-Launcher gestartet")
        result = self.operation()
        logger.info("WSL-Launcher abgeschlossen: %s", result)
        if result in ("started", "updated"):
            _check_forwarded_backend(self.expected_program)
        elif result != "rolled_back":
            raise RuntimeError(f"Unerwartete Antwort des WSL-Launchers: {result!r}")
        return result

    @pyqtSlot(object)
    def _operation_completed(self, result):
        self.completed.emit(result)
        if result == "rolled_back":
            self.button.setToolTip("Update zurückgerollt. Die bisherige SpeedyNitro-Installation wurde wiederhergestellt.")
            QMessageBox.warning(self.window, "SpeedyNitro", self.button.toolTip())
            return
        address = "http://127.0.0.1:8765/"
        opened = QDesktopServices.openUrl(QUrl(address))
        logger.info("Browseraufruf %s: %s", address, opened)
        if opened:
            self.button.setToolTip("SpeedyNitro 0.1.3 läuft. Die Browser-Adresse ist " + address)
        else:
            self._operation_failed("Der Browser konnte nicht geöffnet werden. Adresse: " + address)

    @pyqtSlot(str)
    def _operation_failed(self, error):
        logger.error("SpeedyNitro: %s", error)
        self.button.setToolTip(error)
        self.failed.emit(error)
        QMessageBox.warning(self.window, "SpeedyNitro", error)

    @pyqtSlot()
    def _finished(self):
        self.worker.deleteLater()
        self.worker = None
        self.button.setText(self.button_text)
        self.button.setEnabled(True)
