"""One modal session per saved WebIf profile. No passwords in profile data."""
from PyQt6.QtCore import QThread, Qt
from PyQt6.QtWidgets import (QComboBox, QDialog, QFormLayout, QHBoxLayout, QLabel,
    QLineEdit, QPlainTextEdit, QPushButton, QScrollArea, QSpinBox, QVBoxLayout, QWidget)
import cam_access as cam
from cam_text import TEXT
from receiver_dialog import ask


class Job(QThread):
    def __init__(self,parent,args,options):
        super().__init__(parent)
        self.args=args
        self.options=options
        self.error=None
        self.value=None

    def run(self):
        try:
            self.value=cam.operate(*self.args,**self.options)
        except cam.CamError as exc:
            self.error=str(exc)
        except cam.transfer.StyleError as exc:
            self.error='ssh_error' if str(exc) in ('host_key','sftp_dependency') else 'remote_error'
        except Exception:
            self.error='remote_error'
        finally:
            self.args=self.options=None


class CamDialog(QDialog):
    def __init__(self,parent,profile):
        super().__init__(parent)
        self.home=parent.store.home
        self.LANG=parent.LANG
        self.t=TEXT[self.LANG]
        self.initial=profile
        self.job=self.previous=self.loaded=None
        self.setWindowTitle(self.t['cam']+' · '+profile.name)
        size=parent.screen().availableGeometry()
        self.resize(min(860,size.width()-28),min(820,size.height()-60))
        outer=QVBoxLayout(self)
        scroll=QScrollArea()
        scroll.setWidgetResizable(True)
        self.page=QWidget()
        scroll.setWidget(self.page)
        outer.addWidget(scroll)
        body=QVBoxLayout(self.page)
        form=QFormLayout()
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        body.addLayout(form)

        def field(key,value='',options=None,password=False):
            if options:
                w=QComboBox()
                w.addItems(options)
                w.setCurrentText(value)
            elif isinstance(value,int):
                w=QSpinBox()
                w.setRange(1,65535)
                w.setValue(value)
            else:
                w=QLineEdit(value)
                if password:
                    w.setEchoMode(QLineEdit.EchoMode.Password)
            w.setObjectName(key)
            w.setToolTip(self.t.get(key,key))
            form.addRow(w.toolTip(),w)
            return w

        self.host=field('host',profile.host)
        self.host.setReadOnly(True)
        self.protocol=field('protocol',profile.protocol,list(cam.transfer.TRANSPORTS))
        self.port=field('port',profile.port)
        self.user=field('user',profile.username)
        self.secret=field('pass',password=True)
        self.directory=field('directory',profile.directory)
        self.binary=field('binary',profile.binary)
        self.manager=field('manager',profile.manager,['systemd','init.d'])
        self.service=field('service',profile.service)
        self.ssh_port=field('SSH · '+self.t['port'],profile.ssh_port)
        self.ssh_user=field('SSH · '+self.t['user'],profile.ssh_user)
        self.ssh_user.setPlaceholderText(profile.username)
        self.ssh_secret=field('SSH · '+self.t['pass'],password=True)
        self.user.textChanged.connect(self.ssh_user.setPlaceholderText)
        self.protocol.currentTextChanged.connect(lambda protocol:self.port.setValue(cam.transfer.TRANSPORTS[protocol]))
        self.buttons={}
        def row(layout,*keys):
            line=QHBoxLayout()
            for key in keys:
                b=QPushButton(self.t[key])
                b.setAutoDefault(False)
                b.setObjectName('cam_'+key)
                b.setToolTip(b.text())
                b.clicked.connect(lambda _,k=key:self.act(k))
                line.addWidget(b)
                self.buttons[key]=b
            layout.addLayout(line)
        row(body,'save_cam','status','start','stop')
        self.filename=QComboBox()
        self.filename.addItems(cam.CONFIGS)
        if '/ncam' in profile.binary:
            self.filename.setCurrentText('ncam.conf')
        self.editor=QPlainTextEdit()
        self.editor.setObjectName('cam_editor')
        self.editor.setReadOnly(True)
        self.editor.setMinimumHeight(165)
        self.editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.editor.setPlaceholderText(self.t['read'])
        body.addWidget(QLabel(self.t['editor']))
        body.addWidget(self.filename)
        body.addWidget(self.editor,1)
        row(body,'read','write','snapshot')
        self.versions=QComboBox()
        body.addWidget(QLabel(self.t['version']))
        body.addWidget(self.versions)
        row(body,'rollback')
        self.result=QLabel()
        self.result.setTextFormat(Qt.TextFormat.PlainText)
        self.result.setWordWrap(True)
        outer.addWidget(self.result)
        row(outer,'close')
        for widget in (self.filename,self.protocol,self.manager):
            widget.currentTextChanged.connect(self.changed)
        for widget in (self.service,self.user,self.ssh_user,self.binary,self.directory):
            widget.textChanged.connect(self.changed)
        for widget in (self.port,self.ssh_port):
            widget.valueChanged.connect(self.changed)
        self.changed()

    def profile(self):
        return cam.Profile(self.initial.name,self.initial.host,self.user.text(),self.protocol.currentText(),
            self.port.value(),self.directory.text(),self.binary.text(),self.service.text(),
            self.manager.currentText(),self.ssh_port.value(),self.ssh_user.text())

    def changed(self,*_):
        self.versions.clear()
        self.buttons['write'].setEnabled(False)
        self.buttons['rollback'].setEnabled(False)
        self.editor.setReadOnly(True)
        try:
            p=self.profile()
            filename=self.filename.currentText()
            p.path(filename)
            if (self.home/'cam-backups').exists():
                for n in cam.Archive(self.home,p,filename).versions():
                    self.versions.addItem(n.split('-',1)[1],n)
            if self.loaded==(p,filename):
                self.editor.setReadOnly(False)
                self.buttons['write'].setEnabled(True)
                self.buttons['rollback'].setEnabled(self.versions.count()>0)
            elif not self.editor.document().isModified():
                self.editor.clear()
                self.editor.setPlaceholderText(self.t['read'])
                self.loaded=self.previous=None
        except Exception:
            self.result.setText(self.t['invalid'])

    def discard(self):
        return not self.editor.document().isModified() or ask(self,self.t['discard'])

    def reject(self):
        if self.job is None and self.discard():
            self.secret.clear()
            self.ssh_secret.clear()
            super().reject()

    def closeEvent(self,event):
        if self.job is not None:
            event.ignore()
        else:
            super().closeEvent(event)

    def act(self,key):
        if self.job is not None:
            return
        if key=='close':
            self.reject()
            return
        try:
            self.result.clear()
            p=self.profile()
            name=self.filename.currentText()
            if key=='save_cam':
                cam.save_profile(self.home,p)
                self.result.setText(self.t['done'])
                return
            service=key in ('start','stop','status')
            password=self.ssh_secret.text() if service else self.secret.text()
            if service:
                details=f'{p.name} · SSH {p.host}:{p.ssh_port}\n{p.manager} · {p.service}\n{p.binary}'
            else:
                details=f'{p.name} · {p.protocol} {p.host}:{p.port}\n{p.path(name)}'
                if key in ('write','rollback'):
                    cam.check(self.loaded==(p,name),'conflict')
                if key in ('read','rollback') and not self.discard():
                    return
                if key=='rollback':
                    cam.check(self.versions.currentData(),'archive_error')
                    details+='\n'+self.versions.currentText()
                if p.protocol=='FTP' and not ask(self,self.t['plain'],details):
                    return
            if key in ('start','stop','write','rollback') and not ask(self,self.t[key],details):
                return
            options=dict(previous=self.previous,content=self.editor.toPlainText() if key=='write' else None,
                         version=self.versions.currentData())
            self.job=Job(self,(self.home,p,key,password,name),options)
            self.job.finished.connect(lambda:self.complete(key,p,name))
            self.page.setEnabled(False)
            self.buttons['close'].setEnabled(False)
            self.result.setText(self.t['busy'])
            self.job.start()
        except cam.CamError as exc:
            self.result.setText(self.t[str(exc)])
        except Exception:
            self.result.setText(self.t['invalid'])

    def complete(self,key,p,name):
        job=self.job
        self.job=None
        self.page.setEnabled(True)
        self.buttons['close'].setEnabled(True)
        job.deleteLater()
        if job.error:
            self.result.setText(self.t.get(job.error,self.t['remote_error']))
            return
        value,saved=job.value
        if key in ('start','stop','status'):
            self.result.setText(p.service+' · '+self.t[value])
            return
        if key!='snapshot':
            self.loaded=(p,name)
            self.previous=value
            self.editor.setPlainText(cam.text(value))
            self.editor.document().setModified(False)
        self.changed()
        self.result.setText(self.t['done']+' · '+name+(' · '+saved.split('-',1)[1] if saved else ''))
