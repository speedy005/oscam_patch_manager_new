"""Layout of the new rollout results only. No live device, commands or credentials."""
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))


def main():
    from PyQt6.QtWidgets import QApplication, QWidget, QComboBox
    from PyQt6.QtCore import QPoint, QRect
    from PyQt6.QtGui import QColor
    import cam_access as cam
    from cam_dialog import CamDialog
    from cam_text import TEXT
    from themes import DIFF_COLORS
    from system_tools import style_tools
    app=QApplication(['CAM-337'])
    dpi=sys.argv[1]
    if dpi == 'native':
        if app.platformName() != 'windows':
            raise RuntimeError('No native Windows platform')
    elif abs(app.primaryScreen().devicePixelRatio()-int(dpi)/100) > 0.01:
        raise RuntimeError('Unexpected Qt scaling')
    if len(DIFF_COLORS)!=85 or len(TEXT)!=8:
        raise RuntimeError('Unexpected matrix size')
    root=Path.cwd()
    skip=set(json.loads((root/'skip.json').read_text(encoding='utf-8')))
    def offline(event,args):
        if event in ('socket.connect','socket.getaddrinfo','subprocess.Popen','os.startfile'):
            raise PermissionError(event)
    sys.addaudithook(offline)
    with tempfile.TemporaryDirectory() as home, patch.object(cam,'credential',return_value=''):
        owner=QWidget()
        owner.store=cam.core.Store(Path(home))
        owner.color_box=QComboBox()
        owner.color_box.addItems(list(DIFF_COLORS))
        profile=cam.Profile('Test A','192.168.10.31','root',manager='init.d',
                            binary='/opt/bin/oscam',service='/opt/init/softcam.oscam')
        for lang,t in TEXT.items():
            owner.LANG=lang
            win=CamDialog(owner,profile)
            win.page.setCurrentIndex(3)
            win.show()
            panel=win.rollout
            panel.versions.addItem('20261231-000000-0123456789abcdef')
            panel.finish('roll_transfer',('roll_partial',dict(cam='✓ '+'1'*64,script='= '+'2'*64)))
            for index,name in enumerate(DIFF_COLORS):
                if dpi=='native' and index!=0:
                    continue
                case=f'{dpi}/{lang}/{index}'
                if case in skip:
                    continue
                owner.color_box.setCurrentIndex(index)
                style_tools(owner,win)
                app.processEvents()
                app.processEvents()
                errors=[]
                color=QColor(DIFF_COLORS[name]['window_bg']).name()
                if 'QTabWidget::pane {background:'+color+';}' not in win.styleSheet():
                    errors.append('theme')
                text=panel.report.toPlainText()
                if any(t[k] not in text for k in ('roll_partial','roll_matches','roll_previous')):
                    errors.append('translation')
                rects=[]
                canvas=win.page.currentWidget().widget()
                for key,widget in [*panel.buttons.items(),('report',panel.report),('editor',panel.script)]:
                    rect=QRect(widget.mapTo(canvas,QPoint()),widget.size())
                    if not widget.isVisible() or not canvas.rect().contains(rect):
                        errors.append(key+' bounds')
                    if key in panel.buttons and (widget.width()<widget.sizeHint().width()
                                                 or widget.height()<widget.sizeHint().height()):
                        errors.append(key+' size')
                    if any(rect.intersects(other) for other in rects):
                        errors.append(key+' overlap')
                    rects.append(rect)
                if panel.report.viewport().height()<panel.report.fontMetrics().height():
                    errors.append('report height')
                print(json.dumps([case,errors]),flush=True)
            win.close()
            win.deleteLater()
            app.processEvents()


if __name__=='__main__':
    main()
