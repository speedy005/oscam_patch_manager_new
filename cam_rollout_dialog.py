"""CAM rollout UI. All receiver I/O runs in the CAM job thread."""
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtGui import QDesktopServices
from center_layout import ActionGrid
from PyQt6.QtWidgets import (QComboBox, QFileDialog, QLabel,
                             QPlainTextEdit, QPushButton)
from receiver_dialog import ask
import cam_rollout as rollout
import cam_access as cam


def result_report(labels, profile, version, status, hashes):
    states = {'✓':'roll_matches', '=':'roll_previous', '!':'roll_other', '?':'roll_unreadable'}
    lines = [labels[status], f"{labels['roll_backup']} · {version}"]
    for key,value in hashes.items():
        name = 'CAM' if key == 'cam' else labels['roll_startup']
        path = profile.binary if key == 'cam' else cam.script_path(profile.service)
        if key not in rollout.LIMITS:
            name, path = key, profile.directory
        if status == 'done':
            marker, digest = '✓', value
        else:
            marker, _, digest = value.partition(' ')
        state = labels[states.get(marker,'roll_unreadable')]
        lines.append(f"{marker} {name} · {state} · {path}")
        if digest:
            lines.append(f"  SHA256 {digest}")
    return '\n'.join(lines)


class Panel:
    def __init__(self,owner,layout):
        self.owner = owner
        self.bound = self.scope = self.root = self.approval = self.version = None
        self.reviewed = self.selected = None
        self.stopped_by_panel = False
        self.source = ''
        self.info = QLabel()
        self.info.setWordWrap(True)
        self.info.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.info)
        flow = QLabel(owner.t['roll_flow'])
        flow.setWordWrap(True)
        layout.addWidget(flow)
        self.versions = QComboBox()
        self.versions.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        layout.addWidget(self.versions)

        self.buttons = {}
        for i,key in enumerate(('roll_folder','roll_fetch','roll_select','roll_compare',
                                'stop','roll_transfer','start','status','roll_restore_check','roll_restore','roll_legacy','roll_key','roll_configs','roll_clear')):
            button = QPushButton(owner.t[key])
            button.setAutoDefault(False)
            button.clicked.connect(lambda _,k=key:self.run(k))
            self.buttons[key] = button
            if i%2:
                layout.addWidget(ActionGrid(list(self.buttons.values())[-2:],2))
        button = QPushButton(owner.t['roll_resume'])
        button.setAutoDefault(False)
        button.clicked.connect(lambda: self.run('roll_resume'))
        self.buttons['roll_resume'] = button
        layout.addWidget(button)
        self.script = QPlainTextEdit()
        self.report = QPlainTextEdit()
        self.report.setReadOnly(True)
        for widget in (self.script,self.report):
            widget.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
            widget.setMinimumHeight(105)
            layout.addWidget(widget,1)
        self.script.modificationChanged.connect(lambda _:owner.dirty(owner.editor.document().isModified()))
        self.script.textChanged.connect(self.invalidate)
        self.script.textChanged.connect(self.update_compare)
        self.versions.currentTextChanged.connect(self.invalidate)
        self.refresh()

    def invalidate(self,*_):
        self.approval = None
        self.stopped_by_panel = False
        self.report.clear()
        for key in ('roll_transfer','roll_restore','stop'):
            self.buttons[key].setEnabled(False)

    def refresh(self):
        try:
            p = self.owner.profile()
            rollout.binding(p)
        except Exception:
            p = None
        if p != self.bound:
            self.bound = p
            self.scope = self.root = self.version = None
            self.source = ''
            self.selected = None
            self.versions.clear()
            self.script.clear()
            self.invalidate()
        self.script.setReadOnly(not self.version)
        self.info.setText((f'{p.name} · SSH {p.host}:{p.ssh_port}\n{p.binary} · {cam.script_path(p.service)}\n{self.source}'
                           if p else self.owner.t['choose_cam']+' · init.d'))
        if self.scope and p:
            self.info.setText(self.info.text() + '\n' + self.scope['slot'])
        for key in ('roll_folder','roll_fetch','start','status'):
            self.buttons[key].setEnabled(bool(p))
        if self.selected:
            self.info.setText(self.info.text()+'\n'+', '.join(self.selected[1]))
        self.buttons['roll_configs'].setEnabled(bool(self.version))
        self.buttons['roll_clear'].setEnabled(bool(self.selected or self.source))
        self.buttons['roll_resume'].setEnabled(bool(self.scope))
        self.buttons['roll_key'].setEnabled(True)
        self.buttons['roll_legacy'].setEnabled(bool(self.scope))
        self.buttons['roll_restore_check'].setEnabled(bool(self.versions.count()))
        self.buttons['roll_select'].setEnabled(bool(self.version))
        self.update_compare()

    def update_compare(self):
        changed = self.script.toPlainText()!=getattr(self,'original_script','')
        self.buttons['roll_compare'].setEnabled(bool(self.version and (self.source or self.selected or changed)))

    def discard(self):
        return not self.script.document().isModified() or ask(self.owner,self.owner.t['discard'])

    def run(self,key):
        o = self.owner
        if o.job is not None or (key!='roll_key' and (not self.bound or self.bound != o.profile())):
            return
        if key == 'roll_resume' and not ask(o,o.t[key],self.info.text()+'\n'+o.t['roll_warning']):
            return
        if key == 'roll_key' and not ask(o,o.t[key]):
            return
        if key == 'stop':
            if self.approval:
                o.act('stop',roll_guard=dict(self.options(),version=self.versions.currentText(),
                                             restore=self.approval[0]=='roll_restore'))
            return
        if key in ('start','status'):
            o.act(key)
            return
        if key == 'roll_clear':
            self.source = ''
            self.selected = None
            self.invalidate()
            self.refresh()
            return
        if key == 'roll_configs':
            files,_ = QFileDialog.getOpenFileNames(o,o.t[key],str(self.root/'Konfiguration'/'Neu'))
            if files:
                if getattr(o,'sync_phase',None):
                    from pathlib import Path
                    root=(self.root/'Konfiguration'/'Neu').resolve()
                    if any(Path(f).resolve().parent!=root for f in files):
                        o.result.setText(o.t['wrong_image'])
                        return
                self.invalidate()
                self.selected=None
                self.refresh()
                self.pending_configs=files
                try:
                    o.act(key)
                finally:
                    self.pending_configs=None
            return
        if key == 'roll_select':
            source,_ = QFileDialog.getOpenFileName(o,o.t[key],str(self.root/'Neu'))
            if source:
                self.source = ''
                self.invalidate()
                self.refresh()
                self.pending_source = source
                try:
                    o.act(key)
                finally:
                    self.pending_source = None
            return
        if key == 'roll_fetch' and not self.discard():
            return
        if key in ('roll_transfer','roll_restore'):
            if not self.approval or self.approval[0] != key:
                return
            warnings='\n'.join(line for line in self.report.toPlainText().splitlines() if line.startswith('⚠ '))
            if not ask(o,o.t[key],self.info.text()+'\n'+warnings+'\n'+self.versions.currentText()+
                       '\n'+o.t['roll_warning']):
                return
        if key == 'roll_compare':
            self.versions.setCurrentText(self.version)
        o.act(key)

    def options(self):
        return dict(scope=self.scope,selected=getattr(self,'pending_configs',None) or self.selected,source=getattr(self,'pending_source',None) or self.source,text=self.script.toPlainText(),
                    approval=self.approval[1] if self.approval else None)

    def finish(self,key,value,*,recovery=None):
        o = self.owner
        self.invalidate()
        if key == 'roll_legacy':
            self.report.setPlainText('\n'.join(str(path) for path in value))
            o.result.setText(o.t['roll_legacy']+' · '+str(len(value)))
            if value and ask(o,o.t['roll_import'],str(self.root)+'\n'+str(len(value))):
                self.reviewed = value
                try:
                    o.act('roll_import')
                finally:
                    self.reviewed = None
            return
        if key in ('roll_import','roll_key','roll_resume'):
            o.result.setText(o.t['done']+' · '+str(value))
            return
        if key == 'roll_configs':
            self.selected = value
        elif key == 'roll_select':
            self.source = value
        elif key == 'roll_folder':
            self.root,versions = value
            self.versions.clear()
            self.versions.addItems(versions)
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.root))):
                o.result.setText(str(self.root))
                self.refresh()
                return
        elif key == 'roll_fetch':
            self.version,script,self.root,self.scope,versions = value
            self.source = ''
            self.selected = None
            self.versions.clear()
            self.versions.addItems(versions)
            self.versions.setCurrentText(self.version)
            self.original_script = script
            self.script.setPlainText(script)
            self.script.document().setModified(False)
        elif key in ('roll_compare','roll_restore_check'):
            report,approved = value
            action = 'roll_transfer' if key == 'roll_compare' else 'roll_restore'
            self.report.setPlainText(report)
            if approved is None:
                o.result.setText(o.t['audit'])
                return
            self.approval = (action,approved)
            self.buttons[action].setEnabled(True)
            self.buttons['stop'].setEnabled((approved[3] if action=='roll_restore' else approved[1]['state'])=='running')
        else:
            status,hashes = value
            version = self.versions.currentText()
            report = result_report(o.t,self.bound,version,status,hashes)
            if recovery:
                # Keep the requested restore target selected, even after a partial write.
                if self.versions.findText(recovery) < 0:
                    self.versions.insertItem(0,recovery)
                self.versions.setCurrentText(version)
                report += f"\n{o.t['roll_recovery']} · {recovery}"
            if status == 'review':
                report += '\n' + str(self.root / 'Wiederherstellung')
            if status == 'roll_partial':
                report += f"\n{o.t['roll_backup']} · {recovery or version}"
            self.report.setPlainText(report)
            o.result.setText(o.t[status])
            if status == 'done' and key == 'roll_transfer':
                self.script.document().setModified(False)
            return
        self.refresh()
        o.result.setText(o.t['done']+' · '+self.versions.currentText())
