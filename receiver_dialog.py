"""OSCam receiver tools. Operation results cross threads only as counts or fixed keys."""
from gui_screen_fit import ScreenDialog, ControlScrollArea, usable_size
from center_layout import ActionGrid, configure_window
from pathlib import Path
from datetime import datetime
import secrets
from PyQt6.QtCore import QByteArray, QMimeData, Qt, QUrl, QThread, pyqtSignal, QLocale, QDate, QTimer, QSize
from PyQt6.QtGui import QKeySequence, QDesktopServices, QPixmap, QImageReader, QIcon
from PyQt6.QtWidgets import (QApplication,QCheckBox,QComboBox,QDialog,QFileDialog,QFormLayout,
    QHBoxLayout,QLabel,QLineEdit,QMessageBox,QPlainTextEdit,QPushButton,QSpinBox,
    QTabWidget,QVBoxLayout,QWidget,QMenu,QScrollArea)
from receiver_text import LABELS
import receiver_tools as core

ROOT=Path(__file__).resolve().parent
BANNERS=ROOT/'banners'
ORIGINAL=BANNERS/'speedy005_original.png'


def texts(owner):
    return LABELS.get(owner.LANG,LABELS['en'])


def folder(owner):
    owner.app_paths.ensure_config_dir()
    return core.private_dir(owner.app_paths.config_dir/'receiver')


def ask(owner,title,details=''):
    box=QMessageBox(owner)
    from system_tools import style_tools
    style_tools(owner.window() if hasattr(owner,'color_box') else owner.parentWidget() or owner,box)
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setWindowTitle(title)
    box.setText(title+'\n'+details+'\n'+texts(owner)['confirm'])
    box.setStandardButtons(QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No)
    for role,key in ((QMessageBox.StandardButton.Yes,'yes'),(QMessageBox.StandardButton.No,'no')):
        box.button(role).setText(texts(owner)[key])
    box.setDefaultButton(QMessageBox.StandardButton.No)
    return box.exec()==QMessageBox.StandardButton.Yes


class Probe(QThread):
    result=pyqtSignal(str,int,int,dict)

    def __init__(self,parent,args,approval):
        super().__init__(parent)
        self.args=args
        self.approval=approval
        self.diagnostic={}

    def run(self):
        try:
            clients,readers,states=core.report(*self.args,approved_http=self.approval,diagnostic=self.diagnostic)
            self.result.emit('online',clients,readers,states)
        except core.WebIfError as exc:
            self.result.emit(exc.args[0],0,0,{})
        except PermissionError:
            self.result.emit('denied' if self.args[2] or self.args[3] else 'http_login',0,0,{})
        except Exception:
            self.result.emit('offline',0,0,{})
        finally:
            self.args=()


class PrivateLogInput(QPlainTextEdit):
    """Allow paste and editing without exporting selected log data."""

    def createMimeDataFromSelection(self):
        # Also covers drag and platform selection clipboards.
        return QMimeData()

    def keyPressEvent(self,event):
        if any(event.matches(key) for key in (QKeySequence.StandardKey.Copy,
                                               QKeySequence.StandardKey.Cut)):
            event.accept()
            return
        super().keyPressEvent(event)

    def createStandardContextMenu(self,*args):
        menu=super().createStandardContextMenu(*args)
        for action in menu.actions():
            if action.objectName() not in ('edit-paste','edit-delete','select-all'):
                menu.removeAction(action)
        return menu

    def contextMenuEvent(self,event):
        menu=self.createStandardContextMenu()
        try:
            menu.exec(event.globalPos())
        finally:
            menu.deleteLater()


class ReceiverDialog(ScreenDialog):
    def __init__(self,owner):
        super().__init__(owner)
        from system_tools import style_tools
        scale=style_tools(owner,self)
        configure_window(self,"receiver_center")
        self.center_on_show=False
        self.LANG=owner.LANG
        from cam_text import TEXT
        self.t=TEXT[self.LANG]
        self.store=core.Store(folder(owner))
        self.worker=None
        self.setWindowTitle(self.t['tools'])
        available=owner.screen().availableGeometry()
        self.geometry_path=self.store.home/'window.bin'
        limit=usable_size(available)
        self.resize(min(limit.width(),max(620,round(960*scale))),
                    min(limit.height(),max(480,round(820*scale))))
        if self.geometry_path.exists():
            try:
                self.restoreGeometry(QByteArray(core.bounded(self.geometry_path,4096)))
            except (OSError,ValueError):
                pass
        self.finished.connect(self.save_window)
        layout=QVBoxLayout(self)
        self.tabs=QTabWidget()
        layout.addWidget(self.tabs)
        self.result=QLabel()
        self.result.setTextFormat(Qt.TextFormat.PlainText)
        self.result.setWordWrap(True)
        self.result.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.result)
        self.close_btn=QPushButton(self.t['close'])
        self.close_btn.clicked.connect(self.reject)
        layout.addWidget(self.close_btn)
        self.profiles()
        self.logs()
        self.files()
        self.generator()
        self.reload()
        for button in self.findChildren(QPushButton):
            button.setAutoDefault(False)
            button.ensurePolished()
            button.setMinimumWidth(button.sizeHint().width())
            button.setToolTip(button.text())
        for field,key in ((self.auto,'auto'),(self.raw,'paste'),(self.preview,'copy'),
                          (self.output,'private'),(self.localport,'port')):
            field.setToolTip(self.t[key])
        self.tabs.setUsesScrollButtons(True)
        self.tabs.tabBar().setExpanding(False)
        for i in range(self.tabs.count()):
            self.tabs.setTabToolTip(i,self.tabs.tabText(i))

    def save_window(self,*_):
        try:
            core.atomic(self.geometry_path,bytes(self.saveGeometry()))
        except (OSError,ValueError):
            QMessageBox.warning(self,self.windowTitle(),self.t['geometry_error'])

    def tab(self,key):
        page=QWidget()
        page.setObjectName("camPage")
        scroll=ControlScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(page)
        self.tabs.addTab(scroll,self.t.get(key,key))
        return QVBoxLayout(page)

    def actions(self,layout,*entries):
        buttons=[]
        for key,callback in entries:
            b=QPushButton(self.t[key])
            b.setObjectName('rx_'+key)
            b.clicked.connect(lambda _,fn=callback:self.safe(fn))
            buttons.append(b)
        layout.addWidget(ActionGrid(buttons,4))

    def safe(self,fn):
        self.result.clear()
        try:
            fn()
        except core.BackupError:
            self.result.setText(self.t['backup_error'])
        except Exception:
            self.result.setText(self.t['invalid'])

    def profiles(self):
        page=self.tab('profiles')
        self.profile=QComboBox()
        self.profile.setEditable(True)
        self.profile.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.profile.activated.connect(self.select)
        self.profile.editTextChanged.connect(lambda *_: self.clear_login())
        self.ip=QLineEdit()
        self.port=QSpinBox()
        self.port.setRange(1,65535)
        self.port.setValue(8888)
        self.scheme=QComboBox()
        self.scheme.addItems(['HTTPS','HTTP'])
        self.user=QLineEdit()
        self.password=QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        form=QFormLayout()
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        for label,field in [('name',self.profile),('host',self.ip),('port',self.port),
                            ('WebIf',self.scheme),('user',self.user),('pass',self.password)]:
            field.setToolTip(self.t.get(label,label))
            form.addRow(field.toolTip(),field)
        page.addLayout(form)
        for sig in (self.ip.textChanged,self.port.valueChanged,self.scheme.currentIndexChanged):
            sig.connect(self.clear_login)
        self.actions(page,('save',self.save),('remove',self.remove),('open',self.browser),('check',self.check))
        self.actions(page,('add_image',self.add_image))
        self.actions(page,('fetch_copy',lambda:self.check(copy_result=True)),('cam',self.manage_cam))
        hint=QLabel(self.t['vault']+' · '+self.t['secure'])
        hint.setWordWrap(True)
        page.addWidget(hint)
        self.actions(page,*[(key,lambda k=key:self.login(k)) for key in ('load','store','forget')])
        self.switch_tls=QPushButton(self.t['switch_tls'])
        self.switch_tls.clicked.connect(self.use_https)
        page.addWidget(self.switch_tls)
        self.auto=QCheckBox(self.t['auto'])
        page.addWidget(self.auto)
        self.refresh_timer=QTimer(self)
        self.refresh_timer.setSingleShot(True)
        self.refresh_timer.setInterval(30000)
        self.refresh_timer.timeout.connect(self.poll)
        self.auto.clicked.connect(self.toggle_auto)
        for sig in (self.user.textChanged,self.password.textChanged,self.profile.editTextChanged,
                    self.tabs.currentChanged,self.finished):
            sig.connect(self.stop_auto)
        self.state=QLabel('—')
        self.state.setWordWrap(True)
        page.addWidget(self.state)

    def use_https(self):
        self.scheme.setCurrentIndex(0)
        self.port.setFocus()
        self.port.selectAll()

    def stop_auto(self,*_):
        self.refresh_timer.stop()
        self.auto.setChecked(False)
        self.approved_address=None

    def toggle_auto(self,enabled):
        self.stop_auto()
        if enabled:
            self.safe(self.start_auto)

    def confirm_http(self,url,automatic=False):
        warning=self.t['http_auth' if self.user.text() else 'http_warn']
        details=url+('\n'+self.t['auto'] if automatic else '')
        return ask(self,'HTTP',warning+'\n'+details)

    def start_auto(self):
        address=self.address()
        url=core.endpoint(*address)
        core.require(bool(self.user.text())==bool(self.password.text()))
        if not address[2] and not self.confirm_http(url,True):
            return
        self.approved_address=address
        self.auto.setChecked(True)
        self.poll()

    def poll(self):
        if self.auto.isChecked() and self.approved_address==self.address():
            self.safe(lambda:self.check(automatic=True))

    def clear_login(self):
        self.stop_auto()
        secure=self.scheme.currentIndex()==0
        self.switch_tls.setVisible(not secure)
        self.user.clear()
        self.password.clear()
        self.state.setText('—' if secure else self.t['http_warn'])

    def select(self,index):
        if index<0:
            return
        host,port,secure=self.store.rows[self.profile.itemText(index)]
        self.ip.setText(host)
        self.port.setValue(port)
        self.scheme.setCurrentIndex(0 if secure else 1)
        self.clear_login()

    def reload(self,name=None):
        self.profile.clear()
        self.profile.addItems(sorted(self.store.rows))
        if name in self.store.rows:
            self.profile.setCurrentText(name)
            self.profile.setCurrentIndex(self.profile.findText(name))
        self.ip.clear()
        self.clear_login()
        self.select(self.profile.currentIndex())

    def add_image(self):
        from PyQt6.QtWidgets import QInputDialog
        current=self.profile.currentText().strip()
        core.require(self.store.rows.get(current)==self.address())
        image,ok=QInputDialog.getText(self,self.t['add_image'],self.t['image_name'])
        if not ok:
            return
        name=core.image_name(current,image.strip())
        if name in self.store.rows:
            self.result.setText(self.t['image_exists'])
            return
        if ask(self,self.t['add_image'],name+' · '+core.endpoint(*self.address())):
            self.store.replace({**self.store.rows,name:self.address()})
            self.reload(name)
            self.result.setText(self.t['done'])

    def manage_cam(self):
        from cam_access import load_profile
        from cam_dialog import CamDialog
        name=self.profile.currentText().strip()
        if self.store.rows.get(name)!=self.address():
            self.result.setText(self.t['profile_hint'])
            return
        self.stop_auto()
        profile=load_profile(self.store.home,name,self.address()[0])
        dialog=CamDialog(self,profile)
        dialog.exec()
        dialog.deleteLater()

    def address(self):
        return [self.ip.text().strip(),self.port.value(),self.scheme.currentIndex()==0]

    def save(self):
        name=self.profile.currentText().strip()
        core.endpoint(*self.address())
        if name in self.store.rows and not ask(self,self.t['save'],name):
            return
        self.store.replace({**self.store.rows,name:self.address()})
        saved_address=self.address()
        login=self.user.text(),self.password.text()
        self.reload(name)
        if saved_address==self.address():
            self.user.setText(login[0])
            self.password.setText(login[1])
        self.result.setText(self.t['done'])

    def remove(self):
        name=self.profile.currentText()
        core.require(name in self.store.rows)
        if ask(self,self.t['remove'],name+'\n'+self.t['local']):
            self.store.replace({n:v for n,v in self.store.rows.items() if n!=name})
            self.reload()
            self.result.setText(self.t['done'])

    def browser(self):
        url=core.endpoint(*self.address())
        if self.address()[2] or ask(self,self.t['http_warn'],url):
            core.require(QDesktopServices.openUrl(QUrl(url)))

    def login(self,action):
        url=core.endpoint(*self.address())
        core.account(url)
        profile=self.profile.currentText().strip()
        if core.IMAGE_SEPARATOR in profile:
            core.require(self.store.rows.get(profile)==self.address())
        if action!='load' and not ask(self,self.t[action],profile+' · '+url):
            return
        try:
            data=core.vault(url,'save' if action=='store' else action,self.user.text(),self.password.text(),profile=profile)
            if data:
                self.user.setText(data[0])
                self.password.setText(data[1])
            elif action=='forget':
                self.clear_login()
            self.result.setText(self.t['done'])
        except Exception:
            self.result.setText(self.t['missing'])

    def check(self,copy_result=False,automatic=False):
        if self.worker is not None:
            return
        address=self.address()
        url=core.endpoint(*address)
        if automatic:
            core.require(self.auto.isChecked() and self.approved_address==address)
        elif not address[2] and not self.confirm_http(url):
            return
        core.require(bool(self.user.text())==bool(self.password.text()))
        core.require(self.address()==address)
        self.refresh_timer.stop()
        self.copy_result=copy_result
        self.worker=Probe(self,(*address,self.user.text(),self.password.text()),
                          None if address[2] else url)
        self.state.setText(self.t['busy'])
        self.tabs.setEnabled(False)
        self.close_btn.setEnabled(False)
        self.worker.result.connect(self.show_status)
        self.worker.finished.connect(self.finished_check)
        self.worker.start()

    def show_status(self,key,c,r,states):
        title=self.t[key].format(c=c,r=r)
        detail=self.worker.diagnostic if self.worker else {}
        display=title
        if 'code' in detail:
            display+=(f"\n{core.STATUS_PATH} · HTTP {detail['code']}"
                      f" · Content-Type {detail['media']} · {detail['stage']}")
        self.state.setText(display)
        if key!='online':
            self.stop_auto()
            self.result.setText(title)
            return
        if self.copy_result:
            lines=['OSCam · '+title]
            for name in ('connected','disconnected','error','timeout','rejected','other'):
                if states.get(name):
                    lines.append(f'{self.t[name]}: {int(states[name])}')
            self.safe(lambda:self.write_clipboard('\n'.join(lines)))

    def finished_check(self):
        self.tabs.setEnabled(True)
        self.close_btn.setEnabled(True)
        self.worker.deleteLater()
        self.worker=None
        if self.auto.isChecked():
            self.refresh_timer.start()

    def reject(self):
        if self.worker is None:
            super().reject()

    def closeEvent(self,event):
        if self.worker is not None:
            event.ignore()
        else:
            super().closeEvent(event)

    def logs(self):
        page=self.tab('logs')
        self.raw=PrivateLogInput()
        self.raw.setPlaceholderText(self.t['logs'])
        self.raw.setUndoRedoEnabled(False)
        self.preview=QPlainTextEdit()
        self.preview.setReadOnly(True)
        self.raw.textChanged.connect(self.log_edited)
        self.preview_value=''
        self.log_pending=False
        hint=QLabel(self.t['paste'])
        hint.setWordWrap(True)
        page.addWidget(hint)
        page.addWidget(self.raw)
        self.actions(page,('preview',self.summarize))
        page.addWidget(self.preview)
        self.actions(page,('copy',self.copy))

    def log_edited(self):
        self.invalidate_preview()
        self.log_pending=True

    def invalidate_preview(self):
        self.set_preview('')
        self.result.clear()

    def set_preview(self,value):
        self.log_pending=False
        self.preview_value=value
        self.preview.setPlainText(value)

    def summarize(self):
        self.invalidate_preview()
        counts=core.summary(self.raw.toPlainText())
        if not counts:
            self.result.setText(self.t['no_log'])
            return
        self.set_preview('\n'.join(f'{self.t[k]}: {v}' for k,v in counts.items()))

    def copy(self):
        if self.log_pending:
            self.summarize()
        if not self.preview_value:
            self.result.setText(self.t['no_log'])
            return
        self.write_clipboard(self.preview_value)

    def write_clipboard(self,value):
        clipboard=QApplication.clipboard()
        clipboard.setText(value)
        self.result.setText(self.t['copied'] if clipboard.text()==value else self.t['copy_error'])

    def files(self):
        page=self.tab('backup')
        note=QLabel(self.t['local'])
        note.setWordWrap(True)
        page.addWidget(note)
        self.actions(page,('backup',self.backup),('restore',self.restore))
        self.actions(page,('clean',self.clean))
        page.addStretch()

    def backup(self):
        self.result.setText(self.t['backup']+' · '+str(self.store.backup()))

    def restore(self):
        path,_=QFileDialog.getOpenFileName(self,self.t['restore'],str(self.store.backups),'ZIP (*.zip)')
        if path:
            rows=core.read_backup(Path(path))
            if ask(self,self.t['restore'],'\n'.join(rows)):
                self.store.replace(rows)
                self.reload()
                self.result.setText(self.t['done'])

    def clean(self):
        files=dict(self.store.candidates())
        if not files:
            self.result.setText(self.t['empty'])
        elif ask(self,self.t['clean'],'\n'.join(files)):
            self.result.setText(str(self.store.quarantine(files)))

    def generator(self):
        page=self.tab('oscam.conf')
        warning=QLabel(self.t['private'])
        warning.setWordWrap(True)
        page.addWidget(warning)
        self.localport=QSpinBox()
        self.localport.setRange(1024,65535)
        self.localport.setValue(8888)
        page.addWidget(QLabel(self.t['port']))
        page.addWidget(self.localport)
        self.output=QPlainTextEdit()
        self.output.setReadOnly(True)
        self.localport.valueChanged.connect(self.output.clear)
        self.actions(page,('generate',self.generate))
        page.addWidget(self.output)
        self.actions(page,('save',self.export))

    def generate(self):
        self.body=core.config(self.localport.value(),'127.0.0.1')
        self.output.setPlainText('\n'.join('httppwd = ••••••••' if line.startswith('httppwd') else line
                                           for line in self.body.splitlines()))

    def export(self):
        core.require(bool(self.output.toPlainText()))
        target=QFileDialog.getExistingDirectory(self,'oscam.conf')
        if target and ask(self,self.t['private'],str(Path(target)/'oscam.conf')):
            core.new_config(Path(target)/'oscam.conf',self.body)
            self.output.clear()
            self.body=''
            self.result.setText(self.t['done'])


def pixmap(path):
    data=core.bounded(path,8*core.MAX)
    core.require(data.startswith(b'\x89PNG\r\n\x1a\n') and data[12:16]==b'IHDR')
    w,h=int.from_bytes(data[16:20],'big'),int.from_bytes(data[20:24],'big')
    core.require(1<=h<=4096 and 1<=w<=8192 and w*h<=12000000)
    image=QPixmap()
    core.require(image.loadFromData(data,'PNG') and (image.width(),image.height())==(w,h))
    return image


def current_banner(owner):
    try:
        path=owner.app_paths.config_dir/'receiver'/'banner.png'
        core.regular(path.parent,True)
        return pixmap(path)
    except Exception:
        return pixmap(ORIGINAL)


def banner(owner):
    from PyQt6.QtCore import QBuffer, QIODevice
    from PyQt6.QtWidgets import QListWidget, QListWidgetItem, QListView, QGridLayout
    from gui_screen_fit import AdaptiveDialog

    t=texts(owner)
    d=AdaptiveDialog(owner)
    from system_tools import style_tools
    style_tools(owner,d)
    configure_window(d,"receiver_center")
    d.setWindowTitle(t['banner'])
    layout=d.make_content()
    image=QLabel()
    image.setFixedSize(300, 120)
    image.setAccessibleName(t['banner_preview'])
    image.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(image, 0, Qt.AlignmentFlag.AlignHCenter)
    gallery=QListWidget()
    gallery.setAccessibleName(t['banner'])
    gallery.setViewMode(QListView.ViewMode.IconMode)
    gallery.setMovement(QListView.Movement.Static)
    gallery.setResizeMode(QListView.ResizeMode.Adjust)
    gallery.setIconSize(QSize(180, 48))
    gallery.setGridSize(QSize(max(204,gallery.fontMetrics().horizontalAdvance("20  Orange Industrial")+24),
                              62+gallery.fontMetrics().height()))
    gallery.setMinimumHeight(124)
    gallery.setVerticalScrollMode(QListView.ScrollMode.ScrollPerPixel)

    layout.addWidget(gallery, 1)
    def show(value):
        d.selected=value
        image.setPixmap(value.scaled(image.size(),Qt.AspectRatioMode.KeepAspectRatio,
                                     Qt.TransformationMode.SmoothTransformation))

    current=current_banner(owner)
    show(current)
    pictures=[]
    original_row=-1
    match=-1
    files=[ORIGINAL]+[BANNERS/name for name in (
        'speedy005_01_Neon-Green.png',
        'speedy005_02_Ice-Blue.png',
        'speedy005_03_Red-Racing.png',
        'speedy005_04_Violet-Cyber.png',
        'speedy005_05_Gold-Black.png',
        'speedy005_06_Orange-Industrial.png',
        'speedy005_07_Ocean-Turquoise.png',
        'speedy005_08_Silver-White.png',
        'speedy005_09_Matrix-Green.png',
        'speedy005_10_Ruby-Carbon.png',
        'speedy005_11_Cobalt-Crystal.png',
        'speedy005_12_Copper-Steampunk.png',
        'speedy005_13_Pink-Synthwave.png',
        'speedy005_14_Forest-Blueprint.png',
        'speedy005_15_Monochrome.png',
        'speedy005_16_Sunset-Retro.png',
        'speedy005_17_Royal-Blue-Gold.png',
        'speedy005_18_Arctic-Ice.png',
        'speedy005_19_Yellow-Industrial.png',
        'speedy005_20_Holographic.png',
    )]
    for index,path in enumerate(files):
        try:
            picture=pixmap(path)
        except (OSError,ValueError):
            continue
        if index==0:
            original_row=len(pictures)
        name=t['original_banner'] if index==0 else f"{index:02}  "+path.stem.split('_',2)[2].replace('-',' ')
        if picture.size()==current.size() and picture.toImage()==current.toImage():
            match=len(pictures)
        pictures.append(picture)
        item=QListWidgetItem(QIcon(picture),name,gallery)
        item.setToolTip(name)
    if match>=0:
        gallery.setCurrentRow(match)
        gallery.scrollToItem(gallery.item(match))
    def preview(row):
        if 0<=row<len(pictures):
            show(pictures[row])
    gallery.currentRowChanged.connect(preview)
    gallery.itemClicked.connect(lambda item:preview(gallery.row(item)))
    def choose():
        path,_=QFileDialog.getOpenFileName(d,t['custom_png'],'','PNG (*.png)')
        if path:
            try:
                value=pixmap(Path(path))
                gallery.setCurrentRow(-1)
                show(value)
            except Exception:
                QMessageBox.warning(d,t['banner'],t['invalid'])
    def commit(reset=False):
        try:
            dest=folder(owner)/'banner.png'
            if reset:
                show(pixmap(ORIGINAL))
                if dest.exists():
                    core.regular(dest)
                    dest.unlink()
            else:
                buf=QBuffer()
                buf.open(QIODevice.OpenModeFlag.WriteOnly)
                core.require(d.selected.save(buf,'PNG'))
                data=bytes(buf.data())
                core.require(len(data)<=8*core.MAX)
                core.atomic(dest,data)
            owner.original_pixmap=d.selected
            owner._fit_header_logo()
            d.accept()
        except Exception:
            QMessageBox.warning(d,t['banner'],t['invalid'])
    row=[]
    def save():
        commit(original_row>=0 and gallery.currentRow()==original_row)
    actions=[('custom_png',choose),('save',save),
             ('reset',lambda:commit(True)),('close',d.reject)]
    for index,(key,callback) in enumerate(actions):
        b=QPushButton(t[key])
        b.setToolTip(t[key])
        b.clicked.connect(callback)
        b.setAutoDefault(False)
        b.setObjectName('banner_'+key)
        row.append(b)
    layout.addWidget(ActionGrid(row))
    d.fit_content(690,550)
    if match<0:
        d.findChild(QPushButton, "banner_save").setFocus()
    d.exec()
    d.deleteLater()


def attach(owner):
    t=texts(owner)
    def show():
        try:
            dialog=ReceiverDialog(owner)
            dialog.exec()
            dialog.deleteLater()
        except Exception:
            QMessageBox.warning(owner,'WebIf',texts(owner)['invalid'])
    def builds():
        path=Path(owner.build_log_dir or owner.app_paths.output_dir/'builds')
        if not path.is_dir() or not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
            QMessageBox.warning(owner,texts(owner)['build'],texts(owner)['invalid'])
    def mix():
        combo=owner.color_box
        if combo.count()>1:
            combo.setCurrentIndex((combo.currentIndex()+1+secrets.randbelow(combo.count()-1))%combo.count())
    def choose():
        banner(owner)
    owner.logo_label.setCursor(Qt.CursorShape.PointingHandCursor)
    owner.logo_label.mousePressEvent=lambda e: choose() if e.button()==Qt.MouseButton.LeftButton else None
    from button_icons import icon_button
    btn=icon_button('receiver_center',t['tools'])
    btn.setObjectName('rx_tools')
    btn.clicked.connect(show)
    btn.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
    menu=QMenu(btn)
    btn.customContextMenuRequested.connect(lambda point:menu.exec(btn.mapToGlobal(point)))
    buttons={key:menu.addAction(t[key],fn) for key,fn in
             [('tools',show),('banner',choose),('build',builds),('mix',mix)]}
    def refresh():
        for key,act in buttons.items():
            act.setText(texts(owner)[key])
        owner.logo_label.setToolTip(texts(owner)['banner'])
        btn.setText(texts(owner)['tools'])
        btn.setToolTip(texts(owner)['more'])
        reflow=getattr(owner,'_patch_grid_reflow',None)
        if reflow:reflow.reflow()
    menu.aboutToShow.connect(refresh)
    owner.language_box.currentIndexChanged.connect(lambda:QTimer.singleShot(0,refresh))
    refresh()
    return btn


def weekday(now,language):
    locale=QLocale('el' if language=='gr' else language)
    return locale.dayName(now.date().dayOfWeek(),QLocale.FormatType.ShortFormat)+' '+now.toString('dd.MM.yyyy')
