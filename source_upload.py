"""Send one selected upstream commit through the existing GitHub service."""
import os
import re
from tempfile import TemporaryDirectory

from PyQt6.QtCore import QThread, Qt
from PyQt6.QtWidgets import (QComboBox, QDialog, QFormLayout, QLabel,
                             QLineEdit, QMessageBox, QPushButton)

import paths
from application_services import ServiceError
from github_upload_service import GitHubUploadService
from oscam_source_integration import stream_master
from platform_services import ProcessRunner


class IsolatedGit(ProcessRunner):
    """Do not apply user URL rewrites, inherited repository paths or trace settings."""
    def run(self, argv, *, env=None, **options):
        clean = {k: v for k, v in (env or os.environ).items()
                 if not k.upper().startswith(('GIT_', 'OPM_GITHUB_', 'GCM_'))}
        if env and 'GIT_ASKPASS' in env:
            for name in ('GIT_ASKPASS', 'OPM_GITHUB_USERNAME', 'OPM_GITHUB_TOKEN'):
                clean[name] = env[name]
        clean.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                     GIT_TERMINAL_PROMPT='0', GIT_ALLOW_PROTOCOL='https',
                     GIT_CONFIG_COUNT='2', GIT_CONFIG_KEY_0='http.followRedirects',
                     GIT_CONFIG_VALUE_0='false', GIT_CONFIG_KEY_1='credential.helper',
                     GIT_CONFIG_VALUE_1='')
        return super().run(argv, env=clean, **options)


def target(text):
    name = text.strip().removeprefix('https://github.com/').removesuffix('/')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,104}', name):
        raise ValueError
    if name.split('/')[1].removesuffix('.git') in ('', '.', '..'):
        raise ValueError
    return GitHubUploadService._remote('https://github.com/' + name)


def selection(owner):
    commit = getattr(owner, 'selected_streamboard_commit', None)
    url = getattr(owner, 'selected_streamboard_commit_repo_url', None)
    if (url in paths.STREAM_REPO_CHOICES.values() and url == paths.get_selected_stream_repo_url()
            and re.fullmatch('[a-f0-9]{40}', commit or '')):
        return url, commit
    return None


def branches(service, remote):
    found = service._remote_heads(service._git_path(), remote, ())
    available = {}
    for branch, sha in found.items():
        try:
            available.update(service._refs({branch: sha}))
        except ServiceError:
            continue
    if not available:
        raise ValueError
    return available


def preview(service, directory, source, remote, branch, expected):
    url, commit = source
    git = service._git_path()

    def run(args, check=True):
        return service._run(git, args, cwd=directory, check=check, timeout=180)[1].strip()

    run(['init', '-q', '--template='])
    stream_master(run, url, selected=commit)
    run(['remote', 'add', 'origin', remote])
    # Detached private HEAD. No checkout or modification in the user's repository.
    run(['update-ref', '--no-deref', 'HEAD', commit])
    run(['read-tree', '--reset', '-u', 'HEAD'])
    run(['merge-base', '--is-ancestor', expected, commit])
    plan = service.preview(directory, remote, {branch: commit})
    if plan['head'] != commit or plan['expected_remote_heads'] != {branch: expected}:
        raise ValueError
    return plan


def send(service, plan):
    from patch_format import load_github_config
    config = load_github_config()
    result = service.upload(plan['repo'], plan['remote'], plan['commits'],
                            plan['confirmation_token'], username=config.get('username'),
                            token=config.get('token'))
    if (not result.get('verified') or result['commits'] != plan['commits']
            or result['remote'] != plan['remote']):
        raise ValueError
    return True


class Job(QThread):
    def __init__(self, parent, operation, args):
        super().__init__(parent)
        self.operation, self.args = operation, args
        self.result = None

    def run(self):
        try:
            self.result = self.operation(*self.args)
        except Exception:
            # Raw Git diagnostics can contain sensitive data.
            self.result = None


from gui_screen_fit import ScreenDialog


class SourceDialog(ScreenDialog):
    def __init__(self, owner, source):
        super().__init__(owner)
        self.source = source
        self.service = GitHubUploadService(runner=IsolatedGit())
        self.job = self.scratch = None
        self.t = lambda key: owner.get_t('source_upload' + key)
        self.setWindowTitle(self.t(''))
        form = QFormLayout()
        self.make_content().addLayout(form)
        self.repo = QLineEdit()
        self.repo.setPlaceholderText('owner/repository')
        self.load = QPushButton(self.t('_load'))
        self.branch = QComboBox()
        self.master = QLineEdit()
        self.master.setPlaceholderText(self.t('_master'))
        self.status = QLabel()
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.review = QPushButton(self.t('_review'))
        self.cancel = QPushButton(owner.get_t('cancel_button'))
        for button in (self.load, self.review, self.cancel):
            button.setAutoDefault(False)
        form.addRow('Commit', QLabel(source[1]))
        form.addRow('GitHub', self.repo)
        form.addRow(self.load)
        form.addRow('Branch', self.branch)
        for widget in (self.master, self.status, self.review, self.cancel):
            form.addRow(widget)
        self.repo.textChanged.connect(self.invalidate)
        self.load.clicked.connect(self.discover)
        self.branch.currentIndexChanged.connect(self.change_branch)
        self.master.textChanged.connect(self.refresh)
        self.review.clicked.connect(self.prepare)
        self.cancel.clicked.connect(self.reject)
        self.invalidate()

    def invalidate(self):
        self.branch.clear()
        self.status.clear()
        self.change_branch()

    def change_branch(self):
        self.master.clear()
        self.master.setVisible(self.branch.currentText().lower() == 'master')
        self.refresh()

    def refresh(self):
        chosen = self.branch.currentText()
        ready = self.job is None
        self.repo.setEnabled(ready)
        self.cancel.setEnabled(ready)
        self.load.setEnabled(ready and bool(self.repo.text().strip()))
        self.branch.setEnabled(ready and self.branch.count() > 0)
        self.master.setEnabled(ready)
        self.review.setEnabled(ready and bool(chosen) and (
            chosen.lower() != 'master' or self.master.text() == 'master'))

    def reject(self):
        if self.job is None:
            super().reject()

    def start(self, operation, *args):
        self.status.setText(self.t('_busy'))
        self.job = Job(self, operation, (self.service, *args))
        self.job.finished.connect(self.finished_job)
        self.refresh()
        self.job.start()

    def discover(self):
        self.invalidate()
        try:
            self.remote = target(self.repo.text())
        except ValueError:
            self.repo.clear()
            self.status.setText(self.t('_invalid'))
            return
        self.repo.setText(self.remote)
        self.start(branches, self.remote)

    def prepare(self):
        if not self.review.isEnabled() or selection(self.parent()) != self.source:
            self.status.setText(self.t('_select'))
            return
        self.scratch = TemporaryDirectory(prefix='opm-source-')
        self.start(preview, self.scratch.name, self.source, self.remote,
                   self.branch.currentText(), self.branch.currentData())

    def finished_job(self):
        job, self.job = self.job, None
        job.wait()
        job.deleteLater()
        self.status.clear()
        self.refresh()
        try:
            if job.result is None:
                self.status.setText(self.t({branches: '_list_error', preview: '_check_error',
                                            send: '_send_error'}[job.operation]))
            elif job.operation is branches:
                self.branch.blockSignals(True)
                for name, sha in sorted(job.result.items()):
                    self.branch.addItem(name, sha)
                self.branch.setCurrentIndex(-1)
                self.branch.blockSignals(False)
                self.change_branch()
            elif job.operation is preview:
                plan = job.result
                branch = self.branch.currentText()
                box = QMessageBox(self)
                box.setTextFormat(Qt.TextFormat.PlainText)
                box.setWindowTitle(self.windowTitle())
                box.setText(f"{plan['remote']}\nBranch: {branch}\n"
                            f"{plan['expected_remote_heads'][branch]}\n→ {plan['head']}\n\n"
                            + self.t('_confirm'))
                buttons = QMessageBox.StandardButton
                box.setStandardButtons(buttons.Yes | buttons.Cancel)
                box.setDefaultButton(buttons.Cancel)
                if box.exec() == buttons.Yes:
                    if selection(self.parent()) != self.source:
                        self.status.setText(self.t('_select'))
                        return
                    self.start(send, plan)
            else:
                QMessageBox.information(self, self.windowTitle(), self.t('_done'))
                self.accept()
        finally:
            if self.job is None and self.scratch is not None:
                self.scratch.cleanup()
                self.scratch = None


def show_source_upload(owner):
    source = selection(owner)
    if not source:
        QMessageBox.warning(owner, owner.get_t('source_upload'), owner.get_t('source_upload_select'))
        return
    dialog = SourceDialog(owner, source)
    dialog.exec()
    dialog.deleteLater()
