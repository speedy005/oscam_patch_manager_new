"""New Quilt CFG duplicates in the builder. Decline the actual warning."""
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch


def run():
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from PyQt6.QtWidgets import QApplication, QWidget, QMessageBox
    from PyQt6.QtCore import QTimer
    from multi_dialog import Builder
    from multi_text import TEXT
    app=QApplication([])
    with tempfile.TemporaryDirectory(prefix='opm337-quilt-') as case:
        root=Path(case)
        source=root/'source'
        (source/'.pc').mkdir(parents=True)
        (source/'patches').mkdir()
        (source/'.pc/applied-patches').write_text('cfg-one.diff\ncfg-two.diff\n')
        for i,name in enumerate(('cfg-one.diff','cfg-two.diff'),1):
            stamp=f'2026-01-0{i} 01:02:03 +0100'
            (source/'patches'/name).write_text(
                f'--- config.h\t{stamp}\n+++ config.h\t{stamp}\n@@ -1 +1 @@\n-a\n+b\n')
        def snapshot():
            return {p.relative_to(source):p.read_bytes() for p in source.rglob('*') if p.is_file()}
        initial=snapshot()
        owner=QWidget()
        owner.app_paths=SimpleNamespace(install_dir=root/'app',config_dir=root)
        for lang in TEXT:
            owner.LANG=lang
            win=Builder(owner,owner)
            win.paths['source'].setText(str(source))
            win.paths['workspace'].setText(str(root/'work'))
            win.show()
            app.processEvents()
            seen=[]
            def decline():
                box=app.activeModalWidget()
                if isinstance(box,QMessageBox):
                    no=box.button(QMessageBox.StandardButton.No)
                    seen.append(bool(no and no==box.defaultButton()
                                     and box.windowTitle()==win.t['conflicts']
                                     and win.t['dup_patch'] in box.text()
                                     and 'CFG · .pc/applied-patches' in box.text()))
                    if no:
                        no.click()
                    else:
                        box.reject()
            timer=QTimer()
            timer.timeout.connect(decline)
            timer.start(25)
            with patch('multi_dialog.command') as command:
                win.buttons['all'].click()
                timer.stop()
                command.assert_not_called()
            if seen!=[True] or snapshot()!=initial or (root/'work').exists():
                raise RuntimeError(f'{lang} unexpected conflict handling {seen}')
            win.close()
            print(lang,'Quilt CFG OK',flush=True)


if __name__=='__main__':
    os.environ['QT_QPA_PLATFORM']='offscreen'
    run()
