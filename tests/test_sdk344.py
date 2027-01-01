"""Offline SDK selection, archive boundaries and revision evidence."""
import hashlib
import io
import os
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from urllib.error import URLError

import multi_build
import multi_setup as sdk
from multi_text import TEXT
from oscam_revision import RevisionResult, comparison_reason, error_kind
from revision_overview import revision_overview


class Response(io.BytesIO):
    headers = {}
    def geturl(self):
        return "https://example.invalid/sdk"


def archive(name):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream,mode="w") as tar:
        item = tarfile.TarInfo(name)
        item.mode = 0o755
        item.size = 3
        tar.addfile(item,io.BytesIO(b"sdk"))
    return stream.getvalue()


class SDK(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.blobs = {sdk.source(name)[0]:archive("bin/"+cc)
                      for name,_,cc in sdk.PROFILES.values()}
        pins = {k:(url,hashlib.sha256(self.blobs[url]).hexdigest())
                for k,(url,_) in sdk.ARCHIVES.items() if k != "OpenSSL"}
        self.enterContext(patch.dict(sdk.ARCHIVES,pins))
        self.fetch = self.enterContext(patch("urllib.request.urlopen",
             side_effect=lambda url,**kw:Response(self.blobs[url])))

    def test_select(self):
        self.assertEqual(sdk.dependencies(["ARM"]),["vuplus4k_armv7","OpenSSL"])
        self.assertEqual(sdk.dependencies(["Mipsel","SH4"]),["openpli40","sh_4"])
        self.assertEqual(sdk.dependencies(["GigaBlue"]),[sdk.GIGA])
        for bad in ([],["ARM","ARM"],["OpenSSL"],["../SH4"]):
            with self.assertRaises(ValueError):
                sdk.install(self.root,keys=bad)
        self.fetch.assert_not_called()

    def test_single_then_multiple_and_reuse(self):
        multi_build.run("install",str(self.root),"","Mipsel")
        self.assertEqual(self.fetch.call_count,1)
        self.assertIsNone(sdk.installed(self.root,"SH4"))
        multi_build.run("install",str(self.root),"","Mipsel,SH4")
        self.assertEqual(self.fetch.call_count,2)
        for key in ("Mipsel","SH4"):
            self.assertEqual(sdk.installed(self.root,key),self.root/"SDK-Selected")

    def test_interrupted_and_resume(self):
        self.fetch.side_effect = [Response(self.blobs[sdk.source("openpli40")[0]]),URLError("offline")]
        with self.assertRaises(URLError):
            sdk.install(self.root,keys=["Mipsel","SH4"])
        self.assertIsNotNone(sdk.installed(self.root,"Mipsel"))
        self.assertIsNone(sdk.installed(self.root,"SH4"))
        self.fetch.side_effect = [Response(self.blobs[sdk.source("sh_4")[0]])]
        sdk.install(self.root,keys=["Mipsel","SH4"])
        self.assertEqual(self.fetch.call_count,3)

    def test_broken_and_aborted(self):
        self.fetch.side_effect = [Response(b"truncated"),SystemExit(130)]
        with self.assertRaisesRegex(ValueError,"SHA-256"):
            sdk.install(self.root,keys=["SH4"])
        with self.assertRaises(SystemExit) as exc:
            sdk.install(self.root,keys=["SH4"])
        self.assertEqual(exc.exception.code,130)
        self.assertFalse(list((self.root/"SDK-Cache").iterdir()))
        self.assertIsNone(sdk.installed(self.root,"SH4"))

    def test_low_space(self):
        with patch("shutil.disk_usage",return_value=SimpleNamespace(free=1)):
            with self.assertRaises(OSError):
                sdk.install(self.root,keys=["Mipsel"])
        self.assertIsNone(sdk.installed(self.root,"Mipsel"))

    def test_traversal(self):
        url = sdk.source("sh_4")[0]
        self.blobs[url] = archive("../escape")
        sdk.ARCHIVES["sh_4"] = url,hashlib.sha256(self.blobs[url]).hexdigest()
        with self.assertRaises(ValueError):
            sdk.install(self.root,keys=["SH4"])
        self.assertFalse(list(self.root.rglob("escape")))

    def test_existing(self):
        existing = self.root/"SDK-Selected"/"sh_4"
        existing.mkdir(parents=True)
        (existing/"keep").write_bytes(b"keep")
        with self.assertRaises(FileExistsError):
            sdk.install(self.root,keys=["SH4"])
        self.assertEqual((existing/"keep").read_bytes(),b"keep")
        self.fetch.assert_not_called()

    def test_cache(self):
        url = sdk.source("openpli40")[0]
        (self.root/url.split("/")[-1]).write_bytes(self.blobs[url])
        sdk.unpack("openpli40",self.root/"ok",self.root)
        self.fetch.assert_not_called()

    def test_revisions(self):
        a,b = "a"*40,"b"*40
        self.assertEqual(len(TEXT),8)
        for lang,t in TEXT.items():
            self.assertTrue(t["sdk_tip"])
            bad = RevisionResult("sync_pending",heads=(a,b))
            self.assertIn("Streamboard",comparison_reason(bad,lang))
            self.assertIn("GitHub",revision_overview(bad,lang))
            self.assertNotEqual(comparison_reason(bad,lang),
                                comparison_reason(RevisionResult("sync_pending",heads=(a,a)),lang))
        prefix = "OSCam upstream sync pending: "+a+" / "
        self.assertEqual(error_kind(ValueError(prefix+a)),"invalid")
        self.assertEqual(error_kind(ValueError(prefix+b)),"sync_pending")

    def test_existing_download_is_read_only(self):
        url = sdk.source("openpli40")[0]
        source = self.root/"s3"/"support"/"downloads"/url.split("/")[-1]
        source.parent.mkdir(parents=True)
        source.write_bytes(self.blobs[url])
        cache = self.root/"cache"
        cache.mkdir()
        with patch.object(sdk,"__file__",str(self.root/"multi_setup.py")):
            sdk.unpack("openpli40",self.root/"stage",cache)
        self.fetch.assert_not_called()
        self.assertEqual(source.read_bytes(),self.blobs[url])
        self.assertEqual((cache/source.name).read_bytes(),source.read_bytes())

    def test_arm_only(self):
        ssl = sdk.source("OpenSSL")[0]
        self.blobs[ssl] = archive("openssl-3.5.10/Configure")
        sdk.ARCHIVES["OpenSSL"] = ssl,hashlib.sha256(self.blobs[ssl]).hexdigest()
        def build(target,work,working,cc):
            self.assertTrue((work/"OpenSSL/openssl-3.5.10/Configure").is_file())
            self.assertEqual(cc.name,sdk.PROFILES["ARM"][2])
            (cc.parent/"libssl.a").write_bytes(b"fixture")
        with patch("shutil.which",return_value="tool"),patch.object(sdk,"build_ssl",side_effect=build) as called:
            sdk.install(self.root,keys=["ARM"])
            sdk.install(self.root,keys=["ARM"])
            called.assert_called_once()
        self.assertEqual(self.fetch.call_count,2)
