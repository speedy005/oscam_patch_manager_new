import unittest
from dataclasses import replace
from oscam_revision import RevisionResult, online_only_status


class RevisionDisplayTests(unittest.TestCase):
    def setUp(self):
        sha = 'a' * 40
        self.result = RevisionResult('local', remote_rev='12091', remote=sha, heads=(sha, sha))

    def test_verified_online_only(self):
        text = online_only_status(self.result, 'de')
        self.assertIn('Online-Basis geprüft', text)
        self.assertIn('r12091', text)
        self.assertIn('nicht ausgecheckt', text)
        self.assertEqual(self.result.state, 'local')

    def test_other_states_keep_warning_logic(self):
        for state in ('history', 'sync_pending', 'invalid', 'fetch', 'current', 'update', 'network', 'changed'):
            self.assertIsNone(online_only_status(replace(self.result, state=state), 'de'))

    def test_missing_inconsistent_or_invalid_metadata(self):
        for fields in ({'heads': ()}, {'heads': ('b'*40, 'a'*40)}, {'remote': 'bad'}, {'remote_rev': 'bad'}, {'local': 'b'*40}, {'local_rev': '12090'}):
            self.assertIsNone(online_only_status(replace(self.result, **fields), 'de'))

    def test_languages(self):
        for lang in ('de', 'en', 'it', 'pl', 'tr', 'gr', 'el', 'xx'):
            self.assertIn('r12091', online_only_status(self.result, lang))
