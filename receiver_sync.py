"""One reviewed, independent CAM transaction per receiver. No shared login."""
from dataclasses import dataclass
from hashlib import sha256
import json


@dataclass(frozen=True)
class Target:
    host: str
    key: str
    device: str
    digest: str
    summary: str


def target(dialog):
    panel=dialog.rollout
    profile=dialog.profile()
    if (profile!=dialog.initial or profile!=panel.bound or not panel.scope or
            not panel.approval or panel.approval[0]!='roll_transfer' or
            panel.version!=panel.versions.currentText() or panel.stopped_by_panel):
        raise ValueError('conflict')
    scope=panel.scope
    _,record,_,configs=panel.approval[1]
    if any(record.get(k)!=v for k,v in scope.items() if k!='boot'):
        raise ValueError('wrong_image')
    shared=getattr(dialog,'shared_binary',None)
    if shared and panel.approval[1][0]['cam']['sha256']!=shared[1]:
        raise ValueError('conflict')
    raw=json.dumps([panel.options(),panel.version],sort_keys=True,default=str).encode()
    summary=' · '.join([profile.name,scope['slot'],profile.binary,profile.service,
                       dialog.t[record['state']],panel.version,
                       'CAM '+panel.approval[1][0]['cam']['sha256'][:12],
                       dialog.t['roll_startup']+' '+panel.approval[1][0]['script']['sha256'][:12],
                       *sorted(configs)])
    return Target(profile.host.lower().rstrip('.'),scope['host_key'],scope['profile'][0],
                  sha256(raw).hexdigest(),summary)


def unique(items):
    return len(items)>=2 and all(len({getattr(t,k) for t in items})==len(items)
                                 for k in ('host','key','device'))


def run(owner):
    from PyQt6.QtWidgets import QCheckBox, QPushButton, QLabel, QFileDialog
    from gui_screen_fit import AdaptiveDialog
    from receiver_dialog import ask
    from cam_access import load_profile, CamError
    from cam_dialog import CamDialog
    t=owner.t
    owner.stop_auto()
    picker=AdaptiveDialog(owner)
    from system_tools import style_tools
    picker.setProperty('receiverLayout',True)
    picker.factor=style_tools(owner,picker)
    picker.setWindowTitle(t['multi343'])
    body=picker.make_content()
    help_text=QLabel(t['targets343'])
    help_text.setWordWrap(True)
    body.addWidget(help_text)
    boxes={}
    for name in sorted(owner.store.rows):
        boxes[name]=QCheckBox(name.replace('&','&&'))
        body.addWidget(boxes[name])
    shared=QCheckBox(t['shared343'])
    body.addWidget(shared)
    start=QPushButton(t['preview343'])
    start.clicked.connect(picker.accept)
    body.addWidget(start)
    picker.fit_content(540)
    if not picker.exec():
        picker.deleteLater()
        return
    names=[n for n,b in boxes.items() if b.isChecked()]
    use_shared=shared.isChecked()
    picker.deleteLater()
    if len(names)<2:
        owner.result.setText(t['targets343'])
        return
    common=None
    if use_shared:
        from pathlib import Path
        from paths import checked_patch_path
        from cam_rollout import LIMITS, elf
        from receiver_tools import bounded
        path,_=QFileDialog.getOpenFileName(owner,t['shared343'])
        if not path:
            return
        data=bounded(checked_patch_path(Path(path)),LIMITS['cam'])
        elf(data)
        common=(path,sha256(data).hexdigest())
        del data
    dialogs=[]
    ready=[]
    completed=[]
    try:
        for name in names:
            p=load_profile(owner.store.home,name,owner.store.rows[name][0])
            d=CamDialog(owner,p)
            dialogs.append(d)
            d.sync_phase='prepare'
            d.shared_binary=common
            d.setWindowTitle(t['multi343']+' · '+name)
            d.page.setCurrentIndex(3)
            if common:
                d.rollout.buttons['roll_select'].hide()
            for k,b in d.rollout.buttons.items():
                if k not in ('roll_fetch','roll_select','roll_configs','roll_compare','roll_clear'):
                    b.hide()
            queue=QPushButton(t['queue343'],d)
            queue.setAutoDefault(False)
            d.layout().addWidget(queue)
            def enqueue(checked=False,dialog=d):
                if dialog.job is not None:
                    return
                try:
                    target(dialog)
                except (ValueError, KeyError, CamError):
                    dialog.result.setText(t['roll_compare'])
                    return
                dialog.done(43)
            queue.clicked.connect(enqueue)
            if d.exec()!=43:
                return
            queue.hide()
            ready.append(target(d))
        if not unique(ready):
            owner.result.setText(t['conflict']+' · '+t['targets343'])
            return
        if not ask(owner,t['multi343'],'\n'.join(item.summary for item in ready)+'\n'+t['roll_warning']):
            return
        for d,item in zip(dialogs,ready):
            current=load_profile(owner.store.home,d.initial.name,owner.store.rows[d.initial.name][0])
            if current!=d.initial or target(d)!=item:
                owner.result.setText(t['conflict'])
                return
            d.sync_phase='confirm'
            d.sync_target=item
            d.sync_success=False
            d.page.setCurrentIndex(3)
            d.page.setEnabled(False)
            submit=QPushButton(t['roll_transfer'],d)
            submit.setAutoDefault(False)
            d.layout().addWidget(submit)
            submit.clicked.connect(lambda _,dialog=d:dialog.rollout.run('roll_transfer'))
            d.exec()
            if not d.sync_success:
                owner.result.setText(t['halt343']+' · '+d.initial.name)
                return
            completed.append(d.initial.name)
        owner.result.setText(t['done'])
    finally:
        if completed:
            owner.result.setText(owner.result.text()+' · ✓ '+', '.join(completed))
        for d in dialogs:
            d.secret.clear()
            d.ssh_secret.clear()
            d.deleteLater()
