"""Private SDK selection. Metadata is requested only on demand."""
import shutil
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from PyQt6.QtWidgets import QCheckBox, QLabel, QPushButton, QLineEdit, QDialog
from gui_screen_fit import AdaptiveDialog
from system_tools import style_tools
from center_layout import ActionGrid
from multi_setup import PROFILES, installed, dependencies, source


class SDKChoice(AdaptiveDialog):
    def __init__(self, owner, root, giga=False):
        super().__init__(owner)
        self.root, self.t = root, owner.t
        t = self.t
        self.setWindowTitle(t['install'])
        body = self.make_content()
        self.network = QNetworkAccessManager(self)
        self.sizes, self.boxes = {}, {}
        search = self.search = QLineEdit()
        search.setPlaceholderText(t['sdk_filter'])
        body.addWidget(search)
        select, clear = QPushButton(t['sdk_select']), QPushButton(t['sdk_clear'])
        body.addWidget(ActionGrid([select, clear]))
        for key,(name,ssl,_) in PROFILES.items():
            present = installed(root,key)
            kind = t['sdk_current'] if '/current/' in source(name)[0] else 'Legacy'
            box = self.boxes[key] = QCheckBox(f'{key} · {kind} · OpenSSL {ssl}')
            box.setAccessibleName(box.text())
            box.setEnabled(not present)
            box.setChecked(bool(giga and key == 'GigaBlue' and not present))
            body.addWidget(box)
            description = QLabel(name + (' · '+t['sdk_present']+' · '+present.name if present else ''))
            description.setTextFormat(Qt.TextFormat.PlainText)
            description.setWordWrap(True)
            body.addWidget(description)
            search.textChanged.connect(lambda value,b=box,d=description: self.filter(value,b,d))
            box.toggled.connect(self.refresh_selection)
        select.clicked.connect(lambda: self.mark(True))
        clear.clicked.connect(lambda: self.mark(False))
        self.info = QLabel()
        self.info.setWordWrap(True)
        body.addWidget(self.info)
        size = QPushButton(t['sdk_size'])
        size.clicked.connect(self.measure)
        body.addWidget(size)
        self.ok = QPushButton(t['install'])
        self.ok.clicked.connect(self.accept)
        cancel = QPushButton(t['cancel_close'])
        cancel.clicked.connect(self.reject)
        body.addWidget(ActionGrid([self.ok,cancel]))
        style_tools(owner,self)
        self.refresh_selection()
        self.fit_content(650,560)

    def filter(self,value,box,description):
        show = value.strip().casefold() in (box.text()+' '+description.text()).casefold()
        box.setVisible(show)
        description.setVisible(show)

    def mark(self,checked):
        for box in self.boxes.values():
            if box.isEnabled() and (not checked or not box.isHidden()):
                box.setChecked(checked)

    def selected(self):
        return [k for k,b in self.boxes.items() if b.isEnabled() and b.isChecked()]

    def measure(self):
        keys = self.selected()
        for name in dependencies(keys) if keys else ():
            req = QNetworkRequest(QUrl(source(name)[0]))
            req.setTransferTimeout(12000)
            reply = self.network.head(req)
            reply.finished.connect(lambda r=reply,n=name:self.measured(r,n))

    def measured(self,reply,name):
        length = bytes(reply.rawHeader(b'Content-Length'))
        if reply.error()==QNetworkReply.NetworkError.NoError and length.isdigit():
            self.sizes[name] = int(length)
        reply.deleteLater()
        self.refresh_selection()

    def refresh_selection(self):
        keys = self.selected()
        names = dependencies(keys) if keys else []
        total = sum(self.sizes.get(n,0) for n in names)
        try:
            free = shutil.disk_usage(self.root).free
        except OSError:
            self.info.setText(self.t['missing'])
            self.ok.setEnabled(False)
            return
        display = f'{total/1048576:.1f} MiB' if all(n in self.sizes for n in names) else '?'
        self.info.setText(' + '.join(keys)+'\n'+self.t['sdk_size']+' · '+display+
                          '   '+self.t['sdk_free']+f' · {free/1048576:.0f} MiB\n'+self.t['sdk_tip'])
        needed = sum(self.sizes.get(n,0) for n in names
                     if not (self.root/'SDK-Cache'/source(n)[0].split('/')[-1]).is_file())
        self.ok.setEnabled(bool(keys) and free >= needed + 64*1048576)


def choose(owner, root, giga=False):
    from receiver_dialog import ask
    dialog = SDKChoice(owner,root,giga)
    try:
        if dialog.exec()!=QDialog.DialogCode.Accepted:
            return []
        keys = dialog.selected()
        details = [str(root),dialog.info.text()]
        for key in keys:
            name,ssl,_ = PROFILES[key]
            details.append(f'{key} · OpenSSL {ssl}')
            if key in ('Mipsel','SH4'):
                details.append(owner.t['warning'])
            if key=='GigaBlue':
                details.append(owner.t['dynamic']+' · GLIBC 2.38')
        for n in dependencies(keys):
            url,digest = source(n)
            details.extend([url,'SHA-256 '+digest])
        return keys if ask(owner,owner.t['install'],'\n'.join(details)) else []
    finally:
        dialog.deleteLater()
