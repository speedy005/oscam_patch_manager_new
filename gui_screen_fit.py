"""Constrain top-level windows in Qt logical pixels, including frame margins."""
from PyQt6.QtCore import QPoint, QSize, QTimer
from PyQt6.QtWidgets import QDialog, QFrame, QScrollArea, QVBoxLayout, QWidget


def usable_size(screen_rect):
    # Leave room for native borders, title bar and taskbar rounding.
    return QSize(max(1, screen_rect.width() - 32), max(1, screen_rect.height() - 72))


class ControlScrollArea(QScrollArea):
    """Keep the entire focused editor in view when space permits."""

    def reveal_control(self, control):
        body = self.widget()
        if body is None or control is None or not body.isAncestorOf(control):
            return
        center = control.mapTo(body, control.rect().center())
        view = self.viewport()
        self.ensureVisible(center.x(), center.y(),
                           min(control.width() // 2 + 3, view.width() // 2),
                           min(control.height() // 2 + 3, view.height() // 2))

    def focusNextPrevChild(self, forward):
        changed = super().focusNextPrevChild(forward)
        if changed:
            self.reveal_control(self.focusWidget())
        return changed


class ScreenFitMixin:
    """Keep content accessible on small desktops and after monitor changes."""

    minimum_frame = QSize(320, 180)
    center_on_show = True

    def make_content(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.scroll = ControlScrollArea()
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setWidgetResizable(True)
        self.body = QWidget()
        self.body.setObjectName("scrollBody")
        layout = QVBoxLayout(self.body)
        self.scroll.setWidget(self.body)
        outer.addWidget(self.scroll)
        return layout

    def fit_screen(self, center=False):
        if self.isMaximized() or self.isFullScreen() or self.isMinimized():
            return
        screen = self.screen()
        if not screen:
            return
        area = screen.availableGeometry()
        # Fractional scaling can round a native frame edge out by one logical pixel.
        if self.devicePixelRatioF() % 1 and min(area.width(), area.height()) > 2:
            area = area.adjusted(1, 1, -1, -1)
        # Use the actual frame once available, preserving large saved windows.
        margins = self.frameGeometry().size() - self.size()
        if self.isVisible() and margins.isValid():
            limit = (area.size() - margins).expandedTo(QSize(1, 1))
        else:
            limit = usable_size(area)
        self.setMinimumSize(self.minimum_frame.boundedTo(limit))
        self.resize(self.size().boundedTo(limit))
        frame = self.frameGeometry()
        point = frame.topLeft()
        if center:
            point = area.center() - QPoint(frame.width() // 2, frame.height() // 2)
        target = QPoint(max(area.left(), min(point.x(), area.right() - frame.width() + 1)),
                        max(area.top(), min(point.y(), area.bottom() - frame.height() + 1)))
        handle = self.windowHandle()
        if handle is not None and self.isVisible():
            if frame.topLeft() != target:
                handle.setFramePosition(target)
        else:
            self.move(target)

    def showEvent(self, event):
        super().showEvent(event)
        self.fit_screen(center=self.center_on_show)
        if not hasattr(self, "_screen_handle"):
            self._screen_handle = self.windowHandle()
            self._screen_handle.screenChanged.connect(self._screen_changed)
        self._screen_changed(self.screen())

    def _screen_changed(self, screen):
        previous = getattr(self, "_observed_screen", None)
        if previous is not screen:
            if previous is not None:
                for name in ("availableGeometryChanged", "logicalDotsPerInchChanged"):
                    try:
                        getattr(previous, name).disconnect(self._queue_fit)
                    except (RuntimeError, TypeError):
                        pass  # Qt may already have removed the monitor.
            self._observed_screen = screen
            if screen is not None:
                screen.availableGeometryChanged.connect(self._queue_fit)
                screen.logicalDotsPerInchChanged.connect(self._queue_fit)
        self._queue_fit()

    def _queue_fit(self, *_):
        if self.isVisible():
            QTimer.singleShot(0, self.fit_screen)


class ScreenDialog(ScreenFitMixin, QDialog):
    """Dialog with scrollable content and native window controls."""


class ScreenWindow(ScreenFitMixin, QWidget):
    center_on_show = False


class AdaptiveDialog(ScreenDialog):
    """Keep translated controls reachable when the page outgrows a small screen."""

    minimum_frame = QSize(320, 180)

    def __init__(self, owner, *, controls=False):
        super().__init__(owner)
        percent = getattr(getattr(owner, "interface_scale", None), "percent", 100)
        # Keep the scale selector usable even at the extremes of its own range.
        self.factor = 1.0 if controls else percent / 100
        font = self.font()
        font.setPointSizeF(max(8, 10 * self.factor))
        self.setFont(font)

    def fit_content(self, width, height=0):
        from PyQt6.QtWidgets import QAbstractButton
        self.body.ensurePolished()
        for button in self.body.findChildren(QAbstractButton):
            button.ensurePolished()
            button.setMinimumHeight(max(button.minimumHeight(), button.fontMetrics().height() + 8))

        layout = self.body.layout()
        layout.activate()
        limit = usable_size(self.screen().availableGeometry())
        minimum = layout.minimumSize()
        width = min(limit.width(), max(minimum.width(), round(width * self.factor)))
        height = max(round(height * self.factor), minimum.height(),
                     layout.totalHeightForWidth(width), self.body.sizeHint().height())
        if height > limit.height():
            width = min(limit.width(), width + self.scroll.verticalScrollBar().sizeHint().width())
        self.resize(width, min(height, limit.height()))
        if self.isVisible():
            self.fit_screen(center=self.center_on_show)
