import os
from pathlib import Path
import tempfile
import unittest

from local_git_diagnostics import application_directory, path_inventory


class PathInventoryTests(unittest.TestCase):
    def test_application_root_does_not_depend_on_cwd(self):
        original_cwd = Path.cwd()
        expected = application_directory()
        with tempfile.TemporaryDirectory() as name:
            try:
                os.chdir(name)
                self.assertEqual(application_directory(), expected)
                self.assertNotEqual(application_directory(), Path.cwd())
            finally:
                os.chdir(original_cwd)

    def test_program_paths_are_reported_separately_and_not_created(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            program = root / "Program folder"
            program.mkdir()
            (program / "streamboard-git").mkdir()
            (program / "oscam-emu.patch").mkdir()  # Wrong type.
            managed = root / "managed" / "streamboard-git"
            output = path_inventory(program, [(managed, True)], root / "configured", "de")
            self.assertIn(f"Vorhanden: {program / 'streamboard-git'}", output)
            self.assertIn(f"Fehlt: {managed}", output)
            self.assertIn(f"Vorhanden, aber falscher Typ: {program / 'oscam-emu.patch'}", output)
            self.assertIn(f"Gespeicherter Arbeitsordner der Oberfläche: {root / 'configured'}", output)
            self.assertFalse(managed.parent.exists())
            self.assertFalse((program / "oscam-emu-source").exists())

    def test_localizations(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            for lang in ("de", "en", "it", "pl", "tr", "gr", "el"):
                text = path_inventory(root, [], None, lang)
                self.assertIn(str(root / "streamboard-git"), text)
                self.assertIn(str(root / "oscam-emu.patch"), text)
