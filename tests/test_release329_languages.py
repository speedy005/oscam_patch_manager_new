"""Check actual release strings and their format fields without loading Qt."""
import ast
from pathlib import Path
import string
from urllib.parse import quote
import unittest
from unittest.mock import Mock

from patch_repository import _LABELS as SOURCES
from patch_status import _LABELS, _OVERVIEW, _UI
from patch_rotation import _MESSAGES, _KEYS
from release_text import KEYS, MESSAGES, label
from renew_status_dialog import create_dialog_text
from workflow_comparison import verify_emu

ROOT = Path(__file__).resolve().parents[1]
LANGS = {"de", "en", "gr", "it", "tr", "pl", "pt", "es"}


def selected_nodes(name, prefix):
    tree = ast.parse((ROOT / name).read_bytes())
    nodes = [n for n in tree.body if isinstance(n, ast.Assign)
             and ast.unparse(n.targets[0]).startswith(prefix)]
    return nodes


def fields(text):
    return sorted(k for _, k, _, _ in string.Formatter().parse(text) if k is not None)


class LanguageTests(unittest.TestCase):
    def test_patch_and_log(self):
        for table in (SOURCES, _LABELS, _OVERVIEW, _UI, MESSAGES, _MESSAGES):
            self.assertTrue(LANGS <= table.keys())
            for lang in LANGS:
                row = table[lang].split("|") if table is _MESSAGES else table[lang]
                self.assertEqual(len(row), len(_KEYS) if table is _MESSAGES else len(table["en"]))
                self.assertTrue(all(v.strip() for v in row))
        self.assertEqual(len(KEYS), len(MESSAGES["en"]))
        for lang in LANGS:
            for i, key in enumerate(KEYS):
                self.assertEqual(fields(MESSAGES[lang][i]), fields(MESSAGES["en"][i]))
                self.assertTrue(label(lang, key, version=803).strip())
            with self.assertRaises(ValueError) as e:
                verify_emu(b"#define EMU_VERSION 802", 803, lang)
            self.assertIn(label(lang, "mismatch", version=803), str(e.exception))
            dialog = create_dialog_text(lang)
            self.assertTrue(all(v.strip() for v in dialog))
            self.assertIn("oscam-emu-803", dialog[-1])
            self.assertEqual(len({f"{method} · EMU {v}" for method in dialog[2:4] for v in (802,803)}),4)
        self.assertEqual(create_dialog_text("el"), create_dialog_text("gr"))
        self.assertEqual(len({create_dialog_text(lang)[2:4] for lang in LANGS}),8)

    def test_update_text_and_placeholders(self):
        nodes = selected_nodes("gui_actions.py", "_GUI_ACTION_TEXTS")
        ns = {}
        exec(compile(ast.Module(body=nodes, type_ignores=[]), "gui_actions.py", "exec"), ns)
        table = ns["_GUI_ACTION_TEXTS"]
        self.assertEqual(set(table), LANGS)
        keys = set.intersection(*(set(k.arg for k in n.value.keywords) for n in nodes[1:]))
        self.assertGreaterEqual(len(keys), 56)
        for lang in LANGS:
            for k in keys:
                text = table[lang][k]
                self.assertTrue(text.strip())
                self.assertEqual(fields(text),fields(table["en"][k]), (lang,k))
                text.format(**dict.fromkeys(fields(text), 42))
        for k in ("update_restart_question", "progress_download", "progress_install_file"):
            self.assertEqual(len({row[k] for row in table.values()}),8)

    def test_changelog_and_prompt(self):
        version = (ROOT / "version.txt").read_text(encoding="utf-8").strip()
        ns = {"re": __import__("re"), "quote": quote, "_fetch_release_notes": Mock(return_value="OK")}
        tree = ast.parse((ROOT / "update_changelog.py").read_bytes())
        nodes = selected_nodes("update_changelog.py","TEXT")
        nodes += [n for n in tree.body if getattr(n, "name", "") == "fetch_release_notes"]
        exec(compile(ast.Module(body=nodes, type_ignores=[]), "update_changelog.py", "exec"), ns)
        self.assertEqual(set(ns["TEXT"]),LANGS)
        for lang in LANGS:
            texts = ns["TEXT"][lang]
            self.assertEqual(len(texts),4)
            self.assertTrue(all(v.strip() for v in texts))
            self.assertEqual(fields(texts[2]),["version"])
            ns["fetch_release_notes"](version, lang)
            filename = ns["_fetch_release_notes"].call_args.args[1]
            suffix = {"en":"", "gr":".el"}.get(lang, "." + lang)
            self.assertEqual(filename, "CHANGELOG" + suffix + ".md")
            self.assertEqual(f"# OSCam Patch-Manager {version}",
                             (ROOT / filename).read_text(encoding="utf-8").splitlines()[0])


class UpdatePresentationTests(unittest.TestCase):
    def test_theme_fill_contrast(self):
        tree = ast.parse((ROOT / "themes.py").read_bytes())
        nodes = [n for n in tree.body if
                 (isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "DIFF_COLORS")
                 or (isinstance(n, ast.For) and "DIFF_COLORS[_style]" in ast.unparse(n))]
        nodes += [n for n in ast.parse((ROOT / "update_changelog.py").read_bytes()).body
                  if getattr(n, "name", "") == "progress_colors"]
        ns = {}
        exec(compile(ast.Module(body=nodes, type_ignores=[]), "colors", "exec"), ns)
        self.assertGreaterEqual(len(ns["DIFF_COLORS"]), 85)

        def brightness(color):
            channels = bytes.fromhex(color[1:])
            values = [v / 3294.6 if v <= 10 else ((v / 255 + .055) / 1.055)**2.4 for v in channels]
            return .05 + sum(v*w for v,w in zip(values,(.2126,.7152,.0722)))

        for name, theme in ns["DIFF_COLORS"].items():
            track, fill = ns["progress_colors"](theme)
            self.assertEqual(track, theme["window_bg"])
            self.assertGreater(len(set(bytes.fromhex(fill[1:]))),1,name)
            dark, light = sorted(map(brightness, (track, fill)))
            self.assertGreaterEqual(light / dark, 3, name)

    def test_startup_error_is_formatted_once_in_every_language(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        import sys
        templates = []
        for filename in ("translations.py", "extended_languages.py"):
            for node in ast.walk(ast.parse((ROOT / filename).read_bytes())):
                if isinstance(node, ast.Dict):
                    templates.extend(ast.literal_eval(v) for k,v in zip(node.keys,node.values)
                                     if getattr(k, "value", None) == "update_error")
        self.assertEqual(len(set(templates)),8)
        fn = next(n for n in ast.walk(ast.parse((ROOT / "gui_actions.py").read_bytes()))
                  if getattr(n, "name", "") == "check_for_update_on_start")
        ns = {}
        exec(compile(ast.Module(body=[fn],type_ignores=[]),"gui_actions.py","exec"),ns)
        for template in templates:
            def task(action, completed):
                completed(None, ValueError("A <B> & C"))
                return True
            owner = SimpleNamespace(TEXT={"update_error":template},update_in_progress=lambda:False,
                                    _start_update_task=task,append_info=Mock(),info_text=object())
            with patch.dict(sys.modules, {"PyQt6": Mock(), "PyQt6.QtCore": Mock()}):
                ns["check_for_update_on_start"](owner)
            html = owner.append_info.call_args.args[1]
            self.assertNotIn("{error}", html)
            self.assertEqual(html.count("A &lt;B&gt; &amp; C"), 1)
