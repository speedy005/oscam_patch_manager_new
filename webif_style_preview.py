"""Maximizable browser preview that cannot access the network or local files."""

from PyQt6 import sip
from PyQt6.QtCore import QBuffer, QIODevice, QUrl, Qt, pyqtSignal
from PyQt6.QtWebEngineCore import (
    QWebEnginePage, QWebEngineProfile, QWebEngineSettings, QWebEngineUrlRequestInterceptor,
    QWebEngineUrlRequestJob, QWebEngineUrlSchemeHandler,
)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWidgets import QComboBox, QDialog, QHBoxLayout, QLabel, QVBoxLayout

from button_icons import icon_button
from qt_webengine_runtime import PREVIEW_SCHEME
from webif_preview_document import PAGES, preview_css, preview_document
from webif_style_manager import StyleOperation
from webif_style_texts import text


class PreviewResources(QWebEngineUrlSchemeHandler):
    def __init__(self, parent):
        super().__init__(parent)
        self.document = QUrl()
        self.routes = {}

    def publish(self, revision, html, css):
        base = f"{PREVIEW_SCHEME.decode('ascii')}://local/{revision}/"
        self.document = QUrl(base + "preview.html")
        self.routes = {
            bytes(self.document.toEncoded()): (b"text/html; charset=utf-8", html),
            bytes(QUrl(base + "style.css").toEncoded()): (b"text/css; charset=utf-8", css),
        }
        return self.document

    def requestStarted(self, job):
        resource = self.routes.get(bytes(job.requestUrl().toEncoded()))
        if job.requestMethod() != b"GET" or resource is None:
            job.fail(QWebEngineUrlRequestJob.Error.RequestDenied)
            return
        mime_type, content = resource
        device = QBuffer(job)
        device.setData(content)
        device.open(QIODevice.OpenModeFlag.ReadOnly)
        job.reply(mime_type, device)


class OfflineRequests(QWebEngineUrlRequestInterceptor):
    def __init__(self, resources, parent):
        super().__init__(parent)
        self.resources = resources

    def interceptRequest(self, info):
        url = info.requestUrl()
        if url.scheme() != "data" and bytes(url.toEncoded()) not in self.resources.routes:
            info.block(True)


class PreviewPage(QWebEnginePage):
    selected = pyqtSignal(str)

    def __init__(self, profile, resources, parent):
        super().__init__(profile, parent)
        self.resources = resources

    def acceptNavigationRequest(self, url, kind, is_main_frame):
        if not is_main_frame or url.adjusted(QUrl.UrlFormattingOption.RemoveFragment) != self.resources.document:
            return False
        if url.hasFragment():
            page = url.fragment()
            if page in PAGES:
                self.selected.emit(page)
            return False
        return kind != QWebEnginePage.NavigationType.NavigationTypeLinkClicked


from gui_screen_fit import ScreenDialog


class WebIFStylePreview(ScreenDialog):
    def __init__(self, owner, selection):
        super().__init__(owner, Qt.WindowType.Window | Qt.WindowType.WindowMinMaxButtonsHint
                         | Qt.WindowType.WindowCloseButtonHint)
        self.language = owner.language
        self.setWindowTitle(self.t("preview"))
        self.resize(1100, 760)
        self._disposed = False
        self._revision = 0
        self._worker = None
        self._cache = {}
        self._css = b""
        self._active = "status"
        self._requested = None

        self.style = QComboBox()
        self.style.setToolTip(self.t("preview_style_tooltip"))
        self.style.setAccessibleName(self.t("preview"))
        for index in range(owner.style.count()):
            self.style.addItem(owner.style.itemText(index), owner.style.itemData(index))
        self.style.setCurrentIndex(selection)

        self.section = QComboBox()
        self.section.setAccessibleName(self.t("preview_page"))
        self.section.setToolTip(self.t("preview_page"))
        for entry in PAGES:
            self.section.addItem(self.t("preview_" + entry), entry)

        self.status = QLabel(self.t("preview_sample"))
        self.status.setWordWrap(True)
        self.close_button = icon_button("close", self.t("close"))
        self.close_button.setToolTip(self.t("close"))
        self.close_button.clicked.connect(self.reject)

        toolbar = QHBoxLayout()
        toolbar.addWidget(self.style, 2)
        toolbar.addWidget(self.section, 1)
        toolbar.addWidget(self.close_button)
        layout = self.make_content()
        layout.addLayout(toolbar)
        layout.addWidget(self.status)

        self.profile = QWebEngineProfile(self)
        self.resources = PreviewResources(self.profile)
        self.profile.installUrlSchemeHandler(PREVIEW_SCHEME, self.resources)
        self.interceptor = OfflineRequests(self.resources, self.profile)
        self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.NoCache)
        self.profile.setUrlRequestInterceptor(self.interceptor)
        self.profile.downloadRequested.connect(lambda download: download.cancel())
        self.view = QWebEngineView(self)
        self.view.setContextMenuPolicy(Qt.ContextMenuPolicy.NoContextMenu)
        self.page = PreviewPage(self.profile, self.resources, self.view)
        self.view.setPage(self.page)
        for option in ("JavascriptEnabled", "JavascriptCanOpenWindows", "LocalStorageEnabled",
                       "LocalContentCanAccessFileUrls", "LocalContentCanAccessRemoteUrls",
                       "DnsPrefetchEnabled", "HyperlinkAuditingEnabled", "PluginsEnabled"):
            self.page.settings().setAttribute(getattr(QWebEngineSettings.WebAttribute, option), False)
        self.page.settings().setUnknownUrlSchemePolicy(
            QWebEngineSettings.UnknownUrlSchemePolicy.DisallowUnknownUrlSchemes
        )
        self.view.setZoomFactor(owner.font_scale)
        layout.addWidget(self.view, 1)

        self.page.selected.connect(self.select_page, Qt.ConnectionType.QueuedConnection)
        self.view.urlChanged.connect(self.follow_fragment)
        self.section.currentIndexChanged.connect(lambda: self.select_page(self.section.currentData()))
        self.style.currentIndexChanged.connect(self.change_style)
        self.change_style()

    def t(self, key):
        return text(self.language, key)

    def select_page(self, page):
        if page != self._active:
            self._active = page
            self.section.blockSignals(True)
            self.section.setCurrentIndex(self.section.findData(page))
            self.section.blockSignals(False)
            self.render()

    def follow_fragment(self, url):
        if url.adjusted(QUrl.UrlFormattingOption.RemoveFragment) == self.resources.document and url.fragment() in PAGES:
            self.select_page(url.fragment())

    def render(self):
        if self._disposed:
            return
        self._revision += 1
        html = preview_document(self.language, self._active).encode("utf-8")
        self.view.setUrl(self.resources.publish(self._revision, html, self._css))

    def change_style(self):
        if self._disposed:
            return
        self._requested = self.style.currentIndex()
        selection = self.style.currentData()
        if selection is None:
            self._css = b""
            self.status.setText(self.t("preview_sample"))
            self.render()
        elif self._requested in self._cache:
            self._css = self._cache[self._requested]
            self.status.setText(self.t("preview_sample"))
            self.render()
        elif self._worker is None:
            index = self._requested
            self.status.setText(self.t("busy"))
            worker = StyleOperation(self, lambda: preview_css(selection))
            self._worker = worker
            worker.result.connect(lambda value: self.loaded(worker, index, value))
            worker.failure.connect(lambda key: self.failed(worker, index, key))
            worker.finished.connect(lambda: self.worker_finished(worker, index))
            worker.start()

    def loaded(self, worker, index, value):
        if worker is self._worker and index == self._requested:
            # Keep only the current style in memory. Catalog changes are cheap
            # to fetch again and large embedded banners should not accumulate.
            self._cache = {index: value}
            self._css = value
            self.status.setText(self.t("preview_sample"))
            self.render()

    def failed(self, worker, index, key):
        if worker is self._worker and index == self._requested:
            self.status.setText(self.t(key))

    def worker_finished(self, worker, index):
        if worker is not self._worker:
            return
        self._worker = None
        worker.deleteLater()
        if index != self._requested:
            self.change_style()

    def reject(self):
        if self._worker is None:
            super().reject()

    def closeEvent(self, event):
        if self._worker is not None:
            event.ignore()
        else:
            super().closeEvent(event)

    def dispose(self):
        # A WebEngine page must die before its private profile.
        if self._disposed:
            return
        self._disposed = True
        worker, self._worker = self._worker, None
        if worker is not None:
            # QThread cannot be destroyed while its download is still running.
            worker.wait()
            worker.deleteLater()
        self.view.stop()
        sip.delete(self.page)
        sip.delete(self.view)
        self.profile.setUrlRequestInterceptor(None)
        self.profile.removeUrlSchemeHandler(self.resources)
        sip.delete(self.profile)
