import io,stat,tempfile,unittest
from types import SimpleNamespace as NS
from contextlib import nullcontext
from pathlib import Path,PurePosixPath as P
from dataclasses import replace
from unittest.mock import patch,MagicMock
import cam_access as c
import cam_inventory as inv


class Tree:
    def get_channel(self):return MagicMock()
    def __init__(self):
        self.items={}
        self.links={'1':'/sbin/init'}
        self.args={}
        self.add('/',stat.S_IFDIR|0o755)
    def add(self,path,mode=stat.S_IFREG|0o755,data=b''):
        for d in P(path).parents:
            self.items.setdefault(str(d),(stat.S_IFDIR|0o755,b''))
        self.items[path]=(mode,data)
    def lstat(self,path):
        if path not in self.items:raise FileNotFoundError()
        mode,data=self.items[path]
        return NS(st_mode=mode,st_uid=0,st_size=len(data),filename=P(path).name)
    def listdir_attr(self,path):
        self.lstat(path)
        return [self.lstat(p) for p in self.items if p!=path and str(P(p).parent)==path]
    def listdir(self,path):
        assert path=='/proc'
        return list(self.links)
    def readlink(self,path):
        return self.links[path.split('/')[2]]
    def open(self,path,mode):
        assert mode=='rb'
        if path.endswith('/cmdline'):return io.BytesIO(self.args.get(path.split('/')[2],b''))
        self.lstat(path)
        return io.BytesIO(self.items[path][1])


class Inventory(unittest.TestCase):
    def setUp(self):
        self.fs=Tree()
        self.client=MagicMock()
        self.client.open_sftp.side_effect=lambda:nullcontext(self.fs)
        self.binary='/volume/apps/oscam-test'
        self.script='/volume/units/softcam.oscam-test'
        self.fs.add(self.binary)
        self.fs.add('/volume/apps/ncambone')
        self.fs.add('/volume/config/oscam-test/oscam.conf',stat.S_IFREG|0o600)
        self.fs.add(self.script,data=b'DAEMON=/volume/apps/$CAM\nstart) $DAEMON --config-dir /volume/config/${CAM};;\nstop) killall $CAM;;')
        self.fs.links['99']=self.binary
    def test_dynamic_paths_and_no_control(self):
        _,rows=inv.inventory(self.client,'/volume/units')
        self.assertIn((self.script,self.binary,'running',('/volume/config/oscam-test',),False),rows)
        self.assertIn(('', '/volume/apps/ncambone','stopped',(),False),rows)
        p=c.Profile('Box','192.168.10.31','root',manager='init.d',service=self.script,binary=self.binary)
        for action in ('start','stop','restart'):
            with self.assertRaises(c.CamError):c.control(self.client,p,action)
        self.client.exec_command.assert_not_called()
    def test_ambiguous_configs_and_redirects(self):
        self.fs.add('/alt/settings/oscam.conf',stat.S_IFREG|0o600)
        self.fs.args['99']=b'oscam\0-c\0/alt/settings\0'
        rows=inv.inventory(self.client,'/volume/units')[1]
        self.assertEqual(len(rows[0][3]),2)
        self.fs.add('/alt/settings',stat.S_IFLNK|0o777)
        self.assertEqual(inv.inventory(self.client,'/volume/units')[1][0][3],('/volume/config/oscam-test',))
        with self.assertRaises(c.CamError):inv.browse(self.client,'/alt/settings','binary')
        with self.assertRaises(c.CamError):inv.browse(self.client,'/volume/../alt','binary')
    def test_custom_layout_and_known_script(self):
        self.fs.add(self.script,data=b'start) exec /volume/apps/oscam-test -c /volume/config/oscam-test/;; stop) exit;;')
        rows=inv.inventory(self.client,'/volume/units')[1]
        self.assertTrue(rows[0][4])
        self.assertEqual(rows[0][3],('/volume/config/oscam-test',))
        self.assertIn(('file',self.binary),inv.browse(self.client,'/volume/apps','binary'))
        self.assertIn(('file',self.script),inv.browse(self.client,'/volume/units','service'))
        self.assertFalse(inv.browse(self.client,'/volume/apps','directory'))
    def test_profile_isolation(self):
        with tempfile.TemporaryDirectory() as d:
            home=Path(d)
            a=c.load_profile(home,'Box · SlotA','192.168.10.31')
            self.assertFalse(a.binary or a.directory)
            a=replace(a,binary=self.binary,directory='/volume/config/oscam-test',service=self.script,manager='init.d',search_dir='/volume/units')
            b=replace(a,name='Box · SlotB',binary='/alt/ncam',directory='/etc/demo',service='/alt/init/cam',search_dir='/alt/init')
            for p in (a,b):c.save_profile(home,p)
            for p in (a,b):self.assertEqual(c.load_profile(home,p.name,p.host),p)
    def test_no_shell_expansion(self):
        for arg in ('$(id)','/a/../b','/a;reboot','/a/$HOME','/x|sh'):
            self.assertFalse(list(inv.config_args(['-c',arg])))
        self.fs.add(self.script,data=b'DAEMON=$(false)\n')
        rows=inv.inventory(self.client,'/volume/units')[1]
        self.assertFalse(any(row[0] for row in rows))
