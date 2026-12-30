"""One modal session per saved WebIf profile. No passwords in profile data."""
from gui_screen_fit import ScreenDialog, ControlScrollArea, usable_size
from center_layout import ActionGrid, configure_window
from PyQt6.QtCore import QThread, Qt
from PyQt6.QtWidgets import (QMessageBox,QComboBox,QTabWidget, QDialog, QFormLayout, QHBoxLayout, QLabel,
    QLineEdit, QPlainTextEdit, QPushButton, QScrollArea, QSpinBox, QVBoxLayout, QWidget)
import cam_access as cam
from cam_text import TEXT
from receiver_dialog import ask


class Job(QThread):
    def __init__(self,parent,args,options):
        super().__init__(parent)
        self.args=args
        self.options=options
        self.error=self.challenge=None
        self.fallback={'write':'save_error','list_configs':'list_error'}.get(args[2],'remote_error')
        self.value=None

    def run(self):
        try:
            self.value=cam.operate(*self.args,**self.options)
        except cam.keys.UnknownHost as exc:
            self.challenge=cam.keys.UnknownHost(exc.endpoint,exc.key)
            self.error='key_unknown'
        except cam.CamError as exc:
            self.error=str(exc)
        except cam.transfer.StyleError as exc:
            key=str(exc)
            self.error={'key_file':'key_file','host_key':'host_key','key_changed':'key_changed'}.get(key)
            if not self.error:
                reason=cam.connection_error(exc)
                self.error=self.fallback if reason=='unreachable' and key!='ftp_connect' else reason
        except OSError as exc:
            self.error=cam.connection_error(exc)
        except Exception:
            self.error=self.fallback
        finally:
            self.args=self.options=None


class CamDialog(ScreenDialog):
    def __init__(self,parent,profile):
        super().__init__(parent)
        self.home=parent.store.home
        self.LANG=parent.LANG
        self.t=TEXT[self.LANG]
        self.initial=profile
        self.job=self.previous=self.loaded=None
        self.setWindowTitle(self.t['cam']+' · '+profile.name)
        size=parent.screen().availableGeometry()
        from system_tools import style_tools
        scale=style_tools(parent.parentWidget() or parent,self)
        configure_window(self,"receiver_center")
        limit=usable_size(size)
        self.resize(min(max(640,round(1080*scale)),limit.width()),
                    min(max(480,round(920*scale)),limit.height()))
        outer=QVBoxLayout(self)
        self.page=QTabWidget()
        self.page.setUsesScrollButtons(True)
        self.page.tabBar().setExpanding(False)
        outer.addWidget(self.page)
        def tab(key):
            scroll=ControlScrollArea()
            scroll.setWidgetResizable(True)
            panel=QWidget()
            panel.setObjectName('camPage')
            scroll.setWidget(panel)
            idx=self.page.addTab(scroll,self.t[key])
            self.page.setTabToolTip(idx,self.t[key])
            return QVBoxLayout(panel)
        connection=body=tab('connections')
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
        body=tab('service')
        form=QFormLayout()
        form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        body.addLayout(form)
        self.manager=field('manager',profile.manager,['systemd','init.d'])
        self.detected=QComboBox()
        self.detected.addItem(self.t['choose_cam'])
        self.detected.setEnabled(False)
        self.detected.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.detected.setMinimumContentsLength(18)
        form.addRow(self.t['discover'],self.detected)
        self.service=field('service',profile.service)
        def hint(*_):
            text=self.t['script_path' if self.manager.currentText()=='init.d' else 'service']
            self.service.setPlaceholderText(text)
            self.service.setToolTip(text)
        self.manager.currentTextChanged.connect(hint)
        hint()
        self.ssh_port=field('SSH · '+self.t['port'],profile.ssh_port)
        self.ssh_user=field('SSH · '+self.t['user'],profile.ssh_user)
        self.ssh_user.setPlaceholderText(profile.username)
        self.ssh_secret=field('SSH · '+self.t['pass'],password=True)
        self.user.textChanged.connect(self.ssh_user.setPlaceholderText)
        self.protocol.currentTextChanged.connect(lambda protocol:self.port.setValue(cam.transfer.TRANSPORTS[protocol]))
        self.buttons={}
        def row(layout,*keys):
            line=[]
            for key in keys:
                b=QPushButton(self.t[key])
                b.setAutoDefault(False)
                b.setObjectName('cam_'+key)
                b.setToolTip(b.text())
                b.clicked.connect(lambda _,k=key:self.act(k))
                line.append(b)
                self.buttons[key]=b
            layout.addWidget(ActionGrid(line,4))
        row(connection,'test_files')
        row(body,'test_ssh')
        def update_protocol(*_):
            button=self.buttons['test_files']
            title=self.protocol.currentText()+' · '+self.t['test_files']
            button.setText(title)
            button.setToolTip(title)
        self.protocol.currentTextChanged.connect(update_protocol)
        update_protocol()
        row(body,'discover')
        self.detected.activated.connect(self.select_service)
        row(body,'save_cam','status','start','stop')
        body=tab('editor')
        self.filename=QComboBox()
        self.listed=None
        self.filename.setPlaceholderText(self.t['choose_file'])
        self.filename.setToolTip(self.t['choose_file'])
        self.filename.setObjectName('config_files')
        self.editor=QPlainTextEdit()
        self.editor.setObjectName('cam_editor')
        self.editor.setReadOnly(True)
        self.editor.setMinimumHeight(max(110,min(round(360*scale),limit.height()//3)))
        self.editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.editor.setPlaceholderText(self.t['read'])
        self.location=QLabel()
        self.location.setTextFormat(Qt.TextFormat.PlainText)
        self.location.setWordWrap(True)
        body.addWidget(self.location)
        row(body,'list_configs')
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
        self.editor.document().modificationChanged.connect(self.dirty)
        self.changed()

    def dirty(self,modified):
        # Keep the loaded destination stable while an edit is pending.
        for w in (self.filename,self.protocol,self.manager,self.service,self.user,self.ssh_user,
                  self.binary,self.directory,self.port,self.ssh_port,self.buttons['list_configs'],
                  self.buttons['discover']):
            w.setEnabled(not modified)
        self.detected.setEnabled(not modified and self.detected.count()>1)

    def select_service(self,index):
        data=self.detected.itemData(index)
        if not data:
            return
        manager,service,binary=data
        self.manager.setCurrentText(manager)
        self.service.setText(service)
        self.binary.setText(binary)
        self.result.setText(manager+' · '+service+' · '+binary)

    def profile(self):
        return cam.Profile(self.initial.name,self.initial.host,self.user.text(),self.protocol.currentText(),
            self.port.value(),self.directory.text(),self.binary.text(),self.service.text(),
            self.manager.currentText(),self.ssh_port.value(),self.ssh_user.text())

    def changed(self,*_):
        self.versions.clear()
        self.location.setText(self.directory.text().rstrip('/')+'/'+self.filename.currentText())
        self.buttons['read'].setEnabled(False)
        self.buttons['snapshot'].setEnabled(False)
        self.buttons['write'].setEnabled(False)
        self.buttons['rollback'].setEnabled(False)
        self.editor.setReadOnly(True)
        try:
            p=self.profile()
            if self.listed!=p:
                self.listed=None
                self.filename.blockSignals(True)
                self.filename.clear()
                self.filename.blockSignals(False)
            filename=self.filename.currentText()
            if not filename:
                if not self.editor.document().isModified():
                    self.editor.clear()
                    self.loaded=self.previous=None
                return
            p.path(filename)
            self.buttons['read'].setEnabled(True)
            self.buttons['snapshot'].setEnabled(True)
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

        finally:
            self.dirty(self.editor.document().isModified())

    def discard(self):
        return not self.editor.document().isModified() or ask(self,self.t['discard'])

    def close_choice(self):
        box=QMessageBox(self)
        from system_tools import style_tools
        style_tools(self,box)
        box.setWindowTitle(self.t['editor'])
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setText(self.t['save_close'])
        if self.loaded:
            p,name=self.loaded
            box.setInformativeText(f'{p.name} · {p.protocol} {p.host}:{p.port}\n{p.path(name)}')
        roles=QMessageBox.StandardButton
        box.setStandardButtons(roles.Yes|roles.No|roles.Cancel)
        for role,label in ((roles.Yes,'yes'),(roles.No,'no'),(roles.Cancel,'cancel_close')):
            box.button(role).setText(self.t[label])
        box.setDefaultButton(roles.Cancel)
        box.setEscapeButton(roles.Cancel)
        return box.exec()

    def reject(self):
        if self.job is not None:
            return
        if self.editor.document().isModified():
            choice=self.close_choice()
            if choice==QMessageBox.StandardButton.Yes:
                self.act('write',close_after=True)
                return
            if choice!=QMessageBox.StandardButton.No:
                return
        self.secret.clear()
        self.ssh_secret.clear()
        super().reject()

    def closeEvent(self,event):
        self.reject()
        if self.isVisible():
            event.ignore()
        else:
            event.accept()

    def act(self,key,close_after=False):
        if self.job is not None:
            return
        if key=='close':
            self.reject()
            return
        try:
            self.result.clear()
            if key in ('test_ssh','discover'):
                p=cam.SSHLogin(self.initial.name,self.initial.host,self.ssh_port.value(),
                               self.ssh_user.text() or self.user.text())
            else:
                p=self.profile()
            name=self.filename.currentText()
            if key=='save_cam':
                cam.save_profile(self.home,p)
                self.result.setText(self.t['done'])
                return
            service=key in ('start','stop','status','test_ssh','discover')
            password=self.ssh_secret.text() if service else self.secret.text()
            if key=='test_files':
                details=f'{p.name} · {p.protocol} {p.host}:{p.port}'
                if p.protocol=='FTP' and not ask(self,self.t['plain'],details):
                    return
            elif key in ('test_ssh','discover'):
                details=''
            elif service:
                cam.check(p.service,'choose_cam')
                details=f'{p.name} · SSH {p.host}:{p.ssh_port}\n{p.manager} · {p.service}\n{p.binary}'
            elif key=='list_configs':
                details=f'{p.name} · {p.protocol} {p.host}:{p.port}\n{p.directory}'
                if p.protocol=='FTP' and not ask(self,self.t['plain'],details):
                    return
            else:
                cam.check(self.listed==p and name,'choose_file')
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
            if key in ('start','stop','write','rollback') and not close_after and not ask(self,self.t[key],details):
                return
            options=dict(previous=self.previous,content=self.editor.toPlainText() if key=='write' else None,
                         version=self.versions.currentData())
            self.job=Job(self,(self.home,p,key,password,name),options)
            self.job.finished.connect(lambda:self.complete(key,p,name,close_after))
            self.page.setEnabled(False)
            self.buttons['close'].setEnabled(False)
            self.result.setText(self.t['busy'])
            self.job.start()
        except cam.CamError as exc:
            self.result.setText(self.t[str(exc)])
        except Exception:
            self.result.setText(self.t['invalid'])

    def complete(self,key,p,name,close_after):
        job=self.job
        self.job=None
        self.page.setEnabled(True)
        self.buttons['close'].setEnabled(True)
        job.deleteLater()
        prefix=''
        if key in ('test_ssh','discover','start','stop','status'):
            import sys
            backend=getattr(sys.modules.get('paramiko'),'__version__','')
            prefix=f'SSH · {p.host}:{p.ssh_port} · Paramiko {backend} · '
        elif key in ('test_files','list_configs','read','write','snapshot','rollback'):
            prefix=f'{p.protocol} · {p.host}:{p.port} · '
        if key=='discover':
            self.detected.clear()
            self.detected.addItem(self.t['choose_cam'])
            self.detected.setEnabled(False)
        if job.error:
            if job.challenge is not None:
                challenge=job.challenge
                identity=f'{challenge.endpoint} · {challenge.key.get_name()}\n{challenge.fingerprint}'
                detail=self.t['key_unknown']
                if ask(self,self.t['verify_host'],identity):
                    detail=self.t['retry_host' if challenge.confirm() else 'key_changed']
                self.result.setText(detail+'\n'+identity)
                return
            detail=self.t.get(job.error,self.t['remote_error'])
            if job.error in ('key_file','key_changed','key_unknown','host_key'):
                from pathlib import Path
                detail+='\n'+str(Path.home()/'.ssh'/'known_hosts')
            self.result.setText(prefix+detail)
            return
        value,saved=job.value
        if key=='list_configs':
            self.listed=p
            self.filename.blockSignals(True)
            self.filename.clear()
            self.filename.addItems(value)
            if value:
                self.filename.setCurrentText(name if name in value else value[0])
            self.filename.setMaxVisibleItems(12)
            self.filename.blockSignals(False)
            self.changed()
            self.result.setText((self.t['done']+' · '+str(len(value)) if value else self.t['none_config'])+' · '+p.directory)
            return
        if key=='discover':
            manager,entries=value
            for service,binary in entries:
                kind='init.d' if service.startswith('/') else 'systemd'
                self.detected.addItem(kind+' · '+service+' · '+binary,(kind,service,binary))
            self.detected.setEnabled(bool(entries))
            if not self.service.text():
                self.manager.setCurrentText(manager)
            self.result.setText(manager+' · '+(self.t['choose_cam']+' ('+str(len(entries))+')'
                                             if entries else self.t['no_services']))
            return
        if key in ('test_files','test_ssh'):
            self.result.setText(prefix+self.t[value])
            return
        if key in ('start','stop','status'):
            self.result.setText(p.service+' · '+self.t[value])
            return
        if key!='snapshot':
            self.loaded=(p,name)
            self.previous=value
            self.editor.setPlainText(cam.text(value))
            self.editor.document().setModified(False)
        self.changed()
        label=self.t['saved_verified'] if key=='write' else self.t['done']
        self.result.setText(label+' · '+name+(' · '+saved.split('-',1)[1] if saved else ''))
        if close_after and key=='write':
            self.parentWidget().result.setText(label+' · '+name)
            self.reject()
