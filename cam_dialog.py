"""One modal session per saved WebIf profile. No passwords in profile data."""
from gui_screen_fit import ScreenDialog, ControlScrollArea, usable_size
from center_layout import ActionGrid, configure_window
from PyQt6.QtCore import QThread, Qt, pyqtSignal, pyqtSlot
from PyQt6.QtWidgets import (QMessageBox,QComboBox,QTabWidget, QDialog, QFormLayout, QHBoxLayout, QLabel,
    QLineEdit, QPlainTextEdit, QPushButton, QScrollArea, QSpinBox, QVBoxLayout, QWidget)
import cam_access as cam
from cam_text import TEXT
from receiver_dialog import FormPair, short_caption, ask, read_state, write_state, restore_window, profile_input, bind_profile_window


def fingerprint_dialog(parent, detail, fingerprints):
    """Compare only. A changed host key never grants trust or retries a login."""
    from gui_screen_fit import AdaptiveDialog
    from system_tools import style_tools
    t=parent.t
    dialog=AdaptiveDialog(parent)
    dialog.setProperty('receiverLayout',True)
    dialog.factor=style_tools(parent,dialog)
    dialog.setWindowTitle(t['compare_key'])
    layout=dialog.make_content()
    details=QPlainTextEdit(dialog)
    details.setReadOnly(True)
    details.setPlainText(detail)
    details.setAccessibleName(t['compare_key'])
    layout.addWidget(details,1)
    if len(fingerprints)==2:
        prompt=QLabel(t['image_hint'])
        prompt.setWordWrap(True)
        layout.addWidget(prompt)
        field=QLineEdit()
        field.setAccessibleName(t['image_hint'])
        field.setToolTip(t['image_hint'])
        field.setPlaceholderText('SHA256:…')
        prompt.setBuddy(field)
        layout.addWidget(field)
        feedback=QLabel()
        feedback.setWordWrap(True)
        layout.addWidget(feedback)
        expected=fingerprints[1].split()[-1]
        def compare(value):
            value=value.strip()
            feedback.setText(t['key_match' if value==expected else 'key_diff'] if value else '')
        field.textChanged.connect(compare)
    close=QPushButton(t['close'])
    close.setAutoDefault(False)
    close.clicked.connect(dialog.reject)
    layout.addWidget(close)
    dialog.fit_content(620,420)
    bind_profile_window(dialog,parent,"ssh-compare")
    return dialog


def trust_dialog(parent,title,details,owners):
    from gui_screen_fit import AdaptiveDialog
    from system_tools import style_tools
    t=parent.t
    dialog=AdaptiveDialog(parent)
    dialog.setProperty('receiverLayout',True)
    dialog.factor=style_tools(parent,dialog)
    dialog.setWindowTitle(title)
    layout=dialog.make_content()
    dialog.choice=None
    paths=[f'{path} · UID {uid} · GID {gid} · {mode:04o}' for path,uid,gid,mode in owners]
    text=QPlainTextEdit(dialog)
    text.setReadOnly(True)
    text.setPlainText(title+'\n'+t['owner_risk']+'\n'+'\n'.join(paths)+'\n\n'+details)
    text.setAccessibleName(t['owner_risk'])
    layout.addWidget(text,1)
    def choose(value):
        dialog.choice=value
        dialog.accept()
    for key,value in [('cancel_close',None),('trust_once','once'),('trust_save','save')]:
        button=QPushButton(t[key])
        button.setObjectName(key)
        button.setAutoDefault(False)
        button.setToolTip(t[key])
        if value is None:
            button.clicked.connect(dialog.reject)
            button.setDefault(True)
            button.setFocus()
        else:
            button.clicked.connect(lambda _,v=value:choose(v))
        layout.addWidget(ActionGrid([button]))
    dialog.fit_content(620,520)
    bind_profile_window(dialog,parent,"cam-trust")
    return dialog


class Job(QThread):
    review=pyqtSignal(object,object)
    host_review=pyqtSignal(object)
    progress=pyqtSignal(str)

    def verify_image(self, details):
        self.host_ok=False
        self.host_review.emit(details)
        return self.host_ok

    @pyqtSlot(object)
    def show_image(self, details):
        profile,host,port,kind,old,new,others,conflict=details
        owner=self.parent()
        t=owner.t
        lines=[f'{profile} · SSH {host}:{port}',kind]
        if old:
            lines.append(t['trusted_key']+' · '+old)
        lines.append(t['received_key']+' · '+new)
        if others:
            lines.append(t['other_images']+' · '+', '.join(others))
        box=QMessageBox(owner)
        box.setTextFormat(Qt.TextFormat.PlainText)
        from system_tools import style_tools
        style_tools(owner,box)
        box.setWindowTitle(t['image_key'])
        box.setText('\n'.join(lines+[t['wrong_image' if conflict else 'check_image']]))
        cancel=box.addButton(t['cancel_close'],QMessageBox.ButtonRole.RejectRole)
        accept=None if conflict else box.addButton(t['connect_image'],QMessageBox.ButtonRole.AcceptRole)
        box.setDefaultButton(cancel)
        box.exec()
        self.host_ok=accept is not None and box.clickedButton() is accept
        if self.host_ok and old!=new:
            self.enrolling=profile


    def confirm_rollout(self,action,*args):
        self.service_action=action
        return self.confirm(*args)

    def confirm(self,spec,snapshot,owners=None):
        self.approved=False
        self.review.emit(spec,(snapshot,owners))
        return self.approved

    @pyqtSlot(object,object)
    def show_review(self,spec,payload):
        snapshot,owners=payload
        # The QThread object lives in the GUI thread. The worker waits here
        # without sending any action or persisting an approval.
        owner=self.parent()
        p,key=self.args[1:3]
        key=getattr(self,'service_action',key)
        t=owner.t
        details=[f'{p.name} · SSH {p.host}:{p.ssh_port}',cam.script_path(p.service),p.binary]
        if spec:
            if spec.config:details.append(spec.config)
            if snapshot[1]:details.append('PID · '+', '.join(r[0] for r in snapshot[1]))
            if key in ('stop','restart') and spec.by_name:
                details.append(t['native_name'].format(name=p.binary.rsplit('/',1)[1]))
            if spec.cleanup:details.append(t['native_file']+'\n'+spec.cleanup)
        if key=='restart':
            details.append(t['restart_hint'])
        if owners:
            dialog=trust_dialog(owner,t[key],'\n'.join(details),owners)
            if dialog.exec():
                self.approved=dialog.choice
            dialog.deleteLater()
            return
        self.approved=ask(owner,t[key],'\n'.join(details))


    def __init__(self,parent,args,options):
        super().__init__(parent)
        self.args=args
        if args[2].startswith('roll_'):
            self.progress.connect(parent.result.setText)
            options['progress']=self.progress.emit
            options['language']=parent.LANG
        self.strict_keys=args[2] in ('doctor','remote343') or bool(getattr(parent,'sync_phase',None))
        self.image_names=()
        self.enrolling=None
        if cam.core.IMAGE_SEPARATOR in args[1].name:
            prefix=args[1].name.split(cam.core.IMAGE_SEPARATOR,1)[0]+cam.core.IMAGE_SEPARATOR
            self.image_names=tuple(n for n,row in parent.parentWidget().store.rows.items()
                                   if n.startswith(prefix) and row[0]==args[1].host)
            self.host_review.connect(self.show_image,Qt.ConnectionType.BlockingQueuedConnection)
        if args[2] in ('roll_transfer','roll_restore','roll_resume'):
            self.review.connect(self.show_review,Qt.ConnectionType.BlockingQueuedConnection)
            options['service_confirm']=self.confirm_rollout
        if args[2] in ('start','stop','restart') and args[1].manager=='init.d':
            self.review.connect(self.show_review,Qt.ConnectionType.BlockingQueuedConnection)
            options['confirm']=self.confirm
        self.options=options
        self.fingerprints=()
        self.error=self.challenge=None
        self.fallback={'write':'save_error','list_configs':'list_error'}.get(args[2],'remote_error')
        self.value=None

    def run(self):
        token=cam.keys.image_review.set((self.image_names,self.verify_image)
                                        if not self.strict_keys and cam.core.IMAGE_SEPARATOR in self.args[1].name else None)
        try:
            if self.args[2] in ('browse','discover'):
                self.options['cancelled']=self.isInterruptionRequested
            if self.args[2] in ('doctor','remote343'):
                from cam_review import remote
                self.value=remote(*self.args[:2],self.args[3],self.args[2],TEXT[self.options['language']]),None
            elif self.args[2].startswith('roll_'):
                from cam_rollout import execute
                self.value=execute(*self.args,**self.options)
            else:
                self.value=cam.operate(*self.args,**self.options)
        except cam.keys.ImageReviewCancelled:
            self.error='cancel_close'
        except cam.keys.ImageKeyRequired:
            self.error='image_hint'
        except cam.keys.ImageKeyMismatch as exc:
            self.error='key_changed'
            self.fingerprints=exc.args
        except cam.keys.UnknownHost as exc:
            self.challenge=cam.keys.UnknownHost(exc.endpoint,exc.key)
            self.error='key_unknown'
        except cam.CamError as exc:
            self.error=str(exc)
            self.fingerprints=getattr(exc,"fingerprints",())
        except cam.transfer.StyleError as exc:
            key=str(exc)
            self.fingerprints=cam.transfer_fingerprints(exc)
            self.error={'key_file':'key_file','host_key':'host_key','key_changed':'key_changed'}.get(key)
            if not self.error:
                reason=cam.connection_error(exc)
                self.error=self.fallback if reason=='unreachable' and key!='ftp_connect' else reason
        except OSError as exc:
            self.error=cam.connection_error(exc)
        except Exception:
            self.error=self.fallback
        finally:
            cam.keys.image_review.reset(token)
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
        self.setProperty('receiverLayout',True)
        scale=style_tools(parent.parentWidget() or parent,self)
        configure_window(self,"receiver_center")
        limit=usable_size(size)
        self.resize(min(max(900,round(1140*scale)),limit.width()),
                    min(max(700,round(880*scale)),limit.height()))
        self.geometry_path=self.home/('cam-window-'+profile.id+'.bin')
        self.view_path=self.home/('cam-view-'+profile.id+'.json')
        self.view=read_state(self.view_path)
        self.saved_profile=profile
        self.center_on_show=not self.geometry_path.is_file()
        restore_window(self,self.geometry_path)
        self.finished.connect(self.save_view)
        outer=QVBoxLayout(self)
        outer.setContentsMargins(6,6,6,6)
        outer.setSpacing(4)
        self.page=QTabWidget()
        self.page.setUsesScrollButtons(True)
        self.page.tabBar().setExpanding(False)
        self.page.setElideMode(Qt.TextElideMode.ElideNone)
        self.page.setDocumentMode(True)
        outer.addWidget(self.page)
        def tab(key):
            scroll=ControlScrollArea()
            scroll.setWidgetResizable(True)
            panel=QWidget()
            panel.setObjectName('camPage')
            scroll.setWidget(panel)
            idx=self.page.addTab(scroll,self.t[key])
            self.page.setTabToolTip(idx,self.t[key])
            layout=QVBoxLayout(panel)
            layout.setContentsMargins(6,5,6,5)
            layout.setSpacing(4)
            return layout
        connection=body=tab('connections')
        form=QFormLayout()
        form.setVerticalSpacing(3)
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
            label=QLabel(w.toolTip())
            label.setWordWrap(True)
            label.setBuddy(w)
            form.addRow(label,w)
            return w

        self.host=field('host',profile.host)
        self.host.setReadOnly(True)
        self.protocol=field('protocol',profile.protocol,list(cam.transfer.TRANSPORTS))
        self.port=field('port',profile.port)
        self.user=field('user',profile.username)
        self.secret=field('pass',password=True)
        self.directory=field('directory',profile.directory)
        self.binary=field('binary',profile.binary)
        self.binary.setPlaceholderText('/usr/bin/oscam')
        self.directory.setPlaceholderText('/etc/tuxbox/config/oscam')
        body=tab('service')
        fields=FormPair(body.parentWidget())
        body.addWidget(fields)
        form=fields.left
        if size.width()<620:
            form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
        self.manager=field('manager',profile.manager,['systemd','init.d'])
        self.search_dir=field('search_dir',profile.search_dir)
        self.detected=QComboBox()
        self.detected.addItem(self.t['choose_cam'])
        self.detected.setEnabled(False)
        self.detected.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.detected.setMinimumContentsLength(8 if size.width()<620 else 18)
        caption=QLabel(self.t['installed'])
        caption.setWordWrap(True)
        caption.setBuddy(self.detected)
        form.addRow(caption,self.detected)
        self.detected.setToolTip(self.t['inventory_hint'])
        self.detected.setMaxVisibleItems(12)
        self.filter=QLineEdit()
        self.filter.setPlaceholderText(self.t['filter_cam'])
        self.filter.setToolTip(self.t['filter_cam'])
        caption=QLabel(self.t['filter_cam'])
        caption.setWordWrap(True)
        caption.setBuddy(self.filter)
        form.addRow(caption,self.filter)
        self.filter.textChanged.connect(self.filter_results)
        self.service=field('service',profile.service)
        def hint(*_):
            text=self.t['script_path' if self.manager.currentText()=='init.d' else 'service']
            self.service.setPlaceholderText(text)
            self.service.setToolTip(text)
        self.browse_actions=[]
        for kind in ('binary','directory','service','search_dir'):
            field_edit=getattr(self,kind)
            from PyQt6.QtWidgets import QStyle
            action=field_edit.addAction(self.style().standardIcon(QStyle.StandardPixmap.SP_DirOpenIcon),
                                        QLineEdit.ActionPosition.TrailingPosition)
            action.setToolTip(self.t['browse']+' · '+self.t[kind])
            action.triggered.connect(lambda _,k=kind:self.browse(k,'/'))
            self.browse_actions.append(action)
        self.manager.currentTextChanged.connect(hint)
        hint()
        form=fields.right
        self.ssh_port=field('SSH · '+self.t['port'],profile.ssh_port)
        self.ssh_user=field('SSH · '+self.t['user'],profile.ssh_user)
        self.ssh_user.setPlaceholderText(profile.username)
        self.ssh_secret=field('SSH · '+self.t['pass'],password=True)
        self.user.textChanged.connect(self.ssh_user.setPlaceholderText)
        self.ports=dict(cam.transfer.TRANSPORTS)
        for protocol,value in self.view.get('ports',{}).items() if isinstance(self.view.get('ports'),dict) else ():
            if protocol in self.ports and type(value) is int and 1<=value<=65535:
                self.ports[protocol]=value
        self.ports[profile.protocol]=profile.port
        self.saved_ports=self.ports.copy()
        self.port.valueChanged.connect(lambda value:self.ports.update({self.protocol.currentText():value}))
        self.protocol.currentTextChanged.connect(lambda protocol:self.port.setValue(self.ports[protocol]))
        self.buttons={}
        def row(layout,*keys):
            line=[]
            for key in keys:
                b=QPushButton(short_caption(self.t[key],size.width()) if size.width()<620 else self.t[key])
                b.setAutoDefault(False)
                b.setObjectName('cam_'+key)
                b.setToolTip(b.text())
                b.clicked.connect(lambda _,k=key:self.act(k))
                line.append(b)
                self.buttons[key]=b
            layout.addWidget(ActionGrid(line,4))
        # Clear typed and loaded secrets before another endpoint can use them.
        for signal in (self.protocol.currentTextChanged,self.port.valueChanged,self.user.textChanged):
            signal.connect(lambda *_: self.secret.clear())
        for signal in (self.ssh_port.valueChanged,self.ssh_user.textChanged,self.user.textChanged):
            signal.connect(lambda *_: self.ssh_secret.clear())
        for page, channel in ((connection,'files'),(body,'ssh')):
            actions=[]
            for operation in ('load','store','forget'):
                button=QPushButton(self.t[operation])
                button.setObjectName('cam_'+channel+'_'+operation)
                button.setToolTip(self.t[operation]+' · '+self.t['vault'])
                button.clicked.connect(lambda _,c=channel,a=operation:self.login(c,a))
                actions.append(button)
            page.addWidget(ActionGrid(actions,3))
            if cam.core.IMAGE_SEPARATOR in profile.name:
                pin=QPushButton(short_caption(self.t['image_key'],size.width()))
                pin.setObjectName('pin_'+channel)
                pin.setToolTip(self.t['image_hint'])
                pin.clicked.connect(lambda _,c=channel:self.confirm_image_key(c))
                if channel=='files':
                    pin.setVisible(self.protocol.currentText()=='SFTP')
                    self.protocol.currentTextChanged.connect(lambda value,b=pin:b.setVisible(value=='SFTP'))
                page.addWidget(ActionGrid([pin]))
        row(connection,'test_files')
        row(body,'test_ssh','discover')
        def update_protocol(*_):
            button=self.buttons['test_files']
            title=self.protocol.currentText()+' · '+self.t['test_files']
            button.setText(short_caption(title,size.width()))
            button.setToolTip(title)
        self.protocol.currentTextChanged.connect(update_protocol)
        self.protocol.currentTextChanged.connect(self.restore_transfer_login)
        update_protocol()
        self.detected.activated.connect(self.select_service)
        row(body,'save_cam','status','doctor')
        row(body,'start','stop','restart')
        self.revoke_trust=QPushButton(short_caption(self.t['trust_revoke'],size.width()))
        self.revoke_trust.setToolTip(self.t['trust_revoke'])
        self.revoke_trust.clicked.connect(self.revoke_native_trust)
        self.trust_row=ActionGrid([self.revoke_trust])
        body.addWidget(self.trust_row)
        self.refresh_trust()
        self.buttons['restart'].setToolTip(self.t['restart_hint'])
        body=tab('editor')
        self.filename=QComboBox()
        self.listed=None
        self.filename.setPlaceholderText(self.t['choose_file'])
        self.filename.setToolTip(self.t['choose_file'])
        self.filename.setObjectName('config_files')
        self.editor=QPlainTextEdit()
        self.editor.setObjectName('cam_editor')
        from PyQt6.QtGui import QPalette,QFontDatabase
        self.editor.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
        self.editor.ensurePolished()
        color=self.editor.palette().color(QPalette.ColorRole.Base)
        rgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in color.getRgbF()[:3]]
        light=sum(v*w for v,w in zip(rgb,(.2126,.7152,.0722)))
        ink='#000000' if light>.179 else '#ffffff'
        self.editor.setStyleSheet('QPlainTextEdit#cam_editor {color:'+ink+';background:'+color.name()+';}')
        self.editor.setReadOnly(True)
        self.editor.setMinimumHeight(max(64,min(round(240*scale),limit.height()//5)))
        self.filename.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.filename.setMinimumContentsLength(12)
        self.editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.editor.setPlaceholderText(self.t['read'])
        self.location=QLabel()
        self.location.setTextFormat(Qt.TextFormat.PlainText)
        self.location.setWordWrap(True)
        body.addWidget(self.location)
        files=QVBoxLayout() if size.width()<810 else QHBoxLayout()
        files.addWidget(self.filename,1)
        row(files,'list_configs')
        body.addLayout(files)
        body.addWidget(self.editor,1)
        row(body,'read','write','snapshot')
        row(body,'audit','local343','remote343')
        self.versions=QComboBox()
        versions=QVBoxLayout() if size.width()<810 else QHBoxLayout()
        versions.addWidget(QLabel(self.t['version']))
        self.versions.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        versions.addWidget(self.versions,1)
        row(versions,'rollback')
        body.addLayout(versions)
        from cam_rollout_dialog import Panel
        self.rollout=Panel(self,tab('rollout'))
        self.result=QLabel()
        self.result.setTextFormat(Qt.TextFormat.PlainText)
        self.result.setWordWrap(True)
        self.result.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse | Qt.TextInteractionFlag.TextSelectableByKeyboard)
        status=ControlScrollArea()
        status.setWidgetResizable(True)
        status.setWidget(self.result)
        status.setMaximumHeight(self.result.fontMetrics().height()*(3 if limit.height()<600 else 5)+8)
        status.setMinimumHeight(self.result.fontMetrics().height()*2+8)
        outer.addWidget(status)
        self.cancel_scan=QPushButton(self.t['cancel_close'])
        self.cancel_scan.setAutoDefault(False)
        self.cancel_scan.setToolTip(self.t['cancel_close'])
        self.cancel_scan.clicked.connect(self.cancel_search)
        self.cancel_scan.hide()
        outer.addWidget(self.cancel_scan)
        row(outer,'close')
        for widget in (self.filename,self.protocol,self.manager):
            widget.currentTextChanged.connect(self.changed)
        for widget in (self.service,self.user,self.ssh_user,self.binary,self.directory):
            widget.textChanged.connect(self.changed)
        for widget in (self.port,self.ssh_port):
            widget.valueChanged.connect(self.changed)
        self.editor.document().modificationChanged.connect(self.dirty)
        self.changed()
        self.filename.currentTextChanged.connect(self.remember_file)
        self.search_dir.textChanged.connect(self.changed)
        tab_index=self.view.get('tab')
        if type(tab_index) is int and 0<=tab_index<self.page.count():
            self.page.setCurrentIndex(tab_index)
        self.restore_logins()

    def remember_file(self,name):
        if self.listed and name in cam.CONFIGS:
            self.view['directory']=self.listed.directory
            self.view['file']=name
            self.filename.setToolTip(name)

    def save_view(self,*_):
        try:
            cam.core.atomic(self.geometry_path,bytes(self.saveGeometry()))
            write_state(self.view_path,tab=self.page.currentIndex(),ports=self.saved_ports,
                        directory=self.view.get('directory',''),file=self.view.get('file',''))
        except (ValueError,OSError):
            QMessageBox.warning(self,self.windowTitle(),self.t['geometry_error'])

    def restore_transfer_login(self,protocol):
        try:
            identifier=cam.credential_id(self.initial.name,self.initial.host,protocol,
                                         self.port.value(),self.user.text())
            self.secret.setText(cam.credential('load',identifier))
        except cam.CamError:
            self.secret.clear()

    def restore_logins(self):
        p=self.initial
        for field,protocol,port,user in ((self.secret,p.protocol,p.port,p.username),
                (self.ssh_secret,'SSH',p.ssh_port,p.ssh_user or p.username)):
            try:
                identifier=cam.credential_id(p.name,p.host,protocol,port,user)
                field.setText(cam.credential('load',identifier))
            except cam.CamError:
                field.clear()

    def dirty(self,modified):
        if hasattr(self,'rollout'):
            modified=modified or self.rollout.script.document().isModified()
        # Keep the loaded destination stable while an edit is pending.
        for w in (self.filename,self.protocol,self.manager,self.service,self.user,self.ssh_user,
                  self.binary,self.directory,self.port,self.ssh_port,self.buttons['list_configs'],
                  self.buttons['discover'],self.search_dir):
            w.setEnabled(not modified)
        self.detected.setEnabled(not modified and self.detected.count()>1)

    def cancel_search(self):
        if self.job and self.job.args and self.job.args[2] in ('browse','discover'):
            self.job.requestInterruption()

    def filter_results(self,text):
        for row in range(1,self.detected.count()):
            self.detected.view().setRowHidden(row,text.casefold() not in self.detected.itemText(row).casefold())

    def browse(self,kind,folder,offset=0):
        if self.job is not None or self.editor.document().isModified():
            return
        self.browse_offset=offset
        self.browse_target=(kind,folder)
        self.act('browse')

    def choose_path(self,entries,more=False):
        from PyQt6.QtWidgets import QInputDialog
        from pathlib import PurePosixPath
        kind,folder=self.browse_target
        choices={}
        if folder!='/':
            choices['..']=('folder',str(PurePosixPath(folder).parent))
            if kind in ('directory','search_dir'):
                choices[self.t['use_dir']]=('select',folder)
        for tag,path in entries:
            choices[path+('/' if tag=='folder' else '')]=(tag,path)
        if self.browse_offset:choices['◀  '+str(self.browse_offset)]=('page',self.browse_offset-200)
        if more:choices['▶  '+str(self.browse_offset+201)]=('page',self.browse_offset+200)
        if not choices:
            self.result.setText(self.t['none_config'])
            return
        chosen,ok=QInputDialog.getItem(self,self.t['browse'],self.t[kind]+' · '+folder,list(choices),0,False)
        if not ok or chosen not in choices:return
        tag,path=choices[chosen]
        if tag=='page':
            self.browse(kind,folder,path)
            return
        if tag=='folder':
            self.browse(kind,path)
            return
        if kind=='service':self.manager.setCurrentText('init.d')
        getattr(self,kind).setText(path)
        self.result.setText(path)

    def select_service(self,index):
        data=self.detected.itemData(index)
        if not data:
            return
        manager,service,binary,*extras=data
        if extras:
            from PyQt6.QtWidgets import QInputDialog
            choices,state,verified=extras
            previous=self.directory.text()
            if previous and previous not in choices:
                choices=(*choices,previous)
            directory=choices[0] if len(choices)==1 else ''
            if len(choices)>1:
                directory,ok=QInputDialog.getItem(self,self.t['config_pick'],binary,list(choices),0,False)
                if not ok:return
            if directory:
                self.directory.setText(directory)
        self.manager.setCurrentText(manager)
        self.service.setText(service)
        self.binary.setText(binary)
        summary=(manager+' · '+service if service else self.t['observe'])+' · '+binary
        if extras:
            summary=self.t[state]+' · '+summary
            if service and not verified:summary+=' · '+self.t['observe']
            summary+='\n'+(self.directory.text() or self.t['config_pick'])
        self.result.setText(summary)

    def refresh_trust(self):
        import cam_trust
        self.trust_row.setVisible(cam_trust.record(self.home,self.initial).is_file())

    def revoke_native_trust(self):
        import cam_trust
        if self.job is None and ask(self,self.t['trust_revoke'],self.initial.name):
            try:
                cam_trust.revoke(self.home,self.initial)
                self.result.setText(self.t['done'])
            except (OSError,TimeoutError):
                self.result.setText(self.t['save_error'])
            self.refresh_trust()

    def profile(self):
        return cam.Profile(self.initial.name,self.initial.host,self.user.text(),self.protocol.currentText(),
            self.port.value(),self.directory.text(),self.binary.text(),self.service.text(),
            self.manager.currentText(),self.ssh_port.value(),self.ssh_user.text(),self.search_dir.text().strip())

    def scoped_editor(self,p):
        return (self.rollout.bound==p and self.rollout.scope and p.protocol=='SFTP'
                and p.port==p.ssh_port and p.username==(p.ssh_user or p.username))

    def changed(self,*_):
        if hasattr(self,'rollout'):
            self.rollout.refresh()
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
            archive=None
            if self.scoped_editor(p):
                from cam_store import ScopedArchive,reopen
                archive=ScopedArchive(self.home,reopen(p,self.rollout.scope),filename)
            else:
                from cam_store import unassigned_editor
                archive=unassigned_editor(self.home,p,filename)
            if archive:
                for n in archive.versions():
                    role='config_edited' if n.endswith('.edited.enc') else 'roll_current'
                    self.versions.addItem(self.t[role]+' · '+n.split('-',1)[1],n)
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
        if not self.rollout.discard():
            return
        if self.editor.document().isModified():
            choice=self.close_choice()
            if choice==QMessageBox.StandardButton.Yes:
                self.act('write',close_after=True)
                return
            if choice!=QMessageBox.StandardButton.No:
                return
        try:
            current=self.profile()
        except (ValueError,cam.CamError):
            current=None
        if current!=self.saved_profile or self.ports!=self.saved_ports:
            box=QMessageBox(self)
            box.setTextFormat(Qt.TextFormat.PlainText)
            box.setWindowTitle(self.windowTitle())
            box.setText(self.t['save_cam']+' · '+self.initial.name+'?')
            roles=QMessageBox.StandardButton
            box.setStandardButtons(roles.Yes|roles.No|roles.Cancel)
            for role,key in ((roles.Yes,'yes'),(roles.No,'no'),(roles.Cancel,'cancel_close')):
                box.button(role).setText(self.t[key])
            box.setDefaultButton(roles.Cancel)
            choice=box.exec()
            if choice==roles.Yes:
                self.act('save_cam')
                if self.saved_profile!=current or self.ports!=self.saved_ports:
                    return
            elif choice!=roles.No:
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

    def confirm_image_key(self,channel):
        if self.job is not None or cam.core.IMAGE_SEPARATOR not in self.initial.name:
            return
        if channel=='files' and self.protocol.currentText()!='SFTP':
            return
        port=(self.ssh_port if channel=='ssh' else self.port).value()
        host=self.initial.host
        target=f'{self.initial.name} · {host}:{port}'
        title=self.t['image_key']
        text,ok=profile_input(self,title,target+'\n'+self.t['image_hint'])
        if not ok:
            return
        try:
            fingerprint=cam.keys.verified_fingerprint(text.strip())
            account=cam.keys.image_id(self.initial.name,host,port)
            vault=cam.transfer.Vault()
            prior=vault.get(account)
            if prior:
                prior=cam.keys.verified_fingerprint(prior)
                target+='\n'+self.t['trusted_key']+' · '+prior
            if ask(self,title,target+'\n'+self.t['image_hint']+'\n'+fingerprint):
                if vault.get(account)!=prior:
                    self.result.setText(self.t['conflict'])
                    return
                vault.put(account,fingerprint)
                self.result.setText(self.t['done'])
        except ValueError:
            self.result.setText(self.t['image_hint'])
        except Exception:
            self.result.setText(self.t['keyring'])

    def login(self,channel,operation):
        if self.job is not None:
            return
        ssh=channel=='ssh'
        field=self.ssh_secret if ssh else self.secret
        protocol='SSH' if ssh else self.protocol.currentText()
        port=(self.ssh_port if ssh else self.port).value()
        user=(self.ssh_user.text() or self.user.text()) if ssh else self.user.text()
        try:
            identifier=cam.credential_id(self.initial.name,self.initial.host,protocol,port,user)
            target=f'{self.initial.name} · {protocol} · {self.initial.host}:{port} · {user}'
            if operation!='load' and not ask(self,self.t[operation],target):
                return
            if operation=='load':
                field.clear()
                field.setText(cam.credential(operation,identifier))
            elif operation=='store':
                cam.credential(operation,identifier,field.text())
            elif operation=='forget':
                cam.credential(operation,identifier)
                field.clear()
            self.result.setText(self.t['done'])
        except cam.CamError as exc:
            self.result.setText(self.t.get(str(exc),self.t['invalid']))
        except Exception:
            self.result.setText(self.t['keyring'])

    def act(self,key,close_after=False,*,roll_guard=None):
        if self.job is not None:
            return
        phase=getattr(self,'sync_phase',None)
        if phase and key!='close':
            if phase=='prepare' and key in ('roll_fetch','roll_select','roll_configs','roll_compare','test_ssh','doctor'):
                try:
                    valid=self.profile()==self.initial
                except (ValueError,cam.CamError):
                    valid=False
                if not valid:
                    self.result.setText(self.t['conflict'])
                    return
            elif phase=='confirm' and key=='roll_transfer':
                from receiver_sync import target
                self.sync_phase='used'
                try:
                    if target(self)!=self.sync_target:
                        raise ValueError()
                except (cam.CamError,ValueError,KeyError):
                    self.result.setText(self.t['conflict'])
                    return
            else:
                self.result.setText(self.t['halt343'])
                return
        if key=='close':
            self.reject()
            return
        try:
            self.result.clear()
            if key in ('test_ssh','browse','discover'):
                p=cam.SSHLogin(self.initial.name,self.initial.host,self.ssh_port.value(),
                               self.ssh_user.text() or self.user.text())
            else:
                p=self.profile()
            name=self.filename.currentText()
            if key=='local343':
                from PyQt6.QtWidgets import QFileDialog
                from pathlib import Path
                from cam_review import audit,local_files
                folder=QFileDialog.getExistingDirectory(self,self.t[key])
                if folder:
                    self.show_findings(audit(local_files(Path(folder))))
                return
            if key in ('audit','write'):
                from cam_review import inspect_config,FILES
                cam.check(self.loaded==(p,name),'choose_file')
                if name in FILES or key=='audit':
                    issues=inspect_config(name,self.editor.toPlainText().encode())
                    if key=='audit' or issues:
                        self.show_findings(issues,editor=True)
                        if key=='audit' or any(i.error for i in issues) or not ask(self,self.t['write'],self.t['unknown343']):
                            return
            if key=='save_cam':
                cam.save_profile(self.home,p)
                self.saved_profile=p
                self.saved_ports=self.ports.copy()
                self.result.setText(self.t['done'])
                return
            service=key in ('doctor','remote343','start','stop','restart','status','test_ssh','browse','discover')
            password=self.ssh_secret.text() if service else self.secret.text()
            if key.startswith('roll_'):
                password=self.ssh_secret.text()
                name=self.rollout.versions.currentText()
            elif key=='test_files':
                details=f'{p.name} · {p.protocol} {p.host}:{p.port}'
                if p.protocol=='FTP' and not ask(self,self.t['plain'],details):
                    return
            elif key in ('doctor','remote343'):
                if key=='doctor':self.parentWidget().cam_report=''
            elif key in ('test_ssh','browse','discover'):
                details=''
            elif service:
                cam.check(p.service or (key=='status' and p.manager=='init.d'),'choose_cam')
                details=f'{p.name} · SSH {p.host}:{p.ssh_port}\n{p.manager} · {p.service}\n{p.binary}'
                if key=='restart':
                    details+='\n'+self.t['restart_hint']
            elif key=='list_configs':
                cam.check(p.directory,'config_pick')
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
            # init.d displays its one confirmation after the read-only risk assessment.
            if (key in ('write','rollback') or (key in ('start','stop','restart') and p.manager!='init.d')) and not close_after and not ask(self,self.t[key],details):
                return
            options=dict(previous=self.previous,content=self.editor.toPlainText() if key=='write' else None,
                         version=self.versions.currentData())
            if key in ('doctor','remote343'):
                options['language']=self.LANG
            if key=='discover':
                options.update(search_dir=self.search_dir.text().strip(),inventory=True,
                               binary_hint=self.binary.text(),config_hint=self.directory.text(),service_hint=self.service.text())
            if key=='browse':
                options.update(kind=self.browse_target[0],folder=self.browse_target[1],offset=self.browse_offset)
            if key in ('snapshot','write','rollback','read') and self.scoped_editor(p):
                options['editor_scope']=self.rollout.scope
            if key in ('start','stop','restart') and self.rollout.bound==p and self.rollout.scope:
                options['start_scope']=self.rollout.scope
            if roll_guard is not None:
                options['roll_guard']=roll_guard
            if key.startswith('roll_'):
                options=self.rollout.options()
                options['stopped_by_panel']=self.rollout.stopped_by_panel
                if key=='roll_import':
                    options['reviewed']=self.rollout.reviewed
            self.job=Job(self,(self.home,p,key,password,name),options)
            self.cancel_scan.setVisible(key in ('browse','discover'))
            self.job.finished.connect(lambda:self.complete(key,p,name,close_after))
            self.page.setEnabled(False)
            self.buttons['close'].setEnabled(False)
            self.result.setText(self.t['busy'])
            self.job.start()
        except cam.CamError as exc:
            self.result.setText(self.t[str(exc)])
        except Exception:
            self.result.setText(self.t['invalid'])

    def show_findings(self,issues,editor=False):
        if not issues:
            self.result.setText(self.t['clean343'])
            return
        from PyQt6.QtWidgets import QListWidget
        dialog=QDialog(self)
        from system_tools import style_tools
        dialog.setProperty('receiverLayout',True)
        style_tools(self,dialog)
        dialog.setWindowTitle(self.t['audit'])
        layout=QVBoxLayout(dialog)
        rows=QListWidget(dialog)
        rows.setWordWrap(True)
        rows.addItems([i.render(self.t) for i in issues])
        layout.addWidget(rows)
        if editor:
            rows.itemClicked.connect(lambda _:dialog.accept())
            rows.itemActivated.connect(lambda _:dialog.accept())
        close=QPushButton(self.t['close'])
        close.clicked.connect(dialog.reject)
        layout.addWidget(close)
        dialog.resize(self.size()*0.8)
        if dialog.exec() and editor and rows.currentRow()>=0:
            line=issues[rows.currentRow()].line
            block=self.editor.document().findBlockByNumber(max(0,line-1))
            if block.isValid():
                from PyQt6.QtGui import QTextCursor
                self.editor.setTextCursor(QTextCursor(block))
                self.editor.setFocus()
        dialog.deleteLater()

    def complete(self,key,p,name,close_after):
        self.cancel_scan.hide()
        job=self.job
        self.job=None
        self.page.setEnabled(True)
        self.refresh_trust()
        self.buttons['close'].setEnabled(True)
        job.deleteLater()
        prefix=''
        if key in ('test_ssh','browse','discover','start','stop','restart','status'):
            import sys
            backend=getattr(sys.modules.get('paramiko'),'__version__','')
            prefix=f'{p.name} · SSH · {p.host}:{p.ssh_port} · Paramiko {backend} · '
        elif key in ('test_files','list_configs','read','write','snapshot','rollback'):
            prefix=f'{p.protocol} · {p.host}:{p.port} · '
        if key=='discover':
            self.detected.clear()
            self.detected.addItem(self.t['choose_cam'])
            self.detected.setEnabled(False)
        if job.error:
            if key.startswith('roll_'):
                self.rollout.invalidate()
            if job.challenge is not None:
                challenge=job.challenge
                identity=f'{self.initial.name} · {challenge.endpoint} · {challenge.key.get_name()}\n{challenge.fingerprint}'
                detail=self.t['key_unknown']
                if not job.strict_keys and ask(self,self.t['verify_host'],identity):
                    detail=self.t['retry_host' if challenge.confirm() else 'key_changed']
                self.result.setText(detail+'\n'+identity)
                return
            detail=self.t.get(job.error,self.t['remote_error'])
            if job.error in ('key_file','key_changed','key_unknown','host_key') and cam.core.IMAGE_SEPARATOR not in p.name:
                from pathlib import Path
                detail+='\n'+str(Path.home()/'.ssh'/'known_hosts')
            if job.error=='key_changed' and getattr(job,'fingerprints',()):
                for label, fingerprint in zip(('trusted_key','received_key'),job.fingerprints):
                    detail+='\n'+self.t[label]+' · '+fingerprint
                detail+='\n'+self.t['verify_local']
            self.result.setText(prefix+detail)
            if job.error=='key_changed' and cam.core.IMAGE_SEPARATOR not in p.name:
                dialog=fingerprint_dialog(self,prefix+detail,getattr(job,'fingerprints',()))
                dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
                dialog.open()
            return
        value,saved=job.value
        if key=='doctor':
            self.result.setText(value)
            self.parentWidget().cam_report='\n'+self.t['doctor']+'\n'+value
            return
        if key=='remote343':
            self.show_findings(value)
            return
        if key=='roll_transfer' and getattr(self,'sync_phase',None)=='used':
            self.sync_success=value[0]=='done'
        if key.startswith('roll_'):
            self.rollout.finish(key,value,recovery=saved)
            if key=='roll_fetch':
                self.changed()
                if getattr(self,'shared_binary',None):
                    self.rollout.pending_source=self.shared_binary[0]
                    try:
                        self.act('roll_select')
                    finally:
                        self.rollout.pending_source=None
            return
        if key=='browse':
            if isinstance(value,tuple):self.choose_path(*value)
            else:self.choose_path(value)
            return
        if key=='list_configs':
            self.listed=p
            self.filename.blockSignals(True)
            self.filename.clear()
            self.filename.addItems(value)
            if value:
                preferred=self.view.get('file') if self.view.get('directory')==p.directory else None
                selected=name if name in value else preferred if preferred in value else value[0]
                self.filename.setCurrentText(selected)
                self.remember_file(selected)
            self.filename.setMaxVisibleItems(12)
            self.filename.blockSignals(False)
            self.changed()
            self.result.setText((self.t['done']+' · '+str(len(value)) if value else self.t['none_config'])+' · '+p.directory)
            return
        if key=='discover':
            manager,entries=value
            for service,binary,*metadata in entries:
                kind='init.d' if not service or service.startswith('/') else 'systemd'
                label=kind+' · '+service if service else self.t['observe']
                data=(kind,service,binary)
                if metadata:
                    state,choices,verified=metadata
                    if service and not verified:label=self.t['observe']+' · '+service
                    label=self.t[state]+' · '+label
                    data+=(choices,state,verified)
                self.detected.addItem(label+' · '+binary,data)
                self.detected.setItemData(self.detected.count()-1,label+' · '+binary,Qt.ItemDataRole.ToolTipRole)
            self.filter_results(self.filter.text())
            self.detected.setEnabled(bool(entries))
            self.result.setText((self.t['installed']+' · '+str(len(entries))+'\n'+self.t['inventory_hint'])
                                if entries else self.t['no_services'])
            return
        if key in ('test_files','test_ssh'):
            if job.enrolling:
                prefix+=self.t['image_saved']+' · '+job.enrolling+'\n'
            self.result.setText(prefix+self.t[value])
            return
        if key in ('start','stop','restart','status'):
            if key != 'status':
                self.rollout.stopped_by_panel = key=='stop' and value=='stopped' and saved=='running'
            target=p.binary if key=='status' and p.manager=='init.d' else p.service
            self.result.setText(target+' · '+self.t[value])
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
