"""User-selected local builds. Scripts run with the current user's privileges."""
from pathlib import Path
import codecs
import hashlib
import os
import re
import shutil
import sys
import receiver_tools as core


def browse_folder(value):
    """Only pass existing, accessible absolute directories to Qt."""
    try:
        path=Path(value)
        if path.is_absolute() and path.is_dir() and os.access(path,os.R_OK | os.X_OK):
            return path
    except (OSError,ValueError,TypeError,RuntimeError):
        pass
    return None


def choose_path(parent,key,title,current,install):
    from PyQt6.QtCore import QStandardPaths
    from PyQt6.QtWidgets import QFileDialog
    locations=QStandardPaths.StandardLocation
    desktop=browse_folder(QStandardPaths.writableLocation(locations.DesktopLocation))
    start=(browse_folder(current) or desktop
           or browse_folder(QStandardPaths.writableLocation(locations.HomeLocation))
           or browse_folder(Path(install).parent))
    if start is None:
        start=browse_folder(Path.cwd())
    core.require(start is not None)
    options=QFileDialog.Option(0)
    if desktop is None:
        options |= QFileDialog.Option.DontUseNativeDialog
    if key=='workspace':
        return QFileDialog.getExistingDirectory(
            parent,title,str(start),options | QFileDialog.Option.ShowDirsOnly)
    if key=='copy_inputs':
        return QFileDialog.getOpenFileNames(parent,title,str(start),options=options)[0]
    core.require(key=='script')
    mask='*.py *.cmd *.bat *.ps1' if os.name=='nt' else '*.py *.sh'
    return QFileDialog.getOpenFileName(parent,title,str(start),mask,options=options)[0]


def directory(path,install):
    path=browse_folder(path)
    core.require(path is not None)
    core.regular(path,folder=True)
    root=path.resolve(strict=True)
    core.require(root.parent!=root and not root.is_relative_to(Path(install).resolve()))
    return root


def copy_inputs(root,sources):
    core.regular(root,folder=True)
    pairs=[]
    for src in map(Path,sources):
        core.regular(src)
        dest=root/src.name
        core.require(not os.path.lexists(dest) and ':' not in src.name)
        pairs.append((src,dest))
    for src,dest in pairs:
        with src.open('rb') as stream, dest.open('xb') as out:
            shutil.copyfileobj(stream,out)


def command(root,path):
    core.regular(root,folder=True)
    core.regular(path)
    core.require(path.parent==root and path.resolve(strict=True)==path)
    ext=path.suffix.lower()
    if ext=='.py':
        args=[sys.executable,'-u',str(path)]
    elif os.name!='nt' and ext=='.sh':
        args=['/bin/bash' if Path('/bin/bash').exists() else '/bin/sh',str(path)]
    elif os.name=='nt' and ext=='.ps1':
        args=[str(Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'),
              '-NoProfile','-NonInteractive','-File',str(path)]
    elif os.name=='nt' and ext in ('.bat','.cmd'):
        core.require(re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]*',path.name))
        args=[str(Path(os.environ['SystemRoot'])/'System32/cmd.exe'),'/d','/c','.\\'+path.name]
    else:
        raise ValueError()
    with path.open('rb') as f:
        h=hashlib.sha256()
        for block in iter(lambda:f.read(65536),b''):
            h.update(block)
        digest=h.hexdigest()
    return args,digest


def show(owner,parent):
    from PyQt6.QtCore import QProcess,Qt
    from PyQt6.QtWidgets import QDialog,QLabel,QPlainTextEdit,QPushButton,QVBoxLayout
    from system_tools import style_tools
    from receiver_dialog import ask
    from cam_text import TEXT
    t=TEXT[owner.LANG]
    from gui_screen_fit import AdaptiveDialog
    class BuildDialog(AdaptiveDialog):
        def reject(self):
            if not busy():
                super().reject()
        def closeEvent(self,event):
            if busy():
                event.ignore()
            else:
                super().closeEvent(event)
    d=BuildDialog(owner)
    from center_layout import configure_window
    configure_window(d,"system_center")
    d.setParent(parent,d.windowFlags())
    d.LANG=owner.LANG
    d.setWindowTitle(t['custom_build'])
    style_tools(owner,d)
    d.resize(min(880,owner.screen().availableGeometry().width()-32),
             min(700,owner.screen().availableGeometry().height()-60))
    layout=d.make_content()
    d.body.setObjectName("camPage")
    proc=QProcess(d)
    proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
    root=None
    decoder=None
    buttons={}
    from multi_text import TEXT as BUILDER
    button=buttons['multi']=QPushButton(BUILDER[owner.LANG]['title'])
    button.setObjectName('multi')
    button.setToolTip(button.text())
    button.clicked.connect(lambda:act('multi'))
    button.setAutoDefault(False)
    layout.addWidget(button)
    path_label=QLabel()
    path_label.setTextFormat(Qt.TextFormat.PlainText)
    path_label.setWordWrap(True)
    layout.addWidget(path_label)
    log=QPlainTextEdit()
    log.setReadOnly(True)
    log.setMaximumBlockCount(3000)
    log.setAccessibleName(t['build_log'])
    def busy():
        return proc.state()!=QProcess.ProcessState.NotRunning
    def refresh(*_):
        for key,b in buttons.items():
            b.setEnabled(busy() if key=='halt_job' else
                         not busy() and (root is not None or key in ('workspace','close','multi')))
    def drain(final=False):
        if decoder is None:return
        text=decoder.decode(bytes(proc.readAllStandardOutput()),final)
        cursor=log.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        cursor.insertText(text)
        if log.document().characterCount()>500000:
            cursor.setPosition(0)
            cursor.setPosition(200000,cursor.MoveMode.KeepAnchor)
            cursor.removeSelectedText()
        log.verticalScrollBar().setValue(log.verticalScrollBar().maximum())
    def finished(code,status):
        drain(True)
        log.appendPlainText(t['exit_code']+' · '+str(code))
        refresh()
    proc.readyReadStandardOutput.connect(drain)
    proc.started.connect(proc.closeWriteChannel)
    proc.finished.connect(finished)
    proc.stateChanged.connect(refresh)
    proc.errorOccurred.connect(lambda _:log.appendPlainText(t['build_fail']))
    def act(key):
        nonlocal root,decoder
        try:
            if key=='halt_job':
                proc.kill()
                return
            if busy():return
            if key=='close':
                d.reject()
                return
            if key=='multi':
                from multi_dialog import Builder
                dialog=Builder(owner,d)
                dialog.exec()
                dialog.deleteLater()
                return
            install=owner.app_paths.install_dir
            if root is not None and browse_folder(root) is None:
                root=None
                path_label.clear()
                refresh()
            if key!='workspace':
                core.require(directory(root,install)==root)
            value=choose_path(d,key,t[key],root,install)
            if key=='workspace':
                if value:
                    root=directory(value,install)
                    path_label.setText(str(root))
                    refresh()
                return
            if key=='copy_inputs':
                if value:
                    copy_inputs(root,value)
                    log.appendPlainText(t['done']+' · '+str(len(value)))
                return
            if not value:return
            path=Path(value)
            args,digest=command(root,path)
            if not ask(d,t['trust_script'],f'{root}\n{path}\nSHA-256 · {digest}'):return
            core.require(command(root,path)==(args,digest))
            decoder=codecs.getincrementaldecoder('utf8')('replace')
            proc.setWorkingDirectory(str(root))
            log.appendPlainText(str(path))
            proc.start(args[0],args[1:])
        except Exception:
            log.appendPlainText(t['invalid' if key=='workspace' else 'build_fail'])
    for key in ('workspace','copy_inputs','script','halt_job','close'):
        if key=='close':
            layout.addWidget(QLabel(t['build_log']))
            layout.addWidget(log,1)
        b=buttons[key]=QPushButton(t[key])
        b.setObjectName(key)
        b.setToolTip(t[key])
        b.clicked.connect(lambda _,k=key:act(k))
        layout.addWidget(b)
    d.fit_content(880,700)
    for button in buttons.values():
        button.setMinimumSize(button.sizeHint())
    refresh()
    d.exec()
    d.deleteLater()
