import ast
from dataclasses import replace
from pathlib import Path
import unittest

from oscam_revision import RevisionResult
from revision_overview import revision_overview, refresh_labels


class OverviewTests(unittest.TestCase):
    def setUp(self):
        self.sha = 'a' * 40
        self.local = RevisionResult('local', remote_rev='12091', remote=self.sha,
                                    heads=(self.sha, self.sha))

    def test_missing_local(self):
        text = revision_overview(self.local, 'de')
        self.assertIn('Online-Basis: r12091', text)
        self.assertIn('Lokaler HEAD: Kein lokales Checkout', text)
        self.assertIn('Keine automatische Auswahl', text)

    def test_current(self):
        result = replace(self.local, state='current', local=self.sha, local_rev='12091')
        text = revision_overview(result, 'de')
        self.assertIn('stimmen überein', text)
        self.assertIn('Lokaler HEAD: r12091', text)

    def test_newer_available(self):
        result = replace(self.local, state='update', local='b'*40, local_rev='12090')
        text = revision_overview(result, 'de')
        self.assertIn('Neuere Online-Basis verfügbar', text)
        self.assertIn('Lokaler HEAD: r12090', text)
        self.assertIn('Online-Basis: r12091', text)

    def test_pending_no_stale_success(self):
        for result in (None, self.local):
            text = revision_overview(result, 'de', pending=True)
            self.assertIn('Prüfung läuft', text)
            self.assertNotIn('12091', text)

    def test_bad_or_unverified_result(self):
        for result in (None, replace(self.local, heads=()),
                       replace(self.local, remote='bad'),
                       replace(self.local, remote_rev='<b>'),
                       replace(self.local, state='network'),
                       replace(self.local, state='history'),
                       replace(self.local, state='current')):
            self.assertIn('Online-Basis: Nicht geprüft', revision_overview(result, 'de'))

    def test_error_reason_preserved(self):
        self.assertIn('Netzwerkverbindung fehlgeschlagen',
                      revision_overview(replace(self.local, state='network'), 'de'))

    def test_all_languages(self):
        for lang in ('de', 'en', 'it', 'pl', 'tr', 'gr', 'el', 'xx'):
            self.assertIn('r12091', revision_overview(self.local, lang))
            self.assertTrue(all(refresh_labels(lang)))

    def test_new_button_only_checks_status(self):
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'gui_layout.py').read_text(encoding='utf-8'))
        method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                      and n.name == '_choose_patch_create_mode')
        refresh = next(n for n in ast.walk(method) if isinstance(n, ast.If)
                       and ast.unparse(n.test) == 'clicked is refresh')
        calls = {ast.unparse(n.func) for n in ast.walk(refresh) if isinstance(n, ast.Call)}
        self.assertEqual(calls, {'closing', 'getattr', 'self.start_oscam_update_check', 'self.append_info'})
        self.assertIsInstance(refresh.body[-1], ast.Return)
