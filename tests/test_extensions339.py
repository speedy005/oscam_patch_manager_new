"""Offline checks for the 3.3.9 additions. No real profiles or credentials."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

import cam_access
import receiver_tools as core
import system_tools
from cam_text import TEXT
from webif_style_manager import designer_css, export_design, LocalDesigner
from webif_style_transfer import StyleError
from PyQt6.QtWidgets import QApplication, QWidget, QFileDialog, QPushButton


class Extensions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / 'receiver'
        self.home.mkdir(mode=0o700)
        self.rows = {k: ['127.0.0.1', 8443, True] for k in ('SecretName', 'SecretName · SlotB')}

    def test_overview(self):
        store = SimpleNamespace(home=self.home, rows=self.rows)
        p = cam_access.Profile('SecretName · SlotB', '127.0.0.1', 'hiddenUser',
                               service='softcam.oscam', manager='init.d')
        cam_access.save_profile(self.home, p)
        view = core.profile_overview(store, TEXT['de'])
        self.assertIn('Aktives Image unbekannt', view)
        self.assertIn('CAM · —', view)
        self.assertIn('Multiboot: SlotB', view)
        self.assertEqual(view.count('softcam.oscam'), 1)
        self.assertNotIn('hiddenUser', view)
        (self.home / ('cam-' + p.id + '.json')).write_text('{}')
        self.assertIn(TEXT['de']['invalid'], core.profile_overview(store, TEXT['de']))

    def test_privacy(self):
        raw = 'error https://user:password@private.box:9111/path\nwarning token=abc123\nother'
        for t in TEXT.values():
            report = core.anonymous_report(self.rows, raw, t)
            for private in ('SecretName', 'SlotB', '127.0.0.1', '8443', 'password',
                            'private.box', '9111', '/path', 'abc123'):
                self.assertNotIn(private, report)
            self.assertIn(t['warning'] + ': 1', report)
            self.assertIn('Multiboot: 1', report)

    def test_history(self):
        group = self.root / 'Auto-Backup' / '20270101-120000-0123456789ab'
        group.mkdir(parents=True)
        (group / 'private.txt').write_bytes(b'123')
        quarantine = self.home / 'Backups_delpiero' / 'quarantine-20270102-100000-0123456789ab'
        quarantine.mkdir(parents=True)
        (quarantine/'test.tmp').write_bytes(b'abcd')
        archives = self.root / 'backup'
        archives.mkdir()
        (archives/'previous-test.zip').write_bytes(b'123456')
        view = system_tools.storage_history(self.root, self.home, TEXT['de'])
        for value in ('3 B', '4 B', 'previous-test.zip · 6 B'):
            self.assertIn(value, view)
        self.assertLess(view.index('20270102'), view.index('20270101'))
        self.assertNotIn('private.txt', view)
        self.assertEqual((quarantine/'test.tmp').read_bytes(), b'abcd')
        (group/'nested').mkdir()
        self.assertIn(TEXT['de']['invalid'], system_tools.storage_history(self.root, self.home, TEXT['de']))

    def test_css(self):
        colors = ['#abcdef', '#101010', '#2199dd']
        with self.assertRaises(ValueError):
            designer_css('url(http://example.invalid)', *colors[1:], 16)
        with self.assertRaises(ValueError):
            designer_css(*colors, 400)
        with self.assertRaises(StyleError):
            export_design(self.root/'test.ini', colors, 16)
        target = self.root/'test.css'
        export_design(target, colors, 16)
        with self.assertRaises(FileExistsError):
            export_design(target, colors, 18)
        self.assertIn(b'16px', target.read_bytes())
        self.assertNotIn(b'url(', target.read_bytes())

    def test_controls(self):
        from receiver_dialog import ReceiverDialog
        from webif_style_manager import WebIFStyleManager
        from themes import current_diff_colors
        app = QApplication.instance() or QApplication([])
        owner = QWidget()
        owner.app_paths = SimpleNamespace(config_dir=self.root, ensure_config_dir=lambda: None)
        for lang,t in TEXT.items():
            owner.LANG = lang
            rx = ReceiverDialog(owner)
            self.assertTrue(rx.findChild(QPushButton, 'rx_rx_overview'))
            rx.raw.setPlainText('error hiddenToken')
            with patch.object(rx,'write_clipboard') as copy:
                rx.findChild(QPushButton, 'rx_report339').click()
                self.assertIn(t['report339'], rx.preview.toPlainText())
                copy.assert_not_called()
                rx.raw.clear()
                self.assertFalse(rx.preview_value)
            manager = WebIFStyleManager(owner, current_diff_colors, self.root / lang)
            target = self.root / (lang + '.css')
            def edit(dialog):
                dialog.pixels.setValue(21)
                self.assertIn('21px', dialog.sample.styleSheet())
                dialog.save()
                return dialog.result()
            with patch.object(LocalDesigner, 'exec', edit), patch.object(
                    QFileDialog,'getSaveFileName',return_value=(str(target),'')):
                manager.open_designer()
            self.assertIn(b'21px', target.read_bytes())
            self.assertEqual(manager.style.currentIndex(), 0)
            self.assertEqual(manager.style.itemData(1), target)
            rx.deleteLater()
            manager.deleteLater()
            app.processEvents()

    def test_history_and_overview_actions(self):
        from gui_screen_fit import AdaptiveDialog, ScreenDialog
        from receiver_dialog import ReceiverDialog
        from PyQt6.QtWidgets import QPlainTextEdit
        app = QApplication.instance() or QApplication([])
        owner = QWidget()
        owner.LANG = 'de'
        owner.app_paths = SimpleNamespace(install_dir=self.root, config_dir=self.root,
                                          ensure_config_dir=lambda: None)
        def history(dialog):
            dialog.findChild(QPushButton, 'history339').click()
            self.assertIn('Freier Speicher', dialog.findChild(QPlainTextEdit).toPlainText())
            self.assertFalse((self.root/'Auto-Backup').exists())
        with patch.object(AdaptiveDialog, 'exec', history):
            system_tools.show(owner)
        rx = ReceiverDialog(owner)
        rx.store.rows = self.rows
        shown = []
        def overview(dialog):
            shown.append(dialog.findChild(QPlainTextEdit).toPlainText())
        with patch.object(ScreenDialog, 'exec', overview):
            rx.findChild(QPushButton, 'rx_rx_overview').click()
        self.assertIn('SlotB', shown[0])
        app.processEvents()
