"""Delpiero tools, scoped to the program directory and private backup tree."""
from datetime import datetime
import secrets
import receiver_tools as core
from cam_text import TEXT

LIMIT=16*1024*1024


def candidates(root,clean):
    core.regular(root,folder=True)
    found={}
    for path in sorted(root.iterdir()):
        name=path.name.lower()
        if name.startswith('.') or any(x in name for x in
                ('password','secret','credential','token','keyring','private','profile','backup','patch.','zip.')):
            continue
        if clean:
            match=name.endswith(('.tmp','.bak')) or name in ('layout_info.txt','snippet.txt')
        else:
            match=name.endswith(('.py','.json','.ini','.txt'))
        if not match:
            continue
        try:
            core.regular(path)
        except (OSError,ValueError):
            continue
        found[path.name]=core.digest(core.bounded(path,LIMIT))
    return found


def collect(root,home,clean,preview):
    if not preview or candidates(root,clean)!=preview:
        raise ValueError()
    base=core.private_dir(home/'Backups_delpiero')
    stamp=datetime.now().strftime('%Y%m%d-%H%M%S-')+secrets.token_hex(6)
    dest=base/(('quarantine-' if clean else '')+stamp)
    dest.mkdir(mode=0o700)
    for name,digest in preview.items():
        data=core.bounded(root/name,LIMIT)
        if core.digest(data)!=digest:
            raise ValueError()
        core.atomic(dest/name,data)
        if core.bounded(dest/name,LIMIT)!=data:
            raise ValueError()
    if clean:
        for name,digest in preview.items():
            if core.digest(core.bounded(root/name,LIMIT))!=digest:
                raise ValueError()
            (root/name).unlink()
    return dest


def attach(owner):
    from PyQt6.QtCore import QTimer
    from button_icons import icon_button
    button=icon_button('settings',TEXT[owner.LANG]['system'])
    def refresh():
        title=TEXT[owner.LANG]['system']
        button.setText(title)
        button.setToolTip(title)
        grid=getattr(owner,'_patch_grid_reflow',None)
        if grid:
            grid.reflow()
    button.clicked.connect(lambda:show(owner))
    owner.language_box.currentIndexChanged.connect(lambda:QTimer.singleShot(0,refresh))
    button.setToolTip(button.text())
    return button


def show(owner):
    from PyQt6.QtWidgets import QDialog,QVBoxLayout,QPushButton,QPlainTextEdit
    from receiver_dialog import ask,folder
    t=TEXT[owner.LANG]
    dialog=QDialog(owner)
    dialog.setWindowTitle(t['system'])
    layout=QVBoxLayout(dialog)
    result=QPlainTextEdit()
    result.setReadOnly(True)
    def run(key):
        try:
            if key=='mix':
                box=owner.color_box
                if box.count():
                    box.setCurrentIndex((box.currentIndex()+1)%box.count())
                    result.setPlainText(box.currentText())
                return
            root=owner.app_paths.install_dir
            clean=key=='cleaner'
            preview=candidates(root,clean)
            if not preview:
                result.setPlainText(t['empty'])
                return
            if clean and not ask(owner,t['quarantine'],str(root)+'\n'+'\n'.join(preview)):
                return
            dest=collect(root,folder(owner),clean,preview)
            result.setPlainText(t['done']+' · '+str(len(preview))+'\n'+str(dest))
        except Exception:
            result.setPlainText(t['archive_error'])
    for key in ('mix','autoback','cleaner'):
        button=QPushButton(t[key])
        button.clicked.connect(lambda _,k=key:run(k))
        layout.addWidget(button)
    layout.addWidget(result)
    close=QPushButton(t['close'])
    close.clicked.connect(dialog.accept)
    layout.addWidget(close)
    dialog.exec()
    dialog.deleteLater()
