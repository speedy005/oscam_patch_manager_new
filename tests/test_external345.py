import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from dataclasses import replace
import external_patch as e

DATA = (b"patch version: 2.26.12-12109-802 (90a6f65a)\n"
        b"diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -1 +1 @@\n-old\n+new\n")
KEY = "a"*40


def listing(files):
    rows, blobs = [], {}
    for name, data in files.items():
        key = hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
        rows.append(dict(path=name, sha=key, size=len(data), type="blob", mode="100644"))
        blobs[key] = data
    def read(path, size=None):
        if path == "commits?per_page=1":
            return [{"sha":KEY,"commit":{"tree":{"sha":KEY}}}]
        if path == "git/trees/"+KEY+"?recursive=1":
            return dict(sha=KEY, truncated=False, tree=rows)
        return blobs[path.split("/")[-1]]
    return read


class External(unittest.TestCase):
    def test_discovery(self):
        with patch.object(e,"get",side_effect=listing({
            "oscam-emu.patch":DATA, "sub/emu-803.patch":DATA.replace(b"-802",b"-803"),
            "README.md":b"text","bad.patch":b"<html>","link.diff":b"bad"})):
            items,bad=e.catalogue()
        self.assertEqual([(i.emu,i.revision) for i in items],[(802,"12109"),(803,"12109")])
        self.assertEqual(bad,["bad.patch","link.diff"])

    def test_invalid_metadata(self):
        for name,data in [("emu-803.patch",DATA),("r12108.diff",DATA),("x.patch",DATA.split(b"diff")[0]),
                          ("x.patch",DATA.replace(b"+++ b/x",b"+++ b/../x")),("x.patch",DATA[:-5]),
                          ("x.patch",DATA.replace(b"a/x",b"a/../x")),("x.patch",DATA+b"+#define EMU_VERSION 803\n"),
                          ("x.patch",DATA.replace(b"diff --git",b"patch version: unknown\ndiff --git"))]:
            with self.assertRaises(ValueError):
                e.inspect_patch(name, KEY, data)

    def test_corruption(self):
        with patch.object(e,"get",return_value=DATA):
            for mode in ("100644","120000"):
                with self.assertRaises(ValueError):
                    e.blob(dict(sha=KEY,size=len(DATA),mode=mode,type="blob"))
        for digest,expected in [(b"0"*64,0),(hashlib.sha256(DATA).hexdigest().encode(),1)]:
            with patch.object(e,"get",side_effect=listing({"x.patch":DATA,"x.patch.sha256":digest})):
                self.assertEqual(len(e.catalogue()[0]),expected)

    def test_save(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d).resolve()
            original=folder/"oscam-emu.patch"
            original.write_bytes(b"untouched")
            item=e.inspect_patch("oscam-emu.patch",KEY,DATA)
            target=e.save(folder,item)
            self.assertTrue(target.name.startswith("MOHAMED19OS-external-r12109-emu802-"))
            self.assertEqual(target.read_bytes(),DATA)
            with self.assertRaises(FileExistsError):e.save(folder,item)
            with self.assertRaises(ValueError):e.save(folder,replace(item,data=DATA+b"x"))
            self.assertEqual(original.read_bytes(),b"untouched")

    def test_anonymous(self):
        with patch.object(e,"build_opener") as build:
            res=build.return_value.open.return_value.__enter__.return_value
            res.read.return_value=b"[]"
            res.getcode.return_value=200
            e.get("commits?per_page=1")
            req=build.return_value.open.call_args.args[0]
            self.assertEqual(req.full_url,"https://api.github.com/repos/MOHAMED19OS/oscam-emu-patch/commits?per_page=1")
            self.assertEqual(req.get_method(),"GET")
            self.assertFalse(req.has_header("Authorization"))
            with self.assertRaises(ValueError):e.get("../user")

    def test_incomplete(self):
        with patch.object(e,"get",side_effect=[[{"sha":KEY,"commit":{"tree":{"sha":KEY}}}],dict(truncated=True)]):
            with self.assertRaises(ValueError):e.catalogue()
        self.assertEqual(len(e.TEXT),8)
        self.assertTrue(all(len(e.labels(lang))==9 for lang in e.TEXT))
