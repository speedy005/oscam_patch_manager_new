"""Coordinate GUI shutdown without stopping Qt's delivery of worker signals."""
import threading

from PyQt6 import sip
from PyQt6.QtCore import QEvent, QObject, QProcess, QThread, QThreadPool, QTimer
from PyQt6.QtWidgets import QApplication

_WAITING = {
    "de": "Warte auf den Abschluss der Hintergrundaufgaben …",
    "en": "Waiting for background tasks to finish …",
    "it": "Attendo la fine delle attività in background …",
    "pl": "Oczekiwanie na zakończenie zadań w tle …",
    "tr": "Arka plan görevlerinin bitmesi bekleniyor …",
    "gr": "Αναμονή για την ολοκλήρωση των εργασιών παρασκηνίου …",
}


def closing(owner):
    return getattr(getattr(owner, "_shutdown", None), "pending", False)


def when_idle(owner, action):
    guard = getattr(owner, "_shutdown", None)
    if guard is None:  # standalone action mixins
        return action()
    return guard.request(action)


def resume(owner):
    guard = getattr(owner, "_shutdown", None)
    if guard is not None:
        guard.resume()


def start_owned(owner, worker):
    """Keep even an overwritten task reference alive until QThread.finished."""
    if worker.parent() is None:
        worker.setParent(owner)
        # Do not leave a deleted QObject behind in the owner's retry checks.
        def release():
            for attr, value in tuple(vars(owner).items()):
                if value is worker:
                    setattr(owner, attr, None)
            worker.deleteLater()
        worker.finished.connect(release)
    worker.start()


class Shutdown(QObject):
    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.pending = self.ready = False
        self.action = None
        self.poll = QTimer(self)
        self.poll.setInterval(30)
        self.poll.timeout.connect(self.advance)
        self.warning = QTimer(self)
        self.warning.setSingleShot(True)
        self.warning.timeout.connect(self.show_wait)
        QApplication.instance().installEventFilter(self)

    def show_wait(self):
        lang = getattr(self.owner, "LANG", "en")
        text = _WAITING.get("gr" if lang == "el" else lang, _WAITING["en"])
        self.owner.append_info(self.owner.info_text, text, "warning")
        self.owner.progress_bar.setFormat(text)
        self.owner.progress_bar.show()

    def busy(self):
        # wait(0) also checks the short interval between finished and native exit.
        threads = set(self.owner.findChildren(QThread))
        threads.update(t for t in vars(self.owner).values() if isinstance(t, QThread))
        for thread in threads:
            if sip.isdeleted(thread):
                continue
            if thread.isRunning() or not thread.wait(0):
                return True
        if any(job.state() != QProcess.ProcessState.NotRunning
               for job in self.owner.findChildren(QProcess)):
            return True
        sync = getattr(self.owner, "oscam_git_sync", None)
        future = getattr(sync, "future", None)
        return bool(self.owner.update_in_progress()
                    or getattr(self.owner, "_checking_active", False)
                    or (future is not None and not future.done())
                    or QThreadPool.globalInstance().activeThreadCount()
                    or any(t.name == "oscam-font-install" and t.is_alive()
                           for t in threading.enumerate()))

    def request(self, action):
        if self.pending:
            return False
        self.pending = True
        self.action = action
        self.was_enabled = self.owner.isEnabled()
        self.owner.setEnabled(False)
        sync = getattr(self.owner, "oscam_git_sync", None)
        if sync is not None:
            sync.stop.set()
            sync.timer.stop()
        # Only read-only checks support interruption. Transactions and builds
        # must finish normally, including their rollback and queued callbacks.
        for attr in ("_system_check_thread", "_oscam_revision_worker"):
            thread = getattr(self.owner, attr, None)
            if thread is not None and not sip.isdeleted(thread) and thread.isRunning():
                thread.requestInterruption()
        weather = getattr(self.owner, "_weather_window", None)
        if weather is not None and not sip.isdeleted(weather):
            weather.close()
        self.warning.start(1500)
        self.poll.start()
        self.advance()
        return True

    def advance(self):
        if self.ready or not self.pending or self.busy():
            return
        self.poll.stop()
        self.warning.stop()
        self.ready = True
        action, self.action = self.action, None
        try:
            if action() is False:
                self.resume()
        except Exception:
            self.resume()
            raise

    def resume(self):
        self.pending = self.ready = False
        self.owner.setEnabled(self.was_enabled)
        sync = getattr(self.owner, "oscam_git_sync", None)
        if sync is not None:
            sync.stop.clear()
            if sync.future is not None:
                sync.timer.start()
        self.owner.pbar_idle()

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.Quit and watched is QApplication.instance():
            if self.pending and not self.ready:
                return True
            if not self.pending and self.busy():
                self.request(QApplication.quit)
                return True
        return False

    def allow_close(self):
        if self.ready:
            return True
        if self.pending:
            return False
        if self.busy():
            # Never recursively close the widget from its own closeEvent.
            self.request(lambda: QTimer.singleShot(0, self.owner.close))
            return False
        self.pending = self.ready = True
        return True
