"""Offline storage protection, with the original signed archives as fixtures only."""
import hashlib
import os
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

from application_services import UpdateInstallationService
import signed_updates as signed
import test_cam_store
import cam_store


@unittest.skipUnless(os.getenv('OPM_TEST_BASE_FULL') and os.getenv('OPM_TEST_SIGNED_DIR'), 'Signed fixtures required')
class UpdateStorage(unittest.TestCase):
    def exercise(self,mode,interrupt):
        old=Path(os.environ['OPM_TEST_BASE_FULL'])
        assets=Path(os.environ['OPM_TEST_SIGNED_DIR'])
        self.assertEqual(hashlib.sha256(old.read_bytes()).hexdigest(),
                         '0e26b17b3d131e4dedd7a1d0cb47f2422c53116e26555d129016bac3682431b0')
        calls=[]
        def local(url,limit,*,optional=False,**kwargs):
            prefix=signed.RELEASE_URL+'/v3.3.9/'
            name=url.removeprefix(prefix)
            self.assertTrue(url.startswith(prefix) and Path(name).name==name)
            if optional and mode=='full' and name.endswith('-delta.zip'):
                return None
            data=(assets/name).read_bytes()
            self.assertLessEqual(len(data),limit)
            calls.append(name)
            return data
        fixture=test_cam_store.CamStoreTest()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        with zipfile.ZipFile(old) as z:
            z.extractall(fixture.app.parent/'fixture')
        root=fixture.app.parent/'fixture'/signed.PACKAGE_ROOT
        service=UpdateInstallationService()
        env={k:str(fixture.home/'isolated') for k in ('APPDATA','LOCALAPPDATA','HOME','XDG_CONFIG_HOME')}
        with patch.dict(os.environ,env),patch.object(cam_store,'APP_PATHS',SimpleNamespace(install_dir=root)):
            store=fixture.prepare()
            before=store.load(fixture.version)
            original={p:p.read_bytes() for p in store.root.rglob('*') if p.is_file()}
            def progress(n,unused):
                if interrupt and n>=45:
                    raise RuntimeError('simulated installation failure')
            errors=[]
            args=root,'3.3.8','3.3.9'
            token=service.preview(*args)['confirmation_token']
            with patch.object(signed,'_download',local):
                result=service.install(*args,token,update_progress=progress,protected_dirs=('backup',),
                                       custom_keys=('s3_custom_path','ncam_custom_path','s4_custom_path'),
                                       report_failure=lambda *a:errors.append(str(a)))
            self.assertEqual(result,not interrupt,errors)
            self.assertTrue(any(f.endswith('-'+mode+'.zip.sig') for f in calls),calls)
            if interrupt:
                self.assertIn('simulated installation failure',str(errors))
            else:
                with zipfile.ZipFile(root/'backup/backup.zip') as archive:
                    self.assertFalse(any('cam-verwaltung' in n.casefold() for n in archive.namelist()))
            self.assertEqual((root/'version.txt').read_text().strip(),'3.3.8' if interrupt else '3.3.9')
            self.assertEqual(store.load(fixture.version),before)
            self.assertEqual(original,{p:p.read_bytes() for p in store.root.rglob('*') if p.is_file()})

    def test_full(self):
        self.exercise('full',False)

    def test_delta(self):
        self.exercise('delta',False)

    def test_rollback(self):
        self.exercise('delta',True)


class ProjectProtection(unittest.TestCase):
    def test_private_directories(self):
        from tempfile import TemporaryDirectory
        from application_services import ProjectBackupService, ProjectRestoreService, ServiceError
        with TemporaryDirectory() as temp:
            root=Path(temp)
            (root/'visible.txt').write_bytes(b'ok')
            for name in ('CAM-Verwaltung','Receiver-Praxis'):
                (root/name).mkdir()
                (root/name/'private').write_bytes(b'private')
                with self.assertRaises(ServiceError):
                    ProjectRestoreService()._destination(root,[],name+'/private')
            entries,_=ProjectBackupService()._inventory(root,[],root/'backup.zip')
            self.assertEqual([x['name'] for x in entries],['visible.txt'])
