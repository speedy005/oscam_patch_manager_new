"""One offline regression run. No application, repository, installer or receiver launch."""
import ast
import ctypes
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def windows_target():
    from version_metadata import check_version_files, read_marker
    if ROOT.name != 'Entwicklung' or ROOT.parent.name.casefold() != 'oscam-338':
        raise SystemExit('Falscher Entwicklungsordner.')
    entry = ROOT / 'main.py'
    if not entry.is_file() or entry.resolve() != entry:
        raise SystemExit('Ungültiger Programmeinstieg.')
    check_version_files(read_marker(ROOT / 'version.txt'), read_marker(ROOT / 'paths.py'), '3.3.8')
    return entry


def make_copy(target):
    import shutil
    listing = ROOT.parent / 'Nachweise-3.3.7' / 'FULL-3.3.7.sha256'
    paths = [line[66:] for line in listing.read_text(encoding='utf-8').splitlines()]
    paths.append('tests/regression338.py')
    for name in paths:
        rel = Path(name)
        if rel.is_absolute() or rel.drive or '..' in rel.parts:
            raise ValueError('Ungültiger Kopierpfad')
        if rel.parts[0] == 'tests' and name != 'tests/regression338.py':
            continue
        if rel.suffix.lower() not in {'.py', '.txt', '.json', '.png', '.ico', '.svg', '.wav', '.qss', '.ttf', '.md'}:
            continue
        src = ROOT / rel
        if src.resolve(strict=True) != src or not src.is_file():
            raise ValueError('Unzulässige Verknüpfung in der Testquelle')
        dest = target / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)


def isolated_env(home):
    # Only inherit OS and device basics. Never forward a user profile or Git credentials.
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        'SYSTEMROOT', 'WINDIR', 'COMSPEC', 'SYSTEMDRIVE', 'PATHEXT', 'PROCESSOR_ARCHITECTURE',
        'NUMBER_OF_PROCESSORS', 'PROGRAMFILES', 'PROGRAMFILES(X86)', 'COMMONPROGRAMFILES',
        'PROGRAMW6432', 'OS', 'LANG', 'LC_ALL', 'LD_LIBRARY_PATH'}}
    env['PATH'] = str(Path(sys.executable).parent)
    if os.name == 'nt':
        system = Path(os.environ['SystemRoot'])
        env['PATH'] = os.pathsep.join(map(str, (Path(sys.executable).parent, system/'System32', system)))
    for key, sub in [('HOME',''), ('USERPROFILE',''), ('APPDATA','roaming'), ('LOCALAPPDATA','local'),
                     ('TEMP','temp'), ('TMP','temp'), ('TMPDIR','temp'), ('XDG_CONFIG_HOME','config'),
                     ('XDG_DATA_HOME','data'), ('XDG_CACHE_HOME','cache')]:
        path = home / sub
        path.mkdir(parents=True, exist_ok=True)
        env[key] = str(path)
    env.update(QT_QPA_PLATFORM='windows' if os.name == 'nt' else 'offscreen',
               GIT_CONFIG_NOSYSTEM='1', GIT_TERMINAL_PROMPT='0')
    return env


def run_component(stage):
    import json
    base = ROOT.parent
    if (not base.name.startswith('OPM338-') or ROOT.name != 'app'
            or Path(os.environ['HOME']).resolve() != base/'profile'
            or not (base/'session').is_file() or Path.cwd() != ROOT):
        raise SystemExit('Nur in der temporären Testkopie zulässig.')
    import time
    started = time.monotonic()
    def trace(message):
        if stage == 'splash':
            with (base/'splash.log').open('a', encoding='utf-8') as stream:
                stream.write(f'{time.monotonic()-started:.3f} s · {message}\n')
    trace(f'Testprozess {os.getpid()} gestartet')
    result = {}
    def record(name, value):
        result[name] = value
        (base / (stage + '.json')).write_text(json.dumps(result), encoding='utf-8')

    def guard(event, args):
        if event in ('socket.connect', 'socket.getaddrinfo', 'socket.sendto', 'subprocess.Popen',
                     'os.system', 'os.startfile', 'webbrowser.open', 'winreg.SetValue',
                     'winreg.CreateKey', 'winreg.DeleteKey', 'winreg.DeleteValue'):
            raise PermissionError(event)
        paths = ()
        if event == 'open' and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
            paths = args[:1]
        elif event in ('os.mkdir', 'os.remove', 'os.rmdir', 'os.chmod', 'os.utime'):
            paths = args[:1]
        elif event in ('os.rename', 'os.link', 'os.symlink'):
            paths = args[:2]
        for path in paths:
            if isinstance(path, (str, bytes)) and not Path(os.fsdecode(path)).resolve().is_relative_to(base):
                raise PermissionError('Schreibziel außerhalb der Testkopie')
    sys.addaudithook(guard)
    sys.modules['keyring'] = None
    trace('Qt-Import beginnt')
    from PyQt6 import QtCore as Qt, QtWidgets as Widgets
    from PyQt6.QtGui import QGuiApplication
    class Settings(Qt.QSettings):
        def __init__(self, *args, **kwargs):
            super().__init__(str(base/'profile'/'qt.ini'), Qt.QSettings.Format.IniFormat)
            self.setFallbacksEnabled(False)
    Qt.QSettings = Settings
    private = Qt.QMimeData()
    Widgets.QApplication.clipboard = staticmethod(lambda: private)
    QGuiApplication.clipboard = staticmethod(lambda: private)
    import paths
    if paths.APP_VERSION != '3.3.8' or not paths.APP_PATHS.config_dir.resolve().is_relative_to(base/'profile'):
        raise RuntimeError('Testprofil nicht isoliert')
    paths.APP_PATHS.ensure_user_dirs()
    config = dict(language='de', ui_scale_percent=100, splash_volume=30, splash_sound_enabled=True)
    paths.APP_PATHS.config_file.write_text(json.dumps(config), encoding='utf-8')
    from qt_webengine_runtime import prepare_webengine
    prepare_webengine()
    from dialogs_splash import CinematicMatrixSplash
    trace('Qt-Anwendung wird erstellt')
    app = Widgets.QApplication([])
    app.setQuitOnLastWindowClosed(False)
    app.setStyle('Fusion')
    app.setApplicationName('OPM338-Praxis')
    def fail(kind, error, tb):
        import traceback
        traceback.print_exception(kind, error, tb, file=sys.__stderr__)
        record('Fehler', kind.__name__)
        app.exit(1)
    sys.excepthook = fail
    later = Qt.QTimer.singleShot
    # The dependency installer and the online startup checks are outside this run.
    CinematicMatrixSplash.run_bootstrap_checks = lambda obj: obj._on_bootstrap_complete(True, 'offline')
    trace('Splash wird erstellt')
    splash = CinematicMatrixSplash(duration=6000 if stage == 'splash' else 2200,
                                   sound_enabled=stage=='gui', sound_volume=30, language='de')
    window = None
    if stage == 'splash':
        class PaintProbe(Qt.QObject):
            painted = False

            def eventFilter(self, obj, event):
                if event.type() == Qt.QEvent.Type.Paint:
                    self.painted = True
                return False

        probe = PaintProbe(splash)

        def visible():
            handle = splash.windowHandle()
            return (probe.painted and splash.isVisible() and not splash.isMinimized()
                    and handle is not None and handle.isExposed() and not splash.is_closing)

        def await_visible():
            if not visible():
                later(25, await_visible)
                return
            record('Splash sichtbar', True)
            trace('Splash sichtbar, gezeichnet und exponiert')
            later(550, cancel)

        def begin_probe():
            trace('Ereignisschleife aktiv')
            splash.installEventFilter(probe)
            splash.update()
            later(25, await_visible)

        def cancel():
            if not visible() or not splash.close_button.isEnabled():
                trace('Splash nicht mehr sichtbar oder Abbruch gesperrt')
                app.exit(2)
                return
            trace('Abbruch angefordert')
            splash.close_button.click()
            trace('Klick verarbeitet')
        def cancelled():
            trace('Abbruchsignal empfangen')
            record('Abbruchsignal', True)
        splash.cancelled.connect(cancelled)
        # Match startup.py and starter.py: close the splash before quitting Qt.
        splash.cancelled.connect(app.quit, Qt.Qt.ConnectionType.QueuedConnection)
        splash.finished.connect(lambda: (trace('Unerwartetes Startsignal'), app.exit(1)))
        app.aboutToQuit.connect(lambda: trace('Qt aboutToQuit'))
    else:
        import gui
        from oscam_git_sync import SyncController
        SyncController.start = lambda *a, **k: None
        gui.PatchManagerGUI._start_initial_status_checks = lambda self: None

        class ReadOnly(Qt.QObject):
            def eventFilter(self, obj, event):
                return event.type() in blocked
        blocked = {getattr(Qt.QEvent.Type, name) for name in (
            'MouseButtonPress', 'MouseButtonRelease', 'MouseButtonDblClick', 'KeyPress',
            'KeyRelease', 'Shortcut', 'ContextMenu', 'Wheel', 'Drop', 'DragEnter', 'TouchBegin')}
        readonly = ReadOnly(app)
        app.installEventFilter(readonly)
        def launch():
            nonlocal window
            window = gui.PatchManagerGUI()
            def audio(name, backend):
                if name in ('login', 'exit', 'revision'):
                    record('Audio ' + name, backend in ('Windows WAV', 'Qt Multimedia', 'Qt MediaPlayer'))
            window.sound_manager.playback_report.connect(audio)
            window.setWindowTitle('3.3.8 · Lokaler Sichttest · automatische Bedienung')
            window.show_saved_window()
            record('Hauptfenster', window.isVisible())
            later(1200, copy_log)

        def copy_log():
            text = 'Testprofil A · 802\nTestprofil B · 803\nÄöü Ω\n'
            window.info_text.setPlainText(text)
            window.copy_log_button.click()
            editor = Widgets.QPlainTextEdit()
            editor.insertFromMimeData(private)
            record('Privater Kopierpuffer', editor.toPlainText() == text)
            editor.clear()
            private.clear()
            home = window.screen()
            other = next((s for s in app.screens() if s.devicePixelRatio() != home.devicePixelRatio()), None)
            sequence = [(home, 100), (home, 125)]
            if other is not None:
                sequence.append((other, 125))
            sequence.append((home, 100))
            record('Zwei unterschiedliche Skalierungen', other is not None)
            window.sound_manager.play_revision()
            def step(i):
                if i == len(sequence):
                    record('Ablauf vollständig', True)
                    app.setQuitOnLastWindowClosed(True)
                    window.close()
                    return
                screen, percent = sequence[i]
                window.windowHandle().setScreen(screen)
                window.move(screen.availableGeometry().topLeft() + Qt.QPoint(25, 30))
                window.interface_scale.apply(percent)
                later(300, lambda: window.fit_screen(center=True))
                def measure():
                    record(f'Fenster {i+1} ({percent} %)', window.isVisible()
                           and window.screen() == screen and window.interface_scale.percent == percent
                           and screen.availableGeometry().contains(window.frameGeometry()))
                later(1150, measure)
                later(4200, lambda: step(i+1))
            window.showNormal()
            step(0)
        splash.finished.connect(lambda: later(0, launch))
        splash.cancelled.connect(lambda: app.exit(1))
    splash.show()
    if stage == 'splash':
        # show() can process events itself. Arm the probe only after it returns.
        later(0, begin_probe)
    else:
        record('Splash sichtbar', splash.isVisible())
    trace('Ereignisschleife beginnt')
    later(10000 if stage == 'splash' else 65000,
          lambda: (trace('Interne Frist erreicht'), app.exit(3)))
    status = app.exec()
    trace(f'Ereignisschleife beendet ({status})')
    return status


def practice(splash_only=False):
    import json
    from datetime import datetime
    windows_target()
    if sys.platform == 'win32' and ctypes.windll.shell32.IsUserAnAdmin():
        raise SystemExit('Bitte im normalen Benutzerkonto ohne Administratorrechte starten.')
    report = ROOT.parent / datetime.now().strftime('Abnahme-%Y%m%d-%H%M%S-%f.md')
    print('Entwicklung:', ROOT, '\nTest-Python:', sys.executable)
    if splash_only:
        print('Nur Splash-Abbruch. Keine manuelle Eingabe erforderlich.', flush=True)
    else:
        print('Splash-Abbruch, danach Sicht- und Hörtest. Bitte Fenster und Töne beobachten.', flush=True)
    incomplete = False
    with report.open('x', encoding='utf-8') as out:
        def log(label, status):
            print(label, status, flush=True)
            out.write(f'- {label} · {status}\n')
            out.flush()
        out.write('# Windows-Praxis 3.3.8\n\n')
        print('Protokoll:', report, flush=True)
        with tempfile.TemporaryDirectory(prefix='OPM338-', dir=ROOT.parent) as temp:
            base = Path(temp)
            target = base / 'app'
            make_copy(target)
            (base/'session').touch()
            env = isolated_env(base/'profile')
            for stage in (('splash',) if splash_only else ('splash', 'gui')):
                code = None
                try:
                    run = subprocess.run([sys.executable, '-I', '-B', '-X', 'utf8',
                                          str(target/'tests'/'regression338.py'), '--component', stage],
                                         cwd=target, env=env, stdin=subprocess.DEVNULL,
                                         timeout=85 if stage=='gui' else 25)
                    code = run.returncode
                except (OSError, subprocess.TimeoutExpired) as exc:
                    incomplete = True
                    log(stage, 'blockiert · ' + type(exc).__name__)
                if stage == 'splash':
                    timeline = base/'splash.log'
                    if timeline.exists():
                        for line in timeline.read_text(encoding='utf-8', errors='replace').splitlines():
                            log('Verlauf', line)
                    else:
                        log('Verlauf', 'Keine Startmarke im Testprozess')
                data = base/(stage+'.json')
                try:
                    values = json.loads(data.read_text(encoding='utf-8')) if data.exists() else {}
                except (ValueError, OSError):
                    values = {}
                    incomplete = True
                    log(stage, 'unvollständiges Zwischenergebnis')
                for key, value in values.items():
                    status = 'OK' if value is True else ('offen' if key.startswith('Zwei ') else 'Fehler')
                    log(stage+' · '+key, status)
                expected = 'Abbruchsignal' if stage == 'splash' else 'Ablauf vollständig'
                # subprocess.run has waited for the child, independently of Qt's result.
                log(stage+' · Prozessende', 'offen' if code is None else f'bestätigt (Exitcode {code})')
                passed = (code == 0 and values.get(expected) is True
                          and values.get('Splash sichtbar') is True and 'Fehler' not in values)
                log(stage+' · Gesamtprüfung', 'OK' if passed else 'nicht bestanden')
                incomplete |= not passed or any(v is not True for k, v in values.items()
                                              if not k.startswith('Zwei '))
                if stage == 'gui':
                    for cue in ('login', 'revision', 'exit'):
                        if 'Audio '+cue not in values:
                            log('Audio '+cue, 'keine technische Rückmeldung')
                if stage == 'gui' and values.get('Hauptfenster'):
                    for label in ('Darstellung und Lesbarkeit bei Skalierungswechsel', 'Start-, Revisions- und Endton hörbar'):
                        reply = input(label+'? J/N/Enter für offen > ').strip().lower()
                        log(label, {'j':'OK', 'ja':'OK', 'n':'Fehler', 'nein':'Fehler'}.get(reply, 'offen'))
                        incomplete |= reply not in ('j', 'ja')
        out.write('\nSeparate Prüfungen siehe PRAXIS-3.3.8.md. Keine Freigabe durch diesen Lauf.\n')
    return 2 if incomplete else 0


def public_checks(log):
    import hashlib
    import json
    import time
    import urllib.request as web
    from http.client import HTTPException
    evidence = ROOT.parent / 'Nachweise-3.3.7'
    urls = json.loads((evidence/'Updatepruefung.json').read_text(encoding='utf-8'))['urls']
    sums = dict((line[66:], line[:64]) for line in
                (evidence/'Upload.sha256').read_text(encoding='utf-8').splitlines())
    version = 'https://raw.githubusercontent.com/speedy005/oscam_patch_manager_new/master/version.txt'
    prefix = 'https://github.com/speedy005/oscam_patch_manager_new/releases/download/v3.3.7/'
    client = web.build_opener(web.ProxyHandler({}))
    for file in ('version.txt', 'SHA256SUMS', 'oscam_patch_manager_new-3.3.7-full.zip',
                 'oscam_patch_manager_new-3.3.6-to-3.3.7-delta.zip'):
        url = version if file == 'version.txt' else prefix + file
        if url not in urls:
            log(file, 'offen · Adresse fehlt im Nachweis')
            continue
        start = time.monotonic()
        try:
            with client.open(url, timeout=10) as response:
                if response.status != 200 or not response.geturl().startswith('https://'):
                    raise ValueError('response')
                content = response.read(4 if file.endswith('.zip') else 16384)
            if file == 'version.txt':
                valid = content.strip() == b'3.3.7'
            elif file == 'SHA256SUMS':
                valid = hashlib.sha256(content).hexdigest() == sums[file]
            else:
                valid = content == b'PK\x03\x04'
            status = 'OK' if valid else 'abweichende Antwort'
            log(file, f'{status} · {time.monotonic()-start:.2f} s')
        except (OSError, HTTPException, ValueError) as exc:
            log(file, 'offen · ' + type(exc).__name__ + ' ' + str(getattr(exc, 'code', '')))


def remaining():
    from datetime import datetime
    windows_target()
    report = ROOT.parent / datetime.now().strftime('Restpraxis-%Y%m%d-%H%M%S-%f.md')
    print('Protokoll:', report, flush=True)
    incomplete = False
    with report.open('x', encoding='utf-8') as out:
        out.write('# Restpraxis 3.3.8 · Öffentliche Update-Adressen 3.3.7\n\n')
        def log(name, value):
            nonlocal incomplete
            incomplete |= not value.startswith('OK')
            print(name, value, flush=True)
            out.write(f'- {name} · {value}\n')
            out.flush()
        public_checks(log)
        out.write('\nNur Versionswert, Manifestabgleich und ZIP-Anfang. '
                  'Keine Installation. W2 mit einem Monitor nicht prüfbar und nicht releaseblockierend.\n')
    return 2 if incomplete else 0


if __name__ == '__main__' and sys.argv[1:] == ['--restpraxis']:
    if sys.platform != 'win32':
        sys.exit('Windows erforderlich.')
    sys.exit(remaining())
if __name__ == '__main__' and sys.argv[1:] in (['--windows-praxis'], ['--praxis'], ['--splash-only']):
    if sys.platform != 'win32':
        sys.exit('Windows erforderlich.')
    sys.exit(practice(splash_only=sys.argv[1] == '--splash-only'))
if __name__ == '__main__' and sys.argv[1:] in (['--component', 'splash'], ['--component', 'gui']):
    sys.exit(run_component(sys.argv[2]))


os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PyQt6 import QtCore as C, QtWidgets as W
from gui_screen_fit import ScreenDialog
from github_upload_service import verified_upload
import first_start
import multi_conflicts
import source_upload
import windows_msys2_setup as tools


def method(filename, name, **scope):
    # Load only the requested callback, without GUI bootstrap or multimedia.
    path = ROOT / filename
    tree = ast.parse(path.read_bytes())
    node, = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name]
    scope.update(__file__=str(path), QApplication=W.QApplication, TEXTS={},
                 when_idle=lambda owner, action: action(),
                 _build_menu_text=lambda *a, **k: 'test', _gui_action_text=lambda *a, **k: 'test')
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), 'exec'), scope)
    return scope[name]


class Screen(C.QObject):
    availableGeometryChanged = C.pyqtSignal(C.QRect)
    logicalDotsPerInchChanged = C.pyqtSignal(float)

    def availableGeometry(self):
        return self.area


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = W.QApplication.instance() or W.QApplication([])
        if cls.app.platformName() != 'offscreen':
            raise RuntimeError('Isolated Qt session required')

    def test_version(self):
        from version_metadata import check_version_files
        check_version_files((ROOT / 'version.txt').read_text(encoding='utf-8'),
                            (ROOT / 'paths.py').read_text(encoding='utf-8'), '3.3.8')

    def test_console_button(self):
        owner = Mock(TEXT={})
        owner.info_text = W.QTextEdit()
        button = W.QPushButton()
        callback = method('gui.py', 'copy_visible_console', self=owner)
        button.clicked.connect(callback)
        for text in ['Äöü Ω\n802\n803\n', 'B', '']:
            owner.info_text.setPlainText(text)
            button.click()
            self.assertEqual(self.app.clipboard().text(), text)
        owner.append_info.assert_not_called()

    def test_monitor_change(self):
        a, b = Screen(), Screen()
        a.area = C.QRect(0, 0, 1920, 1080)
        b.area = C.QRect(-1024, -100, 1024, 768)
        dialog = ScreenDialog()
        self.addCleanup(dialog.close)
        dialog.resize(1450, 830)
        dialog.show()
        self.app.processEvents()
        with patch.object(dialog, 'screen', return_value=a) as current:
            dialog._screen_changed(a)
            current.return_value = b
            dialog._screen_changed(b)
            self.app.processEvents()
            self.assertTrue(b.area.contains(dialog.frameGeometry()), (b.area, dialog.frameGeometry(), dialog.size()))
            with patch.object(dialog, 'fit_screen', wraps=dialog.fit_screen) as fit:
                a.logicalDotsPerInchChanged.emit(108)
                self.app.processEvents()
                fit.assert_not_called()
                b.area = C.QRect(-800, 0, 800, 540)
                b.logicalDotsPerInchChanged.emit(144)
                self.app.processEvents()
                fit.assert_called_once()
                self.assertTrue(b.area.contains(dialog.frameGeometry()), (b.area, dialog.frameGeometry(), dialog.size()))
                b.area = C.QRect(-720, 0, 720, 480)
                b.availableGeometryChanged.emit(b.area)
                self.app.processEvents()
                self.assertTrue(b.area.contains(dialog.frameGeometry()), (b.area, dialog.frameGeometry(), dialog.size()))

    def test_menus(self):
        for tool, slot in [('s3', 0), ('s3_speedy005', 1), ('s4', 0), ('ncam', 0)]:
            with self.subTest(tool=tool), patch.object(platform, 'system', return_value='Windows'), \
                    patch.object(W, 'QMessageBox') as box, patch.object(tools, 'prepare_tool') as prepare, \
                    patch.object(tools, 'launch_tool_menu') as launch:
                owner = Mock(LANG='de', S3_PATH='old', S4_PATH='s4', NCAM_PATH='s3_ncam_bonecrew')
                buttons = [object() for _ in range(3)]
                box.return_value.addButton.side_effect = buttons
                box.return_value.clickedButton.return_value = buttons[slot]
                prepare.side_effect = lambda name, path, **kw: path
                menu = 's3' if tool.startswith('s3') else tool
                method('gui_installation.py', 'start_' + menu + '_menu')(owner)
                box.critical.assert_not_called()
                prepare.assert_called_once()
                launch.assert_called_once()
                self.assertEqual(prepare.call_args.args, launch.call_args.args)
                name, folder = launch.call_args.args
                self.assertEqual((name, Path(folder).name), (tool, tools.TOOL_DIRECTORIES[tool]))
                if tool in ('s4', 'ncam'):
                    self.assertEqual(owner.S3_PATH, 'old')

    def test_tool_boundary(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            base = Path(folder)
            for name in ('s3', 's3_speedy005', 'ncam', 's4'):
                target = tools.get_tool_destination(base, name)
                target.mkdir(exist_ok=True, parents=True)
                script = target / ('s4' if name == 's4' else 's3')
                script.write_text('fixture')
                self.assertEqual(tools._find_script(target, name), script.resolve())
            target = tools.get_tool_destination(base, 'ncam')
            with patch.object(Path, 'resolve', autospec=True,
                              side_effect=lambda p: base / 's3' / 's3' if p.name == 's3' else p):
                self.assertIsNone(tools._find_script(target, 'ncam'))

    def test_emu_paths_and_receipts(self):
        tree = ast.parse((ROOT / 'github_patch_upload.py').read_bytes())
        mapping, = [n for n in ast.walk(tree) if isinstance(n, ast.Assign)
                    and ast.unparse(n.targets[0]) == 'variant_name']
        guard, = [n for n in ast.walk(tree) if isinstance(n, ast.If)
                  and ast.unparse(n.test).startswith('not verified_upload(')]
        for version, filename in [(802, 'oscam-emu.patch'), (803, 'oscam-emu-803.patch')]:
            scope = dict(emu_version=version, branch='test', new_commit='a'*40,
                         upload_plan={'remote':'fixture'}, verified_upload=verified_upload)
            exec(compile(ast.Module(body=[mapping], type_ignores=[]), 'mapping', 'exec'), scope)
            self.assertEqual(scope['variant_name'], filename)
            receipt = dict(verified=True, remote='fixture', commits={'test':'a'*40})
            for change in [{}, {'verified':False}, {'remote':'other'}, {'commits':{'test':'b'*40}}]:
                scope['upload_result'] = dict(receipt, **change)
                self.assertEqual(eval(compile(ast.Expression(guard.test), 'guard', 'eval'), scope),
                                 bool(change))

    def test_receipts(self):
        url = 'https://github.com/example/fixture.git'
        for variant in ('802', '803', 'source'):
            refs = {'test': {'802':'a','803':'b','source':'c'}[variant] * 40}
            plan = dict(repo='fixture', remote=url, commits=refs, confirmation_token='fixture')
            for change in [{}, {'verified': 1}, {'remote': url+'x'}, {'commits': {'test':'d'*40}},
                           {'commits': {'other': refs['test']}}]:
                receipt = dict(verified=True, remote=url, commits=refs)
                receipt.update(change)
                self.assertEqual(verified_upload(receipt, url, refs), not change)
                if variant == 'source':
                    service = Mock()
                    service.upload.return_value = receipt
                    with patch('patch_format.load_github_config', return_value={}):
                        if change:
                            with self.assertRaises(ValueError):
                                source_upload.send(service, plan)
                        else:
                            self.assertTrue(source_upload.send(service, plan))

    def test_cfg_multiple_files(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as folder:
            root = Path(folder)
            (root/'series').write_text('cfg-a.patch\ncfg-b.patch\n')
            def payload(day, value):
                return ('--- a\n+++ b\n@@ -0,0 +1,2 @@\n+one\n+two\n'
                        f'--- c\t2026-01-{day} 12:00:00 +0100\n+++ d\n@@ -1 +1 @@\n-old\n+{value}\n')
            (root/'cfg-a.patch').write_text(payload('01', 'new'))
            (root/'cfg-b.patch').write_text(payload('02', 'new'))
            self.assertEqual(multi_conflicts.check(root), [('dup_patch','CFG · series')])
            (root/'cfg-b.patch').write_text(payload('02', 'other'))
            self.assertEqual(multi_conflicts.check(root), [])
            data = '@@ -1 +1 @@\n--- a\t2026-01-01 12:00:00 +0100\n+++ b\n@@ -3 +3 @@\n'
            self.assertEqual(multi_conflicts._patch_payload(data), data)

    def test_update_exit(self):
        restart = method('gui_actions.py', '_offer_update_restart')
        with patch.object(W, 'QMessageBox') as box, patch.object(W, 'QApplication') as app, \
                patch.object(first_start, 'restart_gui') as start:
            box.return_value.clickedButton.return_value = box.return_value.addButton.return_value
            for error in [OSError(), RuntimeError(), lambda done: done()]:
                owner = Mock()
                owner.sound_manager.finish_with_exit.side_effect = error
                restart(owner)
                owner.close.assert_called_once()
                app.quit.assert_called_once()
                app.reset_mock()
            start.side_effect = OSError()
            owner = Mock()
            self.assertFalse(restart(owner))
            owner.close.assert_not_called()
            app.quit.assert_not_called()

    def test_linux_admin_guard(self):
        admin = method('gui_installation.py', 'restart_application_elevated')
        with patch.object(W, 'QMessageBox') as box, patch.object(C, 'QTimer') as timer, \
                patch.object(platform, 'system', return_value='Linux'), \
                patch.object(os, 'geteuid', return_value=1000, create=True), \
                patch.object(first_start, 't', return_value='root'), patch.object(subprocess, 'Popen') as launch:
            self.assertFalse(admin(Mock(), perform_update=True))
            box.warning.assert_called_once()
            launch.assert_not_called()
            timer.singleShot.assert_not_called()

    def test_admin(self):
        admin = method('gui_installation.py', 'restart_application_elevated')
        with patch.object(W, 'QMessageBox'), patch.object(C, 'QTimer') as timer, \
                patch.object(platform, 'system', return_value='Windows'), \
                patch.object(ctypes, 'windll', create=True) as win, patch.object(os, 'name', 'nt'), \
                patch.object(sys, 'argv', ['main.py','two words','--perform-update']):
            shell = win.shell32
            shell.IsUserAnAdmin.return_value = 0
            for code in (5, 33):
                shell.ShellExecuteW.return_value = code
                owner = Mock()
                self.assertEqual(admin(owner, perform_update=True), code == 33)
                owner._save_window_state.assert_called_once()
                self.assertEqual(shell.ShellExecuteW.call_args.args[3].count('--perform-update'), 1)
                self.assertEqual(timer.singleShot.call_count, int(code == 33))


if __name__ == '__main__':
    if sys.argv[1:]:
        sys.exit('Windows-Praxis über Start-Praxis-338.cmd starten.')
    os.chdir(ROOT)
    tempfile.tempdir = str(ROOT)
    suite = unittest.defaultTestLoader.loadTestsFromNames([
        '__main__.Checks', 'test_cfg337.CfgDuplicates',
        'test_portable_restart.RestartTests.test_update_restart_arguments',
        'test_portable_restart.RestartTests.test_child_waits_for_parent_shutdown_before_loading_settings',
        'test_images336.ReceiverHandoff', 'test_rollout337.RecoveryGuard',
        'test_release329_languages.LanguageTests.test_changelog_and_prompt'])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    failed = not result.wasSuccessful()
    for scale in ('1', '1.25', '1.5', '1.75', '2'):
        print('Qt scale', scale, flush=True)
        env = dict(os.environ, QT_SCALE_FACTOR=scale, QT_QPA_PLATFORM='offscreen',
                   PYTHONPATH=os.pathsep.join((str(ROOT), str(ROOT / 'tests'))))
        env.pop('QT_SCREEN_SCALE_FACTORS', None)
        try:
            run = subprocess.run([sys.executable, '-B', '-X', 'utf8', '-m', 'unittest',
                                  'regression338.Checks.test_monitor_change'],
                                 cwd=ROOT, env=env, timeout=30)
            failed |= run.returncode != 0
        except (OSError, subprocess.TimeoutExpired) as exc:
            print(exc)
            failed = True
    sys.exit(1 if failed else 2 if result.skipped else 0)
