from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from cryptography.fernet import Fernet
import cam_access as cam
import cam_rollout as roll
import cam_store as store
import update_installation
from test_rollout337 import Files, executable, temporary_home


class CamStoreTest(unittest.TestCase):
    def setUp(self):
        self.home = temporary_home(self)
        self.app = self.home/'app'
        self.app.mkdir()
        self.p = cam.Profile('Box · A','192.168.10.31','root',manager='init.d',
                             binary='/opt/bin/oscam',service='/opt/init/softcam.oscam')
        self.fs = Files()
        self.script = b'#!/bin/sh\ncase "$1" in\nstart) exec /opt/bin/oscam;;\nstop) killall oscam;;\nesac\n'
        self.fs.add(self.p.binary,data=executable(1))
        self.fs.add(self.p.service,data=self.script)
        self.config = self.p.path('oscam.user')
        self.fs.add(self.config,data=b'synthetic-private-value')
        self.client = Mock()
        self.client.get_transport.return_value.get_remote_server_key.return_value.fingerprint = 'trusted'
        self.client.open_sftp.side_effect = lambda:nullcontext(self.fs)
        self.key = {'cam-backup-v1':Fernet.generate_key().decode()}
        self.slot = 'Slot-1'
        for item in (patch.object(cam,'ssh_session',side_effect=lambda *a:nullcontext(self.client)),
                     patch.object(cam.transfer,'Vault',return_value=self.key),
                     patch.object(store,'APP_PATHS',SimpleNamespace(install_dir=self.app)),
                     patch.object(store,'detect',side_effect=lambda c:self.slot)):
            item.start()
            self.addCleanup(item.stop)
        self.version = self.scope = self.approval = None
        self.source = self.home/'input'
        self.source.write_bytes(executable(2))
        self.text = self.script.decode().replace('exec ','')

    def call(self,key):
        return roll.execute(self.home,self.p,key,'fake',self.version,source=self.source,
                            text=self.text,approval=self.approval,scope=self.scope)[0]

    def prepare(self):
        self.version,_,self.root,self.scope,_ = self.call('roll_fetch')
        _,self.approval = self.call('roll_compare')
        return store.reopen(self.p,self.scope)

    def test_slot(self):
        mount = '53 42 8:1 /linuxrootfs2 / rw - ext4 /dev/root rw'
        self.assertEqual(store.active_slot('rootsubdir=linuxrootfs2',mount),'Slot-2')
        for args in ('','rootsubdir=linuxrootfs3','rootsubdir=linuxrootfs2 rootsubdir=linuxrootfs2'):
            with self.assertRaises(cam.CamError):
                store.active_slot(args,mount)

    def test_set(self):
        archive = self.prepare()
        self.assertTrue(self.root.is_relative_to(store.storage_path(self.app)/'CAM-Verwaltung'))
        self.assertTrue(update_installation._installer_private('CAM-Verwaltung'))
        self.assertFalse(any(b'synthetic-private-value' in f.read_bytes() for f in store.storage_path(self.app).rglob('*') if f.is_file()))
        self.assertEqual(archive.load(self.version)[2]['oscam.user'],b'synthetic-private-value')
        self.source.unlink()
        self.assertEqual(self.call('roll_transfer')[0],'done')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(2))
        _,self.approval=self.call('roll_restore_check')
        self.assertEqual(self.call('roll_restore')[0],'done')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))
        self.assertEqual(len(archive.versions()),2)

    def test_partial(self):
        self.prepare()
        rename = self.fs.posix_rename
        def fail_script(src,dst):
            if dst == self.p.service:
                raise OSError()
            rename(src,dst)
        self.fs.posix_rename = fail_script
        self.assertEqual(self.call('roll_transfer')[0],'roll_partial')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))
        self.assertTrue(list(self.root.glob('Wiederherstellung/*/restored')))

    def test_block(self):
        self.prepare()
        self.slot='Slot-2'
        with self.assertRaises(cam.CamError):
            self.call('roll_transfer')
        self.slot='Slot-1'
        self.fs.add(self.config,data=b'different')
        with self.assertRaises(cam.CamError):
            self.call('roll_transfer')
        self.key.clear()
        with self.assertRaisesRegex(cam.CamError,'keyring'):
            self.call('roll_transfer')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))

    def test_link(self):
        link=self.app/'CAM-Verwaltung'
        try:
            link.symlink_to(self.home,target_is_directory=True)
        except OSError as exc:
            if getattr(exc,'winerror',None)!=1314:
                raise
            # A real NTFS directory junction requires no symlink privilege.
            import subprocess
            subprocess.run(['cmd.exe','/d','/c','mklink','/J','CAM-Verwaltung','..'],
                           cwd=self.app,check=True,capture_output=True)
            self.assertTrue(link.lstat().st_file_attributes & 1024)
        self.assertTrue(link.samefile(self.home))
        with self.assertRaisesRegex(cam.CamError,"archive_error"):
            self.call('roll_fetch')

    def test_legacy(self):
        import cam_legacy
        install=self.app/('migration-'+'x'*96)/('y'*96)
        store.storage_path(install).mkdir(parents=True)
        binding=patch.object(store,'APP_PATHS',SimpleNamespace(install_dir=install))
        binding.start()
        self.addCleanup(binding.stop)
        archive = self.prepare()
        self.assertGreater(len(str(archive.root)),260)
        before=archive.load(self.version)
        legacy = roll.workspace(self.home,self.p)
        meta,pair = roll.capture(self.fs,self.p)
        version = roll.archive(legacy,self.p,'trusted',meta,pair)
        old = cam.Archive(self.home,self.p,'oscam.user',self.key)
        old.save_pair(b'synthetic-user',b'edited-user')
        reviewed = cam_legacy.inventory(self.home,archive)
        self.assertEqual(len(reviewed),5)
        for attempt in range(2):
            self.assertEqual(cam_legacy.import_reviewed(self.home,archive,reviewed),5)
        for name in reviewed:
            copied=archive.root/'Altbestand'/name
            original=store.storage_path(self.home)/name
            self.assertEqual(copied.read_bytes(),original.read_bytes())
            self.assertEqual(copied.stat().st_mtime_ns,original.stat().st_mtime_ns)
        self.assertNotIn(version,archive.versions())
        self.assertEqual(archive.load(self.version),before)
        self.assertEqual(self.call('roll_transfer')[0],'done')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(2))
        _,self.approval=self.call('roll_restore_check')
        self.assertEqual(self.call('roll_restore')[0],'done')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))
        self.assertEqual(self.fs.items[self.config][1],b'synthetic-private-value')
        self.assertEqual(archive.load(self.version),before)
        self.assertFalse(list(archive.root.rglob('*.tmp')))
        (legacy/'work'/version).write_bytes(b'changed')
        with self.assertRaises(cam.CamError):
            cam_legacy.import_reviewed(self.home,archive,reviewed)

    def test_foreign_change_during_recovery(self):
        self.prepare()
        rename = self.fs.posix_rename
        def conflict(src,dst):
            if dst == self.p.service:
                self.fs.add(self.p.binary,data=executable(9))
                raise OSError()
            rename(src,dst)
        self.fs.posix_rename=conflict
        self.assertEqual(self.call('roll_transfer')[0],'review')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(9))
        self.assertFalse(list(self.root.glob('Wiederherstellung/*/restored')))

    def test_key_guard(self):
        vault = Mock()
        vault.get.return_value=None
        folder = self.home/'cam-backups'
        folder.mkdir()
        (folder/'old.enc').write_bytes(b'old')
        with patch.object(cam.transfer,'Vault',return_value=vault):
            with self.assertRaisesRegex(cam.CamError,'keyring'):
                store.first_key(self.home)
            vault.put.assert_not_called()

    def test_panel(self):
        import cam_dialog
        from PyQt6.QtWidgets import QApplication,QWidget
        from PyQt6.QtTest import QTest
        from cam_text import TEXT
        app=QApplication.instance() or QApplication([])
        owner=QWidget()
        owner.store=cam.core.Store(self.home)
        owner.LANG='de'
        for labels in TEXT.values():
            self.assertTrue(all(labels[k] for k in ('roll_legacy','roll_import','roll_key','roll_warning')))
        with patch.object(cam,'credential',return_value='dummy'),patch('cam_rollout_dialog.ask',return_value=True):
            dialog=cam_dialog.CamDialog(owner,self.p)
            dialog.show()
            panel=dialog.rollout
            def run(key):
                self.assertTrue(panel.buttons[key].isEnabled(),key)
                panel.buttons[key].click()
                for _ in range(500):
                    if dialog.job is None:
                        break
                    QTest.qWait(10)
                self.assertIsNone(dialog.job)
                self.assertIn(dialog.t['done'],dialog.result.text())
            run('roll_fetch')
            self.assertIn('Slot-1',panel.info.text())
            with patch('cam_rollout_dialog.QFileDialog.getOpenFileName',return_value=(str(self.source),'')):
                run('roll_select')
            self.assertTrue(Path(panel.source).is_relative_to(panel.root/'Neu'))
            self.assertEqual(self.source.read_bytes(),Path(panel.source).read_bytes())
            panel.script.setPlainText(self.text)
            run('roll_compare')
            run('roll_transfer')
            run('roll_restore_check')
            run('roll_restore')
            self.assertEqual(self.fs.items[self.p.service][1],self.script)
            dialog.reject()
            dialog.deleteLater()
            app.processEvents()

    def test_metadata_guard(self):
        archive = self.prepare()
        attr = archive.load(self.version)[0]['config_meta']['oscam.user']
        self.assertEqual(attr['path'],self.config)
        self.fs.chmod(self.config,0o600)
        with self.assertRaisesRegex(cam.CamError,'conflict'):
            self.call('roll_transfer')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))

    def test_low_space(self):
        with patch.object(store.shutil,'disk_usage',return_value=SimpleNamespace(free=0)):
            with self.assertRaisesRegex(cam.CamError,'archive_error'):
                self.call('roll_fetch')
        self.assertFalse(list(store.storage_path(self.app).rglob('manifest.json')))

    def test_isolated_installs_and_tamper(self):
        a = self.prepare()
        other = self.home/'app-two'
        other.mkdir()
        with patch.object(store,'APP_PATHS',SimpleNamespace(install_dir=other)):
            b = store.reopen(self.p,self.scope)
            self.assertTrue(b.root.is_relative_to(store.storage_path(other)))
            self.assertEqual(b.versions(),[])
        target = next(a.root.glob('Konfiguration/Original/*/*.enc'))
        target.write_bytes(b'changed')
        with self.assertRaisesRegex(cam.CamError,'archive_error'):
            self.call('roll_transfer')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))

    def test_before_stop(self):
        archive = self.prepare()
        args=(self.home,self.p,self.client,self.version,self.source,self.text,self.approval,False,self.scope)
        roll.before_stop(*args)
        (archive.root/'Neu'/self.approval[2]/'CAM'/'cam').write_bytes(executable(3))
        with self.assertRaisesRegex(cam.CamError,'conflict'):
            roll.before_stop(*args)
        self.client.exec_command.assert_not_called()

    def restore_preview(self):
        report,self.approval=self.call('roll_restore_check')
        return report

    def test_complete_config_restore(self):
        second=self.p.path('oscam.server')
        self.fs.add(second,data=b'old-server')
        self.fs.chmod(second,0o600)
        archive=self.prepare()
        self.fs.add(self.config,data=b'new-user')
        self.fs.add(second,data=b'new-server')
        extra=self.p.path('oscam.conf')
        self.fs.add(extra,data=b'not-in-backup')
        report=self.restore_preview()
        self.assertIn(second,report)
        self.assertNotIn('old-server',report)
        self.assertEqual(self.call('roll_restore')[0],'done')
        self.assertEqual(self.fs.items[second][1],b'old-server')
        self.assertEqual(self.fs.items[second][0]&0o777,0o600)
        self.assertEqual(self.fs.items[self.config][1],b'synthetic-private-value')
        self.assertEqual(self.fs.items[extra][1],b'not-in-backup')
        recovery,=set(archive.versions())-{self.version}
        self.assertEqual(archive.load(recovery)[2]['oscam.server'],b'new-server')
        for f in store.storage_path(self.app).rglob('*'):
            if f.is_file():
                self.assertNotIn(b'new-server',f.read_bytes())

    def test_missing_and_late_conflict(self):
        self.prepare()
        self.fs.remove(self.config)
        self.restore_preview()
        self.fs.add(self.config,data=b'race')
        with self.assertRaisesRegex(cam.CamError,'conflict'):
            self.call('roll_restore')
        self.assertEqual(self.fs.items[self.config][1],b'race')
        self.fs.remove(self.config)
        self.fs.rename=self.fs.posix_rename
        self.restore_preview()
        self.assertEqual(self.call('roll_restore')[0],'done')
        self.assertEqual(self.fs.items[self.config][1],b'synthetic-private-value')

    def test_config_rollback(self):
        second=self.p.path('oscam.server')
        self.fs.add(second,data=b'old-server')
        self.prepare()
        self.call('roll_transfer')
        self.fs.add(second,data=b'new-server')
        self.fs.add(self.config,data=b'new-user')
        self.restore_preview()
        original=dict(self.fs.items)
        rename=self.fs.posix_rename
        def fail(src,dst):
            if dst == self.config:
                raise OSError('simulated interrupted set')
            rename(src,dst)
        self.fs.posix_rename=fail
        self.assertEqual(self.call('roll_restore')[0],'roll_partial')
        self.assertEqual(self.fs.items,original)

    def simulate_service(self, failure=None):
        self.actions=[]
        pause=patch('cam_transaction.time.sleep')
        self.pause=pause.start()
        self.addCleanup(pause.stop)
        self.fs.links['32']=self.p.binary
        self.fs.add('/proc/1/stat',data=b'1 (init) S 0 '+b'0 '*20)
        self.fs.add('/proc/32/stat',data=b'32 (oscam) S 1 '+b'0 '*20)
        def run(client,command):
            self.assertIs(client,self.client)
            action=command.split()[-1]
            self.assertEqual(command,self.p.service+' '+action)
            self.actions.append(action)
            if action=='stop':
                self.fs.links.pop('32')
            elif failure and self.actions.count('start')==1:
                if failure=='started':
                    self.fs.links['32']=self.p.binary
                return 1,''
            else:
                self.fs.links['32']=self.p.binary
            return 0,''
        service=patch.object(cam,'run_fixed',side_effect=run)
        service.start()
        self.addCleanup(service.stop)

    def guided(self, action='roll_transfer',**kw):
        return roll.execute(self.home,self.p,action,'fake',self.version,source=self.source,
                            text=self.text,approval=self.approval,scope=self.scope,
                            service_confirm=lambda *args:True,**kw)[0][0]

    def test_service_restart(self):
        self.simulate_service()
        self.prepare()
        self.assertEqual(self.guided(),'done')
        self.assertEqual(self.actions,['stop','start'])
        self.assertEqual(self.fs.links['32'],self.p.binary)

    def test_service_failure(self):
        self.simulate_service('failed')
        self.prepare()
        self.assertEqual(self.guided(),'roll_partial')
        self.assertEqual(self.actions,['stop','start','start'])
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))
        self.assertIn('32',self.fs.links)

    def test_started_but_returned_error(self):
        self.simulate_service('started')
        self.prepare()
        self.assertEqual(self.guided(),'roll_partial')
        self.assertEqual(self.actions,['stop','start','stop','start'])
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))

    def test_restore_live_state_over_snapshot(self):
        self.prepare()
        self.simulate_service()
        self.fs.add(self.config,data=b'live')
        self.restore_preview()
        self.assertEqual(self.guided('roll_restore'),'done')
        self.assertEqual(self.actions,['stop','start'])
        self.assertEqual(self.fs.items[self.config][1],b'synthetic-private-value')

    def test_manual_stop(self):
        self.simulate_service()
        self.prepare()
        guard=dict(source=self.source,text=self.text,approval=self.approval,version=self.version,
                   scope=self.scope,restore=False)
        self.assertEqual(cam.operate(self.home,self.p,'stop','fake','',roll_guard=guard,
                                     confirm=lambda *args:True),('stopped','running'))
        self.assertEqual(self.guided(stopped_by_panel=True),'done')
        self.assertEqual(self.actions,['stop','start'])

    def test_unsolicited_stop(self):
        self.simulate_service()
        self.prepare()
        self.fs.links.pop('32')
        with self.assertRaisesRegex(cam.CamError,'state_unknown'):
            self.guided()
        self.assertEqual(self.actions,[])

    def test_partition_mapping(self):
        cmd = 'console=tty root=/dev/mmcblk0p5 rw'
        mount = '53 42 179:5 / / rw - ext4 /dev/mmcblk0p5 rw'
        entries={'STARTUP_1':"boot 'root=/dev/mmcblk0p3 rw'",'STARTUP_3':'root=/dev/mmcblk0p5'}
        self.assertEqual(store.active_slot(cmd,mount,entries),'Slot-3')
        for conflicting in ({},dict(entries,STARTUP_2=entries['STARTUP_3']),
                            dict(entries,STARTUP_3='root=/dev/mmcblk0p1'),
                            dict(entries,STARTUP_3='root=/dev/mmcblk0p5 root=/dev/mmcblk0p3')):
            with self.assertRaises(cam.CamError):
                store.active_slot(cmd,mount,conflicting)
        with self.assertRaises(cam.CamError):
            store.active_slot(cmd,mount.replace('p5','p3'),entries)

    def test_reboot_same_slot(self):
        self.slot=store.RunningSlot('Slot-2')
        self.slot.boot='original'
        self.prepare()
        self.slot.boot='rebooted'
        with self.assertRaisesRegex(cam.CamError,'wrong_image'):
            self.call('roll_transfer')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))

    def test_disconnect_pending_resume(self):
        self.prepare()
        rename=self.fs.posix_rename
        def disconnect(src,dst):
            rename(src,dst)
            self.slot='Slot-2'
            raise OSError()
        self.fs.posix_rename=disconnect
        self.assertEqual(self.call('roll_transfer')[0],'review')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(2))
        with self.assertRaises(cam.CamError):
            self.call('roll_resume')
        self.slot='Slot-1'
        self.fs.posix_rename=rename
        self.assertEqual(self.call('roll_resume'),self.version)
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))
        with self.assertRaises(cam.CamError):
            self.call('roll_resume')

    def test_pending_tamper(self):
        self.prepare()
        self.call('roll_transfer')
        marker=next(self.root.glob('Wiederherstellung/*/verified'))
        marker.write_bytes(b'fake')
        from cryptography.fernet import InvalidToken
        with self.assertRaises(InvalidToken):
            self.call('roll_resume')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(2))

    def test_selected_configs(self):
        archive=self.prepare()
        source=self.home/'oscam.user'
        source.write_bytes(b'[account]\nuser=example\npwd=changed-secret\n')
        def use(action,selected):
            return roll.execute(self.home,self.p,action,'fake',self.version,source=self.source,
                                text=self.text,approval=self.approval,scope=self.scope,selected=selected)[0]
        selected=use('roll_configs',[str(source)])
        source.unlink()
        report,self.approval=use('roll_compare',selected)
        self.assertIn(self.config,report)
        self.assertNotIn('changed-secret',report)
        self.assertEqual(use('roll_transfer',selected)[0],'done')
        self.assertEqual(self.fs.items[self.config][1],b'[account]\nuser=example\npwd=changed-secret\n')
        self.assertFalse(any(b'changed-secret' in f.read_bytes() for f in archive.root.rglob('*') if f.is_file()))
        self.restore_preview()
        self.assertEqual(self.call('roll_restore')[0],'done')
        self.assertEqual(self.fs.items[self.config][1],b'synthetic-private-value')

    def test_error_after_rename(self):
        self.prepare()
        self.fs.add(self.config,data=b'old-on-box')
        self.restore_preview()
        rename=self.fs.posix_rename
        def fail(src,dst):
            rename(src,dst)
            self.fs.posix_rename=rename
            raise OSError()
        self.fs.posix_rename=fail
        self.assertEqual(self.call('roll_restore')[0],'roll_partial')
        self.assertEqual(self.fs.items[self.config][1],b'old-on-box')

    def test_recovery_failure(self):
        self.prepare()
        rename=self.fs.posix_rename
        def fail(src,dst):
            rename(src,dst)
            self.fs.posix_rename=Mock(side_effect=OSError())
            raise OSError()
        self.fs.posix_rename=fail
        self.assertEqual(self.call('roll_transfer')[0],'review')
        self.assertFalse(list(self.root.glob('Wiederherstellung/*/restored')))
        self.fs.posix_rename=rename
        self.call('roll_resume')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))

    def test_languages(self):
        from cam_text import TEXT
        self.assertEqual(set(TEXT),{'de','en','it','pl','es','pt','gr','tr'})
        for key in ('roll_configs','roll_resume','roll_transfer','roll_partial','roll_restore','roll_flow',
                    'roll_warning','roll_clear','roll_slot'):
            for language,labels in TEXT.items():
                self.assertTrue(labels[key].strip())
                if language!='en':
                    self.assertNotEqual(labels[key],TEXT['en'][key])

    def test_deny_stop(self):
        self.simulate_service()
        self.prepare()
        result=roll.execute(self.home,self.p,'roll_transfer','dummy',self.version,source=self.source,
                            text=self.text,approval=self.approval,scope=self.scope,
                            service_confirm=lambda *args:False)
        self.assertNotEqual(result[0][0],'done')
        self.assertEqual(self.actions,[])
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))

    def test_different_host(self):
        self.prepare()
        self.client.get_transport.return_value.get_remote_server_key.return_value.fingerprint = 'different'
        with self.assertRaisesRegex(cam.CamError,'key_changed'):
            self.call('roll_transfer')
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))

    def test_scoped_editor(self):
        archive=self.prepare()
        def act(action,**kwargs):
            return cam.operate(self.home,self.p,action,'fake','oscam.user',editor_scope=self.scope,**kwargs)
        raw,_=act('read')
        result,saved=act('write',previous=raw,content='[account]\nuser=synthetic\n')
        history=store.ScopedArchive(self.home,archive,'oscam.user')
        self.assertEqual(len(history.versions()),2)
        self.assertTrue((archive.root/'Konfiguration'/'Original'/'Editor'/saved).exists())
        self.assertTrue((archive.root/'Konfiguration'/'Neu'/'Editor'/(saved[:-4]+'.edited.enc')).exists())
        self.assertFalse((self.home/'cam-backups').exists())
        self.assertEqual(history.load(saved),raw)
        self.assertEqual(act('rollback',version=saved,previous=result)[0],raw)
        self.slot='Slot-3'
        with self.assertRaisesRegex(cam.CamError,'wrong_image'):
            act('write',previous=raw,content='bad')

    def test_all_supported_configurations(self):
        for name in cam.config_names(self.p):
            self.fs.add(self.p.path(name),data=name.encode())
        self.prepare()
        for name in cam.config_names(self.p):
            self.fs.add(self.p.path(name),data=b'changed')
        self.restore_preview()
        self.assertEqual(self.call('roll_restore')[0],'done')
        for name in cam.config_names(self.p):
            self.assertEqual(self.fs.items[self.p.path(name)][1],name.encode())

    def test_running_identical(self):
        self.simulate_service()
        self.prepare()
        self.restore_preview()
        self.assertEqual(self.guided('roll_restore'),'done')
        self.assertEqual(self.actions,[])

    def test_rollback_created_only(self):
        second=self.p.path('oscam.server')
        self.fs.add(second,data=b'saved')
        self.prepare()
        self.fs.remove(second)
        self.fs.add(self.config,data=b'live')
        self.fs.rename=self.fs.posix_rename
        def fail(src,dst):
            raise OSError()
        self.fs.posix_rename=fail
        self.restore_preview()
        self.assertEqual(self.call('roll_restore')[0],'roll_partial')
        self.assertNotIn(second,self.fs.items)
        self.assertEqual(self.fs.items[self.config][1],b'live')

    def test_slot_detection_with_boot(self):
        # Exercise the actual command parsing, separate from the SFTP model.
        from pathlib import Path
        import runpy
        detect=runpy.run_path(str(Path(store.__file__)))['detect']
        probe={'cat /sys/firmware/devicetree/base/serial-number':'',
               'cat /proc/cmdline':'rootsubdir=/linuxrootfs3 root=/dev/mmcblk0p3',
               'cat /proc/self/mountinfo':'25 15 179:3 /linuxrootfs3 / rw - ext4 /dev/mmcblk0p3 rw',
               'cat /proc/sys/kernel/random/boot_id':'00000000-0000-0000-0000-000000000001'}
        with patch.object(cam,'run_fixed',side_effect=lambda c,k:(0,probe[k])):
            slot=detect(self.client)
            self.assertEqual(slot,'Slot-3')
            probe['cat /proc/sys/kernel/random/boot_id']='00000000-0000-0000-0000-000000000002'
            self.assertNotEqual(slot.boot,detect(self.client).boot)

    def test_native_panel_review(self):
        import cam_dialog
        from PyQt6.QtWidgets import QApplication,QWidget
        from PyQt6.QtTest import QTest
        from cam_text import TEXT
        app=QApplication.instance() or QApplication([])
        self.simulate_service()
        owner=QWidget()
        owner.store=cam.core.Store(self.home)
        owner.store.rows[self.p.name]=[self.p.host,80,False]
        def approve(widget,title,detail):
            self.reviews.append(title)
            return True
        self.reviews=[]
        with patch.object(cam,'credential',return_value='dummy'),patch('cam_dialog.ask',side_effect=approve),patch('cam_rollout_dialog.ask',return_value=True):
            for lang in TEXT:
                owner.LANG=lang
                dialog=cam_dialog.CamDialog(owner,self.p)
                panel=dialog.rollout
                self.assertEqual(panel.buttons['roll_resume'].text(),TEXT[lang]['roll_resume'])
                self.assertFalse(panel.buttons['roll_transfer'].isEnabled())
                if lang=='de':
                    dialog.show()
                    def run(key):
                        panel.buttons[key].click()
                        for _ in range(500):
                            if dialog.job is None:
                                break
                            QTest.qWait(5)
                        self.assertIsNone(dialog.job)
                        self.assertIn(dialog.t['done'],dialog.result.text())
                    run('roll_fetch')
                    source=self.home/'oscam.user'
                    source.write_bytes(b'[account]\nuser=example\npwd=changed-via-panel\n')
                    with patch('cam_rollout_dialog.QFileDialog.getOpenFileNames',return_value=([str(source)],'')):
                        run('roll_configs')
                    run('roll_compare')
                    self.assertNotIn('changed-via-panel',panel.report.toPlainText())
                    run('roll_transfer')
                    self.assertEqual(self.fs.items[self.config][1],source.read_bytes())
                    self.assertEqual(self.reviews,[dialog.t['stop'],dialog.t['start']])
                dialog.reject()
                dialog.deleteLater()
                app.processEvents()

    def test_short_lived_service(self):
        self.simulate_service()
        self.prepare()
        def crash(_):
            if self.actions==['stop','start']:
                self.fs.links.pop('32',None)
        self.pause.side_effect=crash
        self.assertEqual(self.guided(),'roll_partial')
        self.assertEqual(self.actions,['stop','start','start'])
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))
        self.assertEqual(self.fs.links['32'],self.p.binary)

    def test_missing_storage_permissions(self):
        with patch.object(store,'private_dir',side_effect=PermissionError()) as denied:
            with self.assertRaises(PermissionError):
                self.call('roll_fetch')
        denied.assert_called_once_with(store.storage_path(self.app)/'CAM-Verwaltung')
        self.assertFalse(list(store.storage_path(self.app).rglob('*')))

    def test_snapshot_collision(self):
        vault=self.prepare()
        before=vault.load(self.version)
        with patch.object(store,'new_id',return_value=self.version):
            with self.assertRaises(FileExistsError):
                self.call('roll_fetch')
        self.assertEqual(vault.load(self.version),before)

    def test_long_path(self):
        longroot=self.app/('nested-'+'x'*96)/('y'*96)
        store.storage_path(longroot).mkdir(parents=True)
        with patch.object(store,'APP_PATHS',SimpleNamespace(install_dir=longroot)):
            vault=self.prepare()
            self.assertTrue(len(str(vault.root))>260)
            self.assertEqual(vault.load(self.version)[2]['oscam.user'],b'synthetic-private-value')

    def test_incomplete_snapshots_hidden(self):
        archive=self.prepare()
        other=self.call('roll_fetch')[0]
        token=archive.root/'Konfiguration'/'Original'/other/'oscam.user.enc'
        token.write_bytes(b'bad')
        self.assertEqual(archive.versions(),[self.version])
        token.unlink()
        self.assertEqual(archive.versions(),[self.version])

    def test_interrupted_legacy(self):
        import cam_legacy
        archive=self.prepare()
        legacy=roll.workspace(self.home,self.p)
        version=roll.archive(legacy,self.p,'trusted',*roll.capture(self.fs,self.p))
        reviewed=cam_legacy.inventory(self.home,archive)
        # A timestamp failure must leave neither a published file nor a temp file.
        with patch('platform_services._set_open_mtime',side_effect=OSError('mtime failure')):
            with self.assertRaisesRegex(OSError,'mtime failure'):
                cam_legacy.import_reviewed(self.home,archive,reviewed)
        self.assertFalse(any(p.is_file() for p in (archive.root/'Altbestand').rglob('*')))
        write=cam_legacy._write
        def interrupt(path,data,*,mtime_ns):
            if path.name=='script':
                raise OSError('interrupted script import')
            write(path,data,mtime_ns=mtime_ns)
        with patch.object(cam_legacy,'_write',interrupt), self.assertRaisesRegex(OSError,'interrupted script import'):
            cam_legacy.import_reviewed(self.home,archive,reviewed)
        with patch.object(cam_legacy,'_write',wraps=write) as writes:
            self.assertEqual(cam_legacy.import_reviewed(self.home,archive,reviewed),3)
            self.assertEqual(writes.call_count,2)
        (legacy/'backups'/version/'script').unlink()
        with self.assertRaises(FileNotFoundError):
            cam_legacy.inventory(self.home,archive)
        self.assertEqual(len(list((archive.root/'Altbestand').rglob('script'))),1)

    def test_uncertain_report(self):
        from cam_rollout_dialog import result_report
        from cam_text import TEXT
        for labels in TEXT.values():
            report=result_report(labels,self.p,'sample','review',{'oscam.user':'?'})
            self.assertIn('oscam.user',report)
            self.assertIn(self.p.directory,report)
            self.assertNotIn('SHA256',report)

    def test_device_bound_rename(self):
        from dataclasses import replace
        self.slot=store.RunningSlot('Slot-1')
        self.slot.device='a'*64
        archive=self.prepare()
        changed=replace(self.p,name='Another Box',host='192.168.10.32')
        self.assertEqual(store.connected(changed,self.client).load(self.version),archive.load(self.version))
        self.slot.device='b'*64
        with self.assertRaisesRegex(cam.CamError,'wrong_image'):
            archive.verify_receiver(self.client)
        self.assertNotEqual(store.connected(changed,self.client).root,archive.root)

    def test_ubi_evidence(self):
        args='root=ubi0:rootfs ubi.mtd=rootfs'
        mounts='24 1 0:27 / / rw - ubifs ubi0:rootfs rw'
        data={'cat /proc/mtd':'dev: size erasesize name\nmtd0: 1000 0010 "kernel"\nmtd1: 2000 0010 "rootfs"',
              'cat /sys/class/ubi/ubi0/mtd_num':'1',
              'cat /sys/class/ubi/ubi0/volumes_count':'1',
              'cat /sys/class/ubi/ubi0_0/name':'rootfs'}
        with patch.object(cam,'run_fixed',side_effect=lambda c,k:(0,data[k])):
            self.assertEqual(store.single_ubi(self.client,args,mounts,{}),'Single-UBI')
            for arg,entries in ((args,{'STARTUP_1':'x'}),(args+' slot=2',{}),(args+' root=xyz',{})):
                with self.assertRaises(cam.CamError):
                    store.single_ubi(self.client,arg,mounts,entries)
            data['cat /sys/class/ubi/ubi0/volumes_count']='2'
            with self.assertRaises(cam.CamError):
                store.single_ubi(self.client,args,mounts,{})

    def test_unassigned_editor(self):
        old=cam.Archive(self.home,self.p,'oscam.user',self.key)
        name=old.save(b'original')
        editor=store.unassigned_editor(self.home,self.p,'oscam.user')
        self.assertIn('Unassigned',editor.home.parts)
        self.assertEqual(editor.load(name),b'original')
        saved=editor.save_pair(b'new-original',b'new-edited')
        self.assertEqual(editor.load(saved),b'new-original')
        self.assertEqual(editor.load(saved[:-4]+'.edited.enc'),b'new-edited')
        self.assertEqual(old.versions(),[name])
        self.assertFalse(any(b'new-edited' in path.read_bytes() for path in store.storage_path(self.app).rglob('*.enc')))

    def test_service_progress(self):
        self.simulate_service()
        self.prepare()
        events=[]
        result=roll.execute(self.home,self.p,'roll_transfer','fake',self.version,source=self.source,
                            text=self.text,approval=self.approval,scope=self.scope,
                            progress=events.append,service_confirm=lambda *a:True)
        self.assertEqual(result[0][0],'done')
        from cam_text import TEXT
        self.assertEqual(events[0],TEXT['en']['stop'])
        self.assertEqual(events[-1],TEXT['en']['running'])

    def test_script_only(self):
        self.version,_,self.root,self.scope,_=self.call('roll_fetch')
        self.source=''
        _,self.approval=self.call('roll_compare')
        with patch.object(self.fs,'posix_rename',wraps=self.fs.posix_rename) as rename:
            self.assertEqual(self.call('roll_transfer')[0],'done')
        self.assertEqual([a.args[1] for a in rename.call_args_list],[self.p.service])
        self.assertEqual(self.fs.items[self.p.service][1],self.text.encode())
        self.assertEqual(self.fs.items[self.p.binary][1],executable(1))
