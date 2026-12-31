"""Network-free multiboot and credential isolation tests."""
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch, MagicMock, Mock
from types import SimpleNamespace
import tempfile,unittest,os,io,stat,secrets
import cam_access as cam
import receiver_tools as core
import receiver_host_keys as keys
import webif_style_transfer as tr
from cam_text import TEXT


class MemoryVault:
    def __init__(self):
        self.items={}
    def put(self,key,value):
        self.items[key]=value
    def get(self,key):
        return self.items.get(key)
    def delete(self,key):
        self.items.pop(key,None)


class Images(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.v=MemoryVault()
        store=patch.object(tr,'Vault',return_value=self.v)
        store.start()
        self.addCleanup(store.stop)
        self.a=cam.Profile(core.image_name('Box','Open A'),'192.168.10.31','user',service='oscam')
        self.b=replace(self.a,name=core.image_name('Box','Open B'),ssh_port=2222,
                       port=2121,protocol='FTPS',binary='/usr/bin/ncam',service='ncam',directory='/etc/ncam')
        self.fake=secrets.token_urlsafe(24)

    def test_roundtrip(self):
        profiles=(self.a,self.b)
        url=core.endpoint(self.a.host,443)
        rows={p.name:[p.host,443,True] for p in profiles}
        core.Store(self.root).replace(rows)
        for i,p in enumerate(profiles):
            cam.save_profile(self.root,p)
            core.vault(url,'save',p.username,self.fake+str(i),profile=p.name)
        self.assertEqual(core.Store(self.root).rows,rows)
        for i,p in enumerate(profiles):
            self.assertEqual(cam.load_profile(self.root,p.name,p.host),p)
            self.assertTrue(core.vault(url,'load',profile=p.name)[1]==self.fake+str(i))
        cam.save_profile(self.root,replace(self.b,ssh_port=2201))
        self.assertEqual(cam.load_profile(self.root,self.a.name,self.a.host),self.a)
        self.assertFalse(any(self.fake.encode() in p.read_bytes() for p in self.root.iterdir() if p.is_file()))
        self.assertNotIn(self.fake,str(core.summary('login failed '+self.fake)))

    def test_scoped_login(self):
        for proto in ('SSH','FTP','FTPS','SFTP'):
            k=cam.credential_id(self.a.name,self.a.host,proto,22,'user')
            cam.credential('store',k,self.fake+proto)
        self.assertEqual(len(self.v.items),4)
        for p,port,user in ((self.a,23,'user'),(self.b,22,'user'),(self.a,22,'other')):
            with self.assertRaisesRegex(cam.CamError,'missing'):
                cam.credential('load',cam.credential_id(p.name,p.host,'SSH',port,user))
        with patch.object(tr,'Vault',side_effect=RuntimeError(self.fake)):
            with self.assertRaisesRegex(cam.CamError,'^keyring$'):
                cam.credential('store',k,self.fake)
        self.assertFalse(list(self.root.iterdir()))

    def test_pins(self):
        import paramiko
        host=self.a.host
        a,b=Mock(),Mock()
        a.asbytes.return_value=b'one'
        b.asbytes.return_value=b'two'
        for p,key in ((self.a,a),(self.b,b)):
            with paramiko.SSHClient() as client:
                with self.assertRaises(keys.ImageKeyRequired):
                    keys.configure_image(client,host,22,paramiko,p.name)
                self.v.put(keys.image_id(p.name,host,22),keys.UnknownHost(host,key).fingerprint)
                keys.configure_image(client,host,22,paramiko,p.name)
                client._policy.missing_host_key(client,host,key)
                for target,wrong in ((host,b if key is a else a),('other',key)):
                    with self.assertRaises(keys.ImageKeyMismatch):
                        client._policy.missing_host_key(client,target,wrong)
                with self.assertRaises(keys.ImageKeyRequired):
                    keys.configure_image(client,host,2222,paramiko,p.name)
        with patch.object(paramiko.SSHClient,'connect') as connect:
            with self.assertRaises(keys.ImageKeyRequired):
                cam.probe(replace(self.a,port=2222),'test_files',self.fake)
            with self.assertRaises(keys.ImageKeyRequired):
                cam.probe(self.b,'test_ssh',self.fake)
            connect.assert_not_called()

    def test_ftp_ftps(self):
        for proto,cls in [('FTP','FTP'),('FTPS','FTP_TLS')]:
            p=replace(self.b,protocol=proto)
            with patch.object(tr,cls) as create:
                client=create.return_value
                client.mlsd.return_value=[('ncam.conf',{'type':'file'})]
                client.retrbinary.side_effect=lambda _,receive:receive(b'original')
                client.sendcmd.return_value='unix.mode=0600;'
                with tr.receiver_files(p.receiver(),self.fake) as files:
                    self.assertEqual(files.read('/etc/ncam/ncam.conf'),b'original')
                    files.write('/etc/ncam/ncam.conf','/etc/ncam/new.tmp',b'new',True)
                self.assertEqual(client.login.call_count,1)
                self.assertEqual(client.prot_p.call_count,int(proto=='FTPS'))
                client.rename.assert_called_once_with('/etc/ncam/new.tmp','/etc/ncam/ncam.conf')
                client.close.assert_called_once()

    def test_sftp(self):
        import paramiko
        p=self.a
        self.v.put(keys.image_id(p.name,p.host,p.port),keys.UnknownHost(p.host,SimpleNamespace(asbytes=lambda:b'one')).fingerprint)
        remote=MagicMock()
        remote.lstat.return_value=SimpleNamespace(st_mode=stat.S_IFREG|0o600,st_size=4)
        remote.open.return_value.__enter__.return_value.read.return_value=b'test'
        with patch.object(paramiko.SSHClient,'connect'),patch.object(paramiko.SSHClient,'open_sftp') as session:
            session.return_value.__enter__.return_value=remote
            with tr.receiver_files(p.receiver(),self.fake) as files:
                self.assertEqual(files.read('/oscam.conf'),b'test')
                files.write('/oscam.conf','/new.tmp',b'new',True)
            remote.chmod.assert_called_once_with('/new.tmp',0o600)
            remote.posix_rename.assert_called_once_with('/new.tmp','/oscam.conf')

    def test_languages(self):
        self.assertEqual(len(TEXT),8)
        for labels in TEXT.values():
            for name in ('add_image','image_name','image_key','image_hint','image_exists','store','load','forget'):
                self.assertTrue(labels[name])


class ReceiverHandoff(unittest.TestCase):
    def test_scoped_login_failure(self):
        import receiver_dialog as ui
        url = core.endpoint('192.168.10.31', 443)
        vault = MemoryVault()
        dialog = Mock()
        dialog.address.return_value = ['192.168.10.31', 443, True]
        dialog.store.rows = dict.fromkeys(('A', 'B'), dialog.address())
        dialog.t = TEXT['de']
        dialog.profile.currentText.return_value = 'B'
        with patch.object(tr, 'Vault', return_value=vault), patch.object(ui, 'ask', return_value=True) as ask:
            core.vault(url, 'save', 'old', 'legacy')
            for name in ('A', 'B'):
                core.vault(url, 'save', name, 'test-' + name, profile=name)
            ui.ReceiverDialog.login(dialog, 'load')
            dialog.password.setText.assert_called_once_with('test-B')
            dialog.password.reset_mock()
            for error in (OSError(), None):
                with patch.object(vault, 'get', side_effect=error, return_value='{') as get:
                    ui.ReceiverDialog.login(dialog, 'load')
                    self.assertEqual(get.call_count, 1)
                    dialog.password.setText.assert_not_called()
                    ask.assert_not_called()
            core.vault(url, 'forget', profile='B')
            ui.ReceiverDialog.login(dialog, 'load')
            ask.assert_called_once()
            dialog.password.setText.assert_called_once_with('legacy')
            self.assertEqual(dialog.clear_login.call_count, 4)

    def test_slot_tab_and_port(self):
        import receiver_dialog as ui
        d = Mock(active_name=None, active_address=None)
        d.store.home = Path(__file__).parent
        d.store.rows = dict.fromkeys(('A', 'B'), ['192.168.10.31', 443, True])
        d.tabs.count.return_value = 4
        with patch.object(ui, 'read_state', side_effect=[
                dict(tab=2, port=9001), dict(tab=1, port=9002), dict(tab=2, port=9001), dict(tab=99)]), \
                patch.object(core, 'vault', side_effect=core.MissingLogin):
            for name, tab, port in [('A', 2, 9001), ('B', 1, 9002), ('A', 2, 9001), ('B', 0, 8888)]:
                d.profile.itemText.return_value = d.profile.currentText.return_value = name
                ui.ReceiverDialog.select(d, 0)
                d.tabs.setCurrentIndex.assert_called_with(tab)
                d.localport.setValue.assert_called_with(port)
