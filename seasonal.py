"""Optional holiday strip. All artwork is drawn locally, with no external assets."""
from datetime import date
from math import cos, sin, tau
from time import monotonic

from PyQt6.QtCore import QEvent, QPointF, QRectF, QSize, Qt, QTimer
from PyQt6.QtGui import (QColor, QFont, QFontMetrics, QLinearGradient, QPainter,
                         QPainterPath, QPen, QPixmap, QPolygonF, QRadialGradient)
from PyQt6.QtWidgets import QMenu, QSizePolicy, QToolButton, QWidget

from button_icons import button_icon
from themes import DIFF_COLORS
from translations import TEXTS

KEY = "seasonal_mode"
MODES = ("off", "auto", "snow", "snowman", "christmas", "fireworks",
         "newyear", "easter", "halloween", "valentine")


def easter(year):
    """Gregorian Easter Sunday (Meeus/Jones/Butcher)."""
    a = year % 19
    b, c = divmod(year, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(year, month, day + 1)


def resolve(mode, day):
    if mode != "auto":
        return mode if mode in MODES else "off"
    exact = {(12, 31): "fireworks", (1, 1): "newyear",
             (2, 14): "valentine", (10, 31): "halloween"}
    if (day.month, day.day) in exact:
        return exact[day.month, day.day]
    if day.month == 12 and 24 <= day.day <= 26:
        return "christmas"
    if -2 <= (day - easter(day.year)).days <= 1:
        return "easter"
    if day.month in (12, 1, 2):
        return "snowman"
    return "off"


def mix(a, b, weight):
    left, right = QColor(a), QColor(b)
    return QColor(*(round(x*(1-weight) + y*weight)
                    for x, y in zip(left.getRgb()[:3], right.getRgb()[:3])))


def oval(p, x, y, rx, ry, ink):
    p.setBrush(QColor(ink))
    p.drawEllipse(QPointF(x, y), rx, ry)


def poly(p, ink, *points):
    p.setBrush(QColor(ink))
    p.drawPolygon(QPolygonF([QPointF(*point) for point in points]))


def spark(p, x, y, size, ink):
    poly(p, ink, *((x+cos(i*tau/8)*size*(1 if i%2==0 else .24),
                    y+sin(i*tau/8)*size*(1 if i%2==0 else .24)) for i in range(8)))


def pine(p, x, y, height, ink, decorated=False):
    p.save()
    p.translate(x, y)
    p.scale(height/75, height/75)
    for i in range(3):
        top, w = -75+i*17, 15+i*6
        poly(p, ink, (0,top),(-w,top+36),(0,top+32),(w,top+36))
        poly(p, "#c7f7ff", (0,top),(-w*.48,top+18),(-1,top+14),(w*.48,top+18))
        if decorated:
            for j in range(4):
                oval(p, (j-1.5)*w*.36, top+23+3*sin(j), 1.8, 1.8, ("#ffce50","#ff5960")[j%2])
    if decorated:
        spark(p,0,-74,9,"#ffe589")
    p.restore()


def snowman(p):
    for x,y,r in ((0,71,22),(0,39,16)):
        oval(p,x,y,r,r,"#96cdea")
        oval(p,x-2,y-2,r-2,r-2,"#f7fdff")
    for x in (-6,5):
        oval(p,x,37,1.8,2,"#122134")
    for y in (65,74):
        oval(p,0,y,2,2,"#122134")
    poly(p,"#ff882d",(-2,40),(-21,45),(-2,44))
    p.fillRect(-13,10,26,18,QColor("#173558"))
    p.fillRect(-13,21,26,6,QColor("#f8464c"))
    p.fillRect(-19,26,38,5,QColor("#102037"))
    p.fillRect(6,52,7,21,QColor("#d33254"))
    p.setBrush(QColor("#fd4258"))
    p.drawRoundedRect(QRectF(-17,49,34,9),3,3)


def bunny(p):
    for x in (-9,9):
        oval(p,x,34,7,24,"#f7f3ff")
        oval(p,x,34,3,18,"#ff99b6")
    oval(p,0,66,23,22,"#fff8ff")
    for x in (-8,8):
        oval(p,x,62,2,3,"#321445")
    oval(p,0,69,3,2,"#ff7da9")
    for x,ink in ((-27,"#dd8bff"),(24,"#ffcb42"),(6,"#6afce1")):
        oval(p,x,82,10,14,ink)
        for dx in (-6,0,6):
            oval(p,x+dx,82,1.7,1.7,"#ffffff")


def pumpkin(p):
    poly(p,"#90c051",(-3,47),(-6,29),(5,26),(3,47))
    for x in (-15,15,0):
        oval(p,x,65,17,25,"#ff9825" if not x else "#ffb13c")
    for x in (-12,12):
        poly(p,"#31122d",(x-7,54),(x+6,63),(x-7,63))
    poly(p,"#421a34",(-20,69),(-6,74),(0,70),(6,74),(20,69),(10,81),(-11,81))
    for x,y in ((-31,20),(26,14)):
        poly(p,"#070617",(x-13,y-4),(x,y),(x+13,y-4),(x+8,y+3),(x+4,y+2),(x,y+8),(x-4,y+2),(x-8,y+3))


def heart(p, x, y, scale, color):
    p.save()
    p.translate(x,y)
    p.scale(scale,scale)
    path=QPainterPath(QPointF(0,27))
    path.cubicTo(-52,-10,-20,-39,0,-18)
    path.cubicTo(20,-39,52,-10,0,27)
    p.fillPath(path,QColor(color))
    p.restore()


def landscape(p, width, scene, colors):
    """Draw the static scene in a 100-unit-high coordinate system."""
    p.setPen(Qt.PenStyle.NoPen)
    horizon = {"valentine":"#9d265d","halloween":"#753284","easter":"#28796c",
               "fireworks":"#602169","newyear":"#285499"}.get(scene,"#126b95")
    sky = QLinearGradient(0,0,0,100)
    sky.setColorAt(0,mix("#060b23",colors["active"],.12))
    sky.setColorAt(1,mix(horizon,colors["bg"],.21))
    p.fillRect(QRectF(0,0,width,100),sky)
    accent = mix(colors["hover"],"#ffffff",.48)
    for i in range(min(105,int(width/8))):
        x,y = (i*149.3+55)%width, 8+(i*19.4)%66
        if i%8:
            oval(p,x,y,.7,.7,accent)
        else:
            spark(p,x,y,3,"#d4f1ff")
    if scene in ("fireworks","newyear"):
        for i in range(int(width/17)+1):
            top=73+(i*31)%22
            p.fillRect(i*17,top,17,100-top,QColor(("#12152c","#090d23")[i%2]))
            for y in range(top+4,98,6):
                p.fillRect(i*17+4,y,3,2,QColor("#ffd689"))
    else:
        for i in range(2):
            hill=QPainterPath(QPointF(0,100))
            hill.lineTo(0,76+i*10)
            hill.cubicTo(width*.25,56+i*35,width*.6,110-i*21,width,72+i*13)
            hill.lineTo(width,100)
            p.fillPath(hill,mix(horizon,"#09142b",.45+.28*i))
        if scene not in ("valentine","easter"):
            moon=QPointF(43,32)
            glow=QRadialGradient(moon,41)
            glow.setColorAt(0,QColor("#99ffe6a4"))
            glow.setColorAt(1,QColor("#00ffc756"))
            p.fillRect(QRectF(0,0,86,75),glow)
            oval(p,43,32,14,14,"#ffde81" if scene=="halloween" else "#fff6db")
    if scene in ("snow","snowman","christmas"):
        for x,h in ((14,50),(39,36),(74,61),(107,33)):
            pine(p,x,95,h,"#103452")
        oval(p,49,105,116,18,"#ceebfa")
        oval(p,width-65,105,109,18,"#ceebfa")
        if scene in ("snow","christmas"):
            pine(p,width-111,92,76,"#115950",scene=="christmas")
        if scene!="snow":
            p.save()
            p.translate(width-70 if scene=="christmas" else width-83,0)
            snowman(p)
            p.restore()
    elif scene=="easter":
        for i in range(5):
            x=13+19*i
            oval(p,x,72+8*(i%2),9,15,("#ffc865","#ab90ff","#ff9fca")[i%3])
            p.fillRect(x-8,71+8*(i%2),16,3,QColor("#fff6e8"))
        p.save()
        p.translate(width-82,0)
        bunny(p)
        p.restore()
    elif scene=="halloween":
        p.save()
        p.translate(width-92,0)
        pumpkin(p)
        p.restore()
    elif scene=="valentine":
        for x in (63,width-77):
            heart(p,x,55,1.06,"#fa3e67")
            heart(p,x-8,48,.67,"#ffb1c7")
    p.fillRect(QRectF(0,98,width,2),accent)


def particles(p, width, scene, seconds):
    p.setPen(Qt.PenStyle.NoPen)
    if scene in ("fireworks", "newyear"):
        for i, ink in enumerate(("#56efff","#ffd265","#ff75c3","#85ffb4")):
            t = (seconds*.44 + i*.27) % 1
            x = (58, width-78, 105, width-125)[i]
            y = 33 + i*4
            if t < .2:
                spark(p, x, 96-(96-y)*t/.2, 4, ink)
                continue
            t = (t-.2)/.8
            radius = (1-(1-t)**3)*36
            p.setOpacity(1-t*t)
            p.setPen(QPen(QColor(ink), 1.65))
            for j in range(16):
                a = j*tau/16 + i
                dx,dy = radius*cos(a), radius*sin(a)
                p.drawLine(QPointF(x+.69*dx,y+.69*dy+17*t*t),
                           QPointF(x+dx,y+dy+17*t*t))
            p.setPen(Qt.PenStyle.NoPen)
            p.setOpacity(1)
        return
    for i in range(min(55, int(width/12))):
        x = (i*117.81+17+sin(seconds*.75+i)*6)%width
        y = (i*19.39+seconds*(9+i%9))%106-3
        if scene == "valentine":
            if i%2==0:
                heart(p,x,100-y,.09+.025*(i%4),"#ff9bb7")
        elif scene in ("halloween","easter"):
            if i%2==0:
                spark(p,x,100-y,2.4+sin(seconds*2+i),"#ffdd91")
        else:
            oval(p,x,y,.75+i%3*.48,.75+i%3*.48,"#dff9ff")


class SeasonalStrip(QWidget):
    """A separate layout row. The menu remains available when the row is hidden."""

    def __init__(self, owner, mode, persist):
        super().__init__(owner)
        self.owner = owner
        self.persist = persist
        self.mode = mode if mode in MODES else "off"
        self.scene = "off"
        self.cached = None
        self.button = None
        self.setFixedHeight(88)
        self.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Fixed)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self.dismiss = QToolButton(self)
        self.dismiss.setIcon(button_icon("close"))
        self.dismiss.setIconSize(QSize(18,18))
        self.dismiss.setStyleSheet("QToolButton {background:#0b1835;border:1px solid #8698bd;border-radius:6px;}"
                                   "QToolButton:hover {background:#244779;}")
        self.dismiss.clicked.connect(lambda: self.choose("off"))
        self.motion = QTimer(self)
        self.motion.setInterval(60)
        self.motion.timeout.connect(self.animate)
        self.calendar = QTimer(self)
        self.calendar.setInterval(60000)
        self.calendar.timeout.connect(self.sync)
        owner.installEventFilter(self)
        self.sync()

    def attach(self, button, palette):
        self.button = button
        self.palette_box = palette
        self.menu = QMenu(button)
        button.setMenu(self.menu)
        self.actions = {}
        for mode in MODES:
            if mode=="snow":
                self.menu.addSeparator()
            action=self.menu.addAction("")
            action.setCheckable(True)
            action.triggered.connect(lambda checked=False, m=mode: self.choose(m))
            self.actions[mode] = action
        self.menu.aboutToShow.connect(self.style_menu)
        palette.currentTextChanged.connect(self.refresh)
        self.refresh()

    def style_menu(self):
        scale = getattr(getattr(self.owner,"interface_scale",None),"percent",100)/100
        accent = mix(self.colors["hover"],"#ffffff",.5).name()
        self.menu.setStyleSheet(f"""
            QMenu {{background:#101a2d; color:#f5f8ff; border:1px solid {accent};
                font-size:{max(9,round(10*scale))}pt;}}
            QMenu::item {{padding:4px 18px 4px 34px;}}
            QMenu::item:selected {{background:{accent};color:#051023;}}
            QMenu::separator {{height:1px;background:#576984;}}
            QMenu::indicator:checked {{background:#08835d;border:2px solid white;
                width:10px;height:10px;border-radius:6px;}}
        """)

    def choose(self, mode):
        if mode not in MODES:
            return
        saved = self.persist(mode)
        if saved or mode=="off":
            self.mode = mode
            self.sync()
        else:
            self.refresh()
        if not saved:
            from patch_automation_dialogs import show_warning
            show_warning(self.owner,self.texts["seasonal"],self.texts["seasonal_save_error"])

    def sync(self):
        scene = resolve(self.mode, date.today())
        if self.scene != scene or self.button is None:
            self.scene = scene
            self.setVisible(scene!="off")
        self.refresh()
        self.schedule()

    def refresh(self):
        self.cached = None
        if self.button is None:
            return
        self.colors = DIFF_COLORS.get(self.palette_box.currentText(),DIFF_COLORS["Classics"])
        lang = getattr(self.owner,"LANG","en")
        self.texts = TEXTS.get("gr" if lang=="el" else lang, TEXTS["en"])
        self.greeting = self.texts.get("seasonal_greeting_"+self.scene,"")
        self.setAccessibleName(self.greeting)
        self.dismiss.setAccessibleName(self.texts["seasonal_close"])
        self.dismiss.setToolTip(self.texts["seasonal_close"])
        self.button.setText(self.texts["seasonal"])
        self.button.setProperty("full_text",self.texts["seasonal"])
        self.button.setToolTip(self.texts["seasonal_tip"].format(mode=self.texts["seasonal_"+self.mode]))
        for key,action in self.actions.items():
            action.setText(self.texts["seasonal_"+key])
            action.setChecked(key==self.mode)
        self.update()

    def schedule(self):
        visible = self.owner.isVisible() and not self.owner.isMinimized()
        if self.mode=="auto" and visible:
            if not self.calendar.isActive():
                self.calendar.start()
        else:
            self.calendar.stop()
        moving = (visible and self.scene!="off" and self.isVisible()
                  and getattr(self.owner,"_patch_create_worker",None) is None)
        if moving and not self.motion.isActive():
            self.motion.start()
        elif not moving:
            self.motion.stop()

    def animate(self):
        if getattr(self.owner,"_patch_create_worker",None) is not None:
            self.schedule()
        elif not self.visibleRegion().isEmpty():
            self.update()

    def eventFilter(self, watched, event):
        if event.type() in (QEvent.Type.Show, QEvent.Type.WindowStateChange):
            # Window-state events can arrive before QWidget.isMinimized() reports
            # the final state. Reconcile once Qt has delivered the transition.
            QTimer.singleShot(0, self.sync)
        elif event.type()==QEvent.Type.Hide:
            self.motion.stop()
            self.calendar.stop()
        return False

    def showEvent(self, event):
        self.schedule()
        super().showEvent(event)

    def hideEvent(self, event):
        self.motion.stop()
        super().hideEvent(event)

    def resizeEvent(self, event):
        self.cached = None
        side = max(20,round(self.height()*.28))
        self.dismiss.setGeometry(self.width()-side-6,5,side,side)
        super().resizeEvent(event)

    def paintEvent(self, event):
        if self.button is None or self.scene=="off":
            return
        # A compact banner uses the same scene proportions at high DPI.
        unit = min(self.height()/100, self.width()/540)
        if unit<=0:
            return
        width = self.width()/unit
        dpr = self.devicePixelRatioF()
        if self.cached is None or self.cached.devicePixelRatio()!=dpr:
            self.cached = QPixmap(round(self.width()*dpr),round(self.height()*dpr))
            self.cached.setDevicePixelRatio(dpr)
            self.cached.fill(QColor("#09142b"))
            with QPainter(self.cached) as p:
                p.setRenderHint(QPainter.RenderHint.Antialiasing)
                p.translate(0,(self.height()-100*unit)/2)
                p.scale(unit,unit)
                landscape(p,width,self.scene,self.colors)
                font = QFont(self.font())
                font.setBold(True)
                max_width = width-306
                for size in range(30,8,-1):
                    font.setPixelSize(size)
                    tw = QFontMetrics(font).horizontalAdvance(self.greeting)
                    if tw<=max_width:
                        break
                self.caption_width = tw+36
                p.setFont(font)
                self.caption = QRectF((width-self.caption_width)/2-12,25,self.caption_width,50)
                rect = self.caption
                p.setPen(QPen(mix(self.colors["hover"],"#ffffff",.56),1.2))
                p.setBrush(QColor("#0b1632"))
                p.drawRoundedRect(rect,22,22)
                p.setPen(QColor("#ffffff"))
                p.drawText(rect,Qt.AlignmentFlag.AlignCenter,self.greeting)
        with QPainter(self) as p:
            p.drawPixmap(0,0,self.cached)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.translate(0,(self.height()-100*unit)/2)
            p.scale(unit,unit)
            clip = QPainterPath()
            clip.addRect(0,0,width,100)
            clip.addRoundedRect(self.caption,22,22)
            p.setClipPath(clip)
            particles(p,width,self.scene,monotonic())


def install_strip(owner, layout, persist=None):
    if persist is None:
        def persist(mode):
            from config_manager import save_config
            if not save_config({KEY:mode}, silent=True):
                return False
            for field in ("current_config","cfg"):
                conf = getattr(owner,field,None)
                if isinstance(conf,dict):
                    conf[KEY]=mode
            return True

    owner.seasonal = SeasonalStrip(owner,owner.current_config.get(KEY,"off"),persist)
    layout.addWidget(owner.seasonal)
    return owner.seasonal
