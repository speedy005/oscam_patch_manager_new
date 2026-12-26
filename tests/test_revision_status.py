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


class OnlineSourceDisplayTests(unittest.TestCase):
    languages = ("de", "en", "it", "pl", "tr", "gr")
    first = "a" * 40
    second = "b" * 40

    def test_verified_online_pair_independent_of_local_checkout(self):
        from oscam_revision import source_badge
        for state, local, revision in (("current", self.first, "12091"), ("local", "", ""),
                                       ("update", self.second, "12090"), ("history", self.second, "12092")):
            result = RevisionResult(state, revision, "12091", local, self.first, (self.first, self.first))
            for lang in self.languages:
                badge = source_badge(result, lang)
                self.assertIn("#00FF00", badge)
                self.assertTrue(badge.endswith("(r12091)</span>"))
                self.assertEqual(result.local_rev, revision)
            self.assertIn("OSCam-Revision ist aktuell", source_badge(result, "de"))

    def test_mirror_result_is_display_only_and_survives_language_refresh(self):
        from mirror_status_preview import MirrorPreview
        from oscam_revision import source_badge, comparison_reason, message
        from revision_overview import revision_overview
        for state in ("network", "fetch", "dns", "timeout"):
            result = RevisionResult(state, mirror_preview=MirrorPreview("12091", self.second))
            for lang in self.languages:
                badge = source_badge(result, lang)
                self.assertIn("speedy OSCam Git", badge)
                self.assertIn("Streamboard", badge)
                self.assertIn("(r12091)", badge)
                self.assertNotIn("#00FF00", badge)
                self.assertIn("r12091", revision_overview(result, lang))
                self.assertNotEqual(comparison_reason(result, lang), message(lang, "sync_pending"))
            self.assertEqual((result.remote, result.remote_rev, result.heads), ("", "", ()))

    def test_only_verified_differences_report_sync_pending(self):
        from oscam_revision import source_badge, comparison_reason, message
        for lang in self.languages:
            warning = message(lang, "sync_pending")
            for state in ("sync_pending", "history"):
                different = RevisionResult(state, heads=(self.first, self.second))
                self.assertEqual(comparison_reason(different, lang), warning)
                self.assertIsNone(source_badge(different, lang))
                for heads in ((), (self.first,), (self.first, self.first), (self.first, "invalid")):
                    self.assertNotEqual(comparison_reason(replace(different, heads=heads), lang), warning)
            for state in ("network", "timeout", "fetch", "changed", "invalid"):
                result = RevisionResult(state, heads=(self.first, self.second))
                self.assertNotEqual(comparison_reason(result, lang), warning)
                self.assertIsNone(source_badge(result, lang))
