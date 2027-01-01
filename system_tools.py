"""Delpiero tools, scoped to the program directory and private backup tree."""
from datetime import datetime
import secrets
import receiver_tools as core
from cam_text import TEXT

LIMIT=16*1024*1024


def backup_root(root):
    core.regular(root,folder=True)
    return core.private_dir(root/'Auto-Backup')


def style_tools(owner,dialog):
    while not hasattr(owner,'color_box') and hasattr(owner,'parentWidget') and owner.parentWidget():
        owner=owner.parentWidget()
    from dialog_theme import apply_dialog_theme
    from themes import DIFF_COLORS, current_diff_colors
    from PyQt6.QtGui import QColor
    scale=getattr(getattr(owner,'interface_scale',None),'percent',100)/100
    if dialog.property('receiverLayout'):
        # Qt already applies monitor DPI. Fit additional user zoom to logical space.
        area=dialog.screen().availableGeometry()
        scale=min(scale,max(1.0,min(area.height()/700,area.width()/930)))
    box=getattr(owner,'color_box',None)
    palette=DIFF_COLORS.get(box.currentText() if box else '',
                            getattr(owner,'current_diff_colors',current_diff_colors))
    apply_dialog_theme(dialog,palette,scale)
    surface=QColor(palette['window_bg']).name()
    bg=QColor(palette['bg']).name()
    fg=QColor(palette['fg']).name()
    if abs(QColor(bg).lightness()-QColor(fg).lightness())<70:
        fg='#101827' if QColor(bg).lightness()>145 else '#ffffff'
    dialog.setStyleSheet(dialog.styleSheet()+f"""
        QWidget#camPage, QTabWidget::pane {{background:{surface};}}
        QTabBar::tab, QListWidget {{background:{bg};color:{fg};padding:6px;}}
        QTabBar::tab:selected, QListWidget::item:selected {{background:{fg};color:{bg};}}
        QPlainTextEdit, QLineEdit, QComboBox, QSpinBox, QComboBox QAbstractItemView {{
            background:{bg}; color:{fg}; border:1px solid #8195AB;
            border-radius:4px; padding:4px; font-size:{max(8,10*scale):g}pt;
        }}
    """)
    if dialog.property('receiverLayout') and dialog.screen().availableGeometry().height()<620:
        dialog.setStyleSheet(dialog.styleSheet()+'''
            QWidget#camPage QPushButton {padding: 3px 6px;}
            QWidget#camPage QComboBox, QWidget#camPage QLineEdit,
            QWidget#camPage QSpinBox {padding-top: 2px; padding-bottom: 2px;}
        ''')
    return scale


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
    base=core.private_dir(home/'Backups_delpiero') if clean else backup_root(root)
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
    button=icon_button('system_center',TEXT[owner.LANG]['system'])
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
    from gui_screen_fit import AdaptiveDialog
    from center_layout import ActionGrid, configure_window
    from button_icons import set_button_icon
    dialog=AdaptiveDialog(owner)
    configure_window(dialog,'system_center')
    dialog.setWindowTitle(t['system'])
    style_tools(owner,dialog)
    layout=dialog.make_content()
    dialog.body.setObjectName("camPage")
    actions=[]
    icons=dict(history339='archive',mix='theme',autoback='archive',open_backup='open',
               open_emu='branch',cleaner='trash',custom_build='terminal')
    result=QPlainTextEdit()
    result.setReadOnly(True)
    def run(key):
        try:
            if key=='custom_build':
                from custom_build import show as build_dialog
                build_dialog(owner,dialog)
                return
            if key=='mix':
                box=owner.color_box
                if box.count():
                    box.setCurrentIndex((box.currentIndex()+1)%box.count())
                    style_tools(owner,dialog)
                    result.setPlainText(box.currentText())
                return
            root=owner.app_paths.install_dir
            if key == 'history339':
                home = owner.app_paths.config_dir / 'receiver'
                result.setPlainText(storage_history(root, home, t))
                return
            if key in ('open_backup','open_emu'):
                from PyQt6.QtCore import QUrl
                from PyQt6.QtGui import QDesktopServices
                if key=='open_emu':
                    dest=owner.app_paths.output_dir
                    core.require(dest==root/'portable'/'output' and dest.is_absolute())
                    for directory in (root,dest.parent,dest):
                        core.regular(directory,folder=True)
                else:
                    dest=backup_root(root)
                if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(dest))):
                    raise OSError()
                result.setPlainText((t['emu_open']+'\n' if key=='open_emu' else '')+str(dest))
                return
            clean=key=='cleaner'
            preview=candidates(root,clean)
            if not preview:
                result.setPlainText(t['empty'])
                return
            sizes = {name: (root/name).lstat().st_size for name in preview}
            total = f"{len(sizes)} {t['files339']} · {sum(sizes.values()):,} B"
            detail = '\n'.join(f"{name} · {size:,} B" for name, size in sizes.items())
            if clean and not ask(owner,t['quarantine'],str(root)+'\n'+total+'\n'+detail):
                return
            dest=collect(root,folder(owner) if clean else None,clean,preview)
            result.setPlainText(t['done']+' · '+total+'\n'+str(dest))
        except Exception:
            result.setPlainText(t['emu_error' if key=='open_emu' else 'folder_error' if key in ('open_backup','autoback') else 'archive_error'])
    for key in ('mix','autoback','history339','open_backup','open_emu','cleaner','custom_build'):
        button=QPushButton(t[key])
        button.setObjectName(key)
        button.setToolTip(t['emu_tip' if key=='open_emu' else key])
        button.clicked.connect(lambda _,k=key:run(k))
        set_button_icon(button,icons[key])
        actions.append(button)
    layout.addWidget(ActionGrid(actions))
    result.setMinimumHeight(96)
    result.setAccessibleName(t['system'])
    layout.addWidget(result,1)
    close=QPushButton(t['close'])
    close.clicked.connect(dialog.accept)
    layout.addWidget(close)
    dialog.fit_content(780,510)
    dialog.exec()
    dialog.deleteLater()


def storage_history(root, home, labels):
    """Summarize regular files in known backup locations, never follow links."""
    import re
    from shutil import disk_usage

    core.regular(root, folder=True)
    lines = [f"{labels['free339']} · {root} · {disk_usage(root).free:,} B"]
    stamp = r'[0-9]{8}-[0-9]{6}-[a-f0-9]{12}'
    groups = [(root/'Auto-Backup', stamp, labels['autoback']),
              (home/'Backups_delpiero', 'quarantine-'+stamp, labels['cleaner'])]
    records = []
    for base, pattern, title in groups:
        if not base.exists():
            continue
        core.regular(base.parent, folder=True)
        core.regular(base, folder=True)
        for path in base.iterdir():
            if not re.fullmatch(pattern, path.name):
                continue
            try:
                core.regular(path, folder=True)
                sizes = []
                for item in path.iterdir():
                    core.regular(item)
                    sizes.append(item.lstat().st_size)
                records.append((path.name.removeprefix('quarantine-'), title,
                                f"{len(sizes)} {labels['files339']} · {sum(sizes):,} B"))
            except (OSError, ValueError):
                records.append((path.name, title, labels['invalid']))
    from paths import project_backup_dir
    archives = project_backup_dir(root)
    if archives.exists():
        core.regular(archives, folder=True)
        for path in archives.iterdir():
            if not re.fullmatch(r'(?:backup(?:_git)?|previous-[a-zA-Z0-9_-]+)\.zip', path.name):
                continue
            try:
                core.regular(path)
                info = path.lstat()
                stamp = datetime.fromtimestamp(info.st_mtime).strftime('%Y%m%d-%H%M%S')
                records.append((stamp, path.name, f'{info.st_size:,} B'))
            except (OSError, ValueError, OverflowError):
                records.append(('—', path.name, labels['invalid']))
    for name, title, size in sorted(records, reverse=True):
        lines.append(f"{name} · {title} · {size}")
    if not records:
        lines.append(labels['empty'])
    return '\n'.join(lines)
