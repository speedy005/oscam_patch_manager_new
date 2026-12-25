import ast
import unittest
from pathlib import Path
from help_content import LABELS, TOPICS, TOPIC_IDS, labels, topics, find_topics, language_key

ROOT = Path(__file__).resolve().parents[1]


class HelpContentTests(unittest.TestCase):
    def test_six_complete_locales(self):
        self.assertEqual(set(TOPICS), {"de", "en", "gr", "it", "pl", "tr"})
        self.assertEqual(set(TOPICS), set(LABELS))
        for lang in LABELS:
            with self.subTest(lang=lang):
                self.assertEqual(len(LABELS[lang]), 8)
                self.assertTrue(all(x.strip() for x in LABELS[lang]))
                self.assertEqual(len(TOPICS[lang]), len(TOPIC_IDS))
                self.assertEqual(tuple(k for k, _, _ in topics(lang)), TOPIC_IDS)
                self.assertTrue(all(title.strip() and len(body) > 100 for _, title, body in topics(lang)))

    def test_localized_labels(self):
        self.assertEqual([labels(x)[0] for x in ("de", "en", "gr", "it", "pl", "tr")],
                         ["Hilfe", "Help", "Βοήθεια", "Aiuto", "Pomoc", "Yardım"])
        self.assertEqual(labels("el-GR"), labels("gr"))
        self.assertEqual(language_key("unknown"), "en")
        self.assertEqual(language_key(" DE-de "), "de")

    def test_search_accent_and_case(self):
        cases = (("de", "LAUTSTARKE", "audio"),
                 ("en", "sound test", "audio"),
                 ("gr", "ηχοι συστηματος", "audio"),
                 ("it", "SUONI", "audio"),
                 ("pl", "dzwieki", "audio"),
                 ("tr", "sistem sesleri", "audio"))
        for lang, query, expected in cases:
            self.assertIn(expected, [key for key, _, _ in find_topics(lang, query)], lang)

    def test_search_empty_and_no_result(self):
        for lang in TOPICS:
            self.assertEqual(find_topics(lang, "  "), topics(lang))
            self.assertEqual(find_topics(lang, "zzzzzzzzzz-unmatched"), ())

    def test_topic_ids_unique(self):
        self.assertEqual(len(set(TOPIC_IDS)), len(TOPIC_IDS))

    def test_dialog_uses_read_only_plain_text_and_local_search(self):
        source = (ROOT / "help_center.py").read_text(encoding="utf-8")
        ast.parse(source)
        self.assertIn("self.body.setReadOnly(True)", source)
        self.assertIn("self.body.setPlainText(body)", source)
        self.assertIn("find_topics(self.language, query)", source)
        self.assertNotIn("subprocess", source)
        self.assertNotIn("requests", source)
        self.assertNotIn("openUrl", source)

    def test_gui_wiring_and_language_refresh(self):
        gui = (ROOT / "gui.py").read_text(encoding="utf-8")
        settings = (ROOT / "gui_settings.py").read_text(encoding="utf-8")
        ast.parse(gui)
        ast.parse(settings)
        self.assertIn('self.help_button = icon_button("help", help_caption)', gui)
        self.assertIn("show_help_center(self, APP_VERSION, current_diff_colors)", gui)
        self.assertIn("self.help_button.setText(caption)", gui)
        self.assertIn("help_button.setText(caption)", settings)
