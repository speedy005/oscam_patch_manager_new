"""Private installation-bound CAM sets and guarded recovery of the verified pair."""
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
import json
import shutil
import stat
import re
import secrets

import cam_access as cam
from cam_access import check, core
from cam_rollout import LIMITS, VERSION, binding
from platform_services import atomic_write_bytes
from paths import APP_PATHS
from cam_permissions import storage_path, private_dir, create_private


def _root(cmdline,mountinfo):
    roots = [r.split() for r in mountinfo.splitlines() if len(r.split()) >= 7 and r.split()[4] == '/']
    check(len(roots)==1 and '-' in roots[0][6:], 'state_unknown')
    fields = roots[0]
    split = fields.index('-',6)
    check(len(fields) >= split+4, 'state_unknown')
    devices = [v[5:] for v in cmdline.split() if v.startswith('root=')]
    check(len(devices)<=1,'state_unknown')
    source = fields[split+2]
    if devices and source.startswith('/dev/') and source != '/dev/root' and devices[0].startswith('/dev/'):
        check(devices[0]==source,'wrong_image')
    return fields[3],source,devices


def active_slot(cmdline, mountinfo, entries=None):
    """Match the running root only. STARTUP without a slot suffix is never evidence."""
    root,source,devices = _root(cmdline,mountinfo)
    args = [v.partition('=')[2] for v in cmdline.split() if v.startswith('rootsubdir=')]
    if args:
        check(len(args)==1,'state_unknown')
        match = re.fullmatch(r'/?((?:linuxrootfs|rootfs)([1-9][0-9]{0,2}))/?',args[0])
        check(match and root == '/' + match[1], 'state_unknown')
        return 'Slot-' + match[2]
    check(root=='/' and devices==[source] and entries and
          re.fullmatch(r'/dev/(?:mmcblk[0-9]+p|sd[a-z]|nvme[0-9]+n[0-9]+p)[1-9][0-9]*',source),
          'state_unknown')
    matches=set()
    for name,line in entries.items():
        slot = re.fullmatch(r'STARTUP_([1-9][0-9]{0,2})(?:_MODE_[0-9]+)?',name)
        check(slot and 'rootsubdir=' not in line,'state_unknown')
        roots = re.findall(r"""(?:^|[\s'"])root=([^\s'"]+)""",line)
        check(len(roots)==1 and roots[0].startswith('/dev/'),'state_unknown')
        if roots[0]==source:
            matches.add(slot[1])
    check(len(matches)==1,'state_unknown')
    return 'Slot-'+matches.pop()


def partition_entries(client):
    entries = {}
    with cam.service_files(client) as fs:
        root=fs.lstat('/boot')
        check(stat.S_ISDIR(root.st_mode) and root.st_uid==0 and not root.st_mode & 0o022,'state_unknown')
        for name in fs.listdir('/boot'):
            if not re.match(r'^STARTUP_[0-9]',name):
                continue
            check(len(entries)<128 and re.fullmatch(r'STARTUP_[1-9][0-9]{0,2}(?:_MODE_[0-9]+)?',name),
                  'state_unknown')
            path='/boot/'+name
            info=fs.lstat(path)
            check(stat.S_ISREG(info.st_mode) and info.st_uid==0 and not info.st_mode & 0o022
                  and 0<info.st_size<=4096,'state_unknown')
            with fs.open(path,'rb') as f:
                data=f.read(4097)
            check(len(data)==info.st_size,'conflict')
            entries[name]=data.decode('ascii')
    return entries


class RunningSlot(str):
    """Transient boot identity must never become part of a persistent backup path."""


def single_ubi(client,cmdline,mounts,entries):
    """Recognize only a dedicated internal flash with one kernel and one root volume."""
    root,source,devices=_root(cmdline,mounts)
    check(root=='/' and not entries and devices==[source] and source=='ubi0:rootfs'
          and [v for v in cmdline.split() if v.startswith('ubi.mtd=')]==['ubi.mtd=rootfs']
          and not any(re.match(r'(?i)(?:slot|bootpart|multiboot|rootsubdir|rootflags|androidboot.slot)',v)
                      for v in cmdline.split()),'state_unknown')
    def read(command):
        code,text=cam.run_fixed(client,command)
        check(code==0,'state_unknown')
        return text.strip()
    lines=read('cat /proc/mtd').splitlines()
    check(lines and lines[0].startswith('dev:'),'state_unknown')
    parts={}
    for line in lines[1:]:
        item=re.fullmatch(r'mtd([0-9]+): [0-9a-f]+ [0-9a-f]+ "([a-z0-9_-]+)"',line)
        check(item and item[2] not in parts and item[1] not in parts.values(),'state_unknown')
        parts[item[2]]=item[1]
    check({'kernel','rootfs'} <= parts.keys() <= {'boot','bootloader','kernel','rootfs','env','config'}
          and read('cat /sys/class/ubi/ubi0/mtd_num')==parts['rootfs']
          and read('cat /sys/class/ubi/ubi0/volumes_count')=='1'
          and read('cat /sys/class/ubi/ubi0_0/name')=='rootfs','state_unknown')
    return 'Single-UBI'


def detect(client):
    code, cmdline = cam.run_fixed(client, 'cat /proc/cmdline')
    check(code == 0, 'state_unknown')
    code, mounts = cam.run_fixed(client, 'cat /proc/self/mountinfo')
    check(code == 0, 'state_unknown')
    entries = None if 'rootsubdir=' in cmdline else partition_entries(client)
    try:
        if 'root=ubi0:rootfs' in cmdline.split():
            slot = RunningSlot(single_ubi(client,cmdline,mounts,entries))
        else:
            slot = RunningSlot(active_slot(cmdline,mounts,entries))
    except cam.CamError as exc:
        if str(exc)=='state_unknown':
            raise cam.CamError('roll_slot') from None
        raise
    code, boot = cam.run_fixed(client,'cat /proc/sys/kernel/random/boot_id')
    check(code==0 and re.fullmatch('[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}',boot.strip()),
          'state_unknown')
    slot.boot = core.digest(encode_identity(boot.strip(), _root(cmdline,mounts)))
    # A stable hardware ID plus the pinned SSH host key survives a DHCP/profile change.
    # Do not use a model name, a MAC address or a potentially cloned machine-id.
    code,serial=cam.run_fixed(client,'cat /sys/firmware/devicetree/base/serial-number')
    serial=serial.rstrip('\x00\n')
    if code==0 and re.fullmatch('[a-fA-F0-9]{12,64}',serial) and len(set(serial.lower()))>=4:
        slot.device=core.digest(serial.lower().encode())
    return slot


def encode_identity(boot,root):
    return json.dumps([boot,root],sort_keys=True).encode()


def _tree(folder, *names):
    check(folder.is_absolute() and '..' not in folder.parts,'archive_error')
    folder=storage_path(folder)
    for parent in reversed(folder.parents):
        core.regular(parent,True)
    core.regular(folder, True)
    for name in names:
        check(name not in ('', '.', '..') and not re.search(r'[\\/:]', name), 'archive_error')
        try:
            folder = private_dir(folder / name)
        except (OSError,ValueError) as exc:
            if isinstance(exc,PermissionError):
                raise
            raise cam.CamError('archive_error') from exc
    return folder


def _tag(label, identity):
    # Fixed prefix avoids reserved Windows device names even for CON or AUX.
    label = re.sub(r'[^a-zA-Z0-9_-]+', '_', label).strip('_')[:20]
    return label + '-' + core.digest(json.dumps(identity).encode())[:16]


def _write(path, data, *, mtime_ns=None):
    atomic_write_bytes(path, data, overwrite=False, mtime_ns=mtime_ns)
    check(core.bounded(path, len(data)) == data, 'archive_error')


def new_id():
    return datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-') + secrets.token_hex(8)


class Store:
    def __init__(self, p, host_key, slot, *, vault=None):
        check(host_key and re.fullmatch('(?:Single-UBI|Slot-[1-9][0-9]{0,2})', slot), 'state_unknown')
        self.p = p
        self.vault = vault
        self.boot = getattr(slot,'boot',None)
        profile=binding(p)
        base = p.name.split(core.IMAGE_SEPARATOR, 1)[0]
        device=getattr(slot,'device',None)
        if device:
            check(re.fullmatch('[0-9a-f]{64}',device),'wrong_image')
            profile[0]=device
            base='Box-'+device[:10]
        self.scope = dict(profile=profile, host_key=host_key, slot=str(slot))
        self.parts = ('CAM-Verwaltung', 'RX-' + _tag(base, [base, host_key]), slot,
                      _tag(PurePosixPath(p.binary).name, self.scope))
        self.root = self.directory()
        for parts in [('Original',), ('Neu',), ('Arbeitskopien',), ('Wiederherstellung',),
                      ('Startskripte','Original'), ('Startskripte','Neu'),
                      ('Konfiguration','Original'), ('Konfiguration','Neu')]:
            self.directory(*parts)

    def directory(self, *parts):
        return _tree(APP_PATHS.install_dir, *self.parts, *parts)

    def cipher(self):
        # Never silently replace a lost key. Initial enrolment is a separate action.
        from cryptography.fernet import Fernet
        try:
            vault = self.vault or cam.transfer.Vault()
            return Fernet(vault.get('cam-backup-v1').encode('ascii'))
        except Exception:
            raise cam.CamError('keyring') from None

    def _header(self, version, name, kind):
        self.p.path(name)
        return json.dumps([self.scope, version, name, kind], sort_keys=True).encode() + b'\n'

    def save(self, meta, pair, configs, state, config_meta):
        check(state in ('running','stopped') and set(pair) == set(meta) == set(LIMITS), 'state_unknown')
        check(set(configs) <= set(cam.config_names(self.p)), 'cam_file')
        check(set(config_meta) == set(configs),'conflict')
        needed = sum(map(len, pair.values())) + 2 * sum(map(len, configs.values())) + (2 << 20)
        check(shutil.disk_usage(self.root).free >= needed, 'archive_error')
        cipher = self.cipher()
        version = new_id()
        parent = self.directory('Original') / version
        create_private(parent)
        files = self.directory('Original', version, 'CAM')
        scripts = self.directory('Startskripte', 'Original', version)
        encrypted = self.directory('Konfiguration', 'Original', version)
        record = dict(self.scope, version=version, state=state, files=meta, configs={}, config_meta=config_meta)
        for key, folder in [('cam',files), ('script',scripts)]:
            data = pair[key]
            check(0 < len(data) <= LIMITS[key] and core.digest(data) == meta[key]['sha256'], 'conflict')
            _write(folder / key, data)
        for name, data in configs.items():
            cam.text(data)
            header = self._header(version, name, 'Original')
            token = cipher.encrypt(header + data)
            _write(encrypted / (name + '.enc'), token)
            check(cipher.decrypt(core.bounded(encrypted / (name + '.enc'), 2*cam.LIMIT)) == header + data,
                  'archive_error')
            record['configs'][name] = core.digest(token)
        # Bind the full inventory, including empty sets, to the vault key.
        payload = json.dumps(record, sort_keys=True).encode()
        _write(parent / 'manifest.enc', cipher.encrypt(payload))
        _write(parent / 'manifest.json', payload)
        check(self.load(version) == (record, pair, configs), 'archive_error')
        return version

    def load(self, version):
        check(VERSION.fullmatch(version), 'archive_error')
        cipher = self.cipher()
        parent = self.directory('Original') / version
        core.regular(parent, True)
        raw = core.bounded(parent / 'manifest.json')
        check(cipher.decrypt(core.bounded(parent / 'manifest.enc')) == raw, 'archive_error')
        record = json.loads(raw)
        check(record['version'] == version and all(record[k] == v for k,v in self.scope.items()), 'archive_error')
        pair = {}
        for key, parts in [('cam',('Original',version,'CAM')), ('script',('Startskripte','Original',version))]:
            folder = self.directory(*parts)
            pair[key] = core.bounded(folder / key, LIMITS[key])
            check(core.digest(pair[key]) == record['files'][key]['sha256'], 'archive_error')
        configs = {}
        folder = self.directory('Konfiguration','Original',version)
        for name, digest in record['configs'].items():
            header = self._header(version, name, 'Original')
            token = core.bounded(folder / (name + '.enc'), 2*cam.LIMIT)
            check(core.digest(token) == digest, 'archive_error')
            plain = cipher.decrypt(token)
            check(plain.startswith(header), 'archive_error')
            configs[name] = plain[len(header):]
            cam.text(configs[name])
        return record, pair, configs

    def select(self, source):
        from cam_rollout import elf
        from paths import checked_patch_path
        source = checked_patch_path(Path(source))
        data = core.bounded(source,LIMITS['cam'])
        elf(data)
        target = self.directory('Neu',new_id(),'CAM') / 'cam'
        _write(target,data)
        return str(target)

    def select_configs(self, paths):
        from paths import checked_patch_path
        version=new_id()
        check(0 < len(paths) <= len(cam.config_names(self.p)), 'cam_file')
        chosen={}
        for value in paths:
            path=checked_patch_path(Path(value))
            name=path.name
            self.p.path(name)
            check(name not in chosen, 'conflict')
            raw=core.bounded(path,cam.LIMIT)
            check(cam.text(raw).strip(), 'format')
            chosen[name]=raw
        self.save_inputs(version,chosen)
        return version, sorted(chosen)

    def save_inputs(self, version, configs):
        for name, data in configs.items():
            cam.text(data)
            header = self._header(version, name, 'Neu')
            _write(self.directory('Konfiguration','Neu',version) / (name+'.enc'),
                   self.cipher().encrypt(header + data))
        if configs:
            check(self.inputs((version,sorted(configs))) == configs, 'archive_error')

    def inputs(self, selected):
        if not selected:
            return {}
        version,names=selected
        check(VERSION.fullmatch(version),'archive_error')
        data={}
        for name in names:
            header=self._header(version,name,'Neu')
            path=self.directory('Konfiguration','Neu',version)/(name+'.enc')
            raw=self.cipher().decrypt(core.bounded(path,2*cam.LIMIT))
            check(raw.startswith(header),'archive_error')
            data[name]=raw[len(header):]
            cam.text(data[name])
        return data

    def stage(self, source, script, configs):
        """Keep selected inputs immutable and outside the original snapshot."""
        from paths import checked_patch_path
        source = checked_patch_path(Path(source))
        selected = source.parent.parent.name
        version = new_id()
        pair = {'cam': core.bounded(source, LIMITS['cam']), 'script': script}
        check(0 < len(script) <= LIMITS['script'], 'roll_script')
        if (VERSION.fullmatch(selected) and source == self.root/'Neu'/selected/'CAM'/'cam'
                and not (self.root/'Startskripte'/'Neu'/selected).exists()):
            version = selected
        else:
            _write(self.directory('Neu',version,'CAM') / 'cam', pair['cam'])
        _write(self.directory('Startskripte','Neu',version) / 'script', script)
        self.save_inputs(version,configs)
        return version, pair

    def versions(self):
        from cryptography.fernet import InvalidToken
        folder = self.directory('Original')
        result = []
        for child in folder.iterdir():
            if VERSION.fullmatch(child.name):
                core.regular(child, True)
                try:
                    self.load(child.name)
                except cam.CamError as exc:
                    if exc.args == ('keyring',):
                        raise
                    continue
                except (FileNotFoundError, InvalidToken, KeyError, ValueError, TypeError):
                    continue
                result.append(child.name)
        return sorted(result, reverse=True)

    def verify_receiver(self, client):
        host = client.get_transport().get_remote_server_key().fingerprint
        check(host == self.scope['host_key'], 'key_changed')
        active = detect(client)
        check((getattr(active,'device',None) or self.p.id)==self.scope['profile'][0],'wrong_image')
        check(active == self.scope['slot'] and getattr(active,'boot',None)==self.boot,'wrong_image')

    def configs(self, fs):
        files = cam.transfer.SFTPFiles(fs)
        names = cam.config_names(self.p)
        cam.check_parents(files, self.p.path(names[0]))
        listing = files.entries(self.p.directory)
        check(all(listing[n] == 'file' for n in names if n in listing), 'cam_file')
        data, attrs = {}, {}
        for name in names:
            if name not in listing:
                continue
            path = self.p.path(name)
            item = fs.lstat(path)
            check(stat.S_ISREG(item.st_mode) and not item.st_mode & 0o7000, 'cam_file')
            attrs[name] = dict(path=path, uid=item.st_uid, gid=item.st_gid, mode=stat.S_IMODE(item.st_mode))
            data[name] = cam.read_config(files,path)
        return data, attrs

    def snapshot(self, client, fs):
        from cam_rollout import capture
        self.verify_receiver(client)
        self.cipher()
        meta, pair = capture(fs, self.p)
        state = cam.binary_status(fs, meta['cam']['target'])
        configs, attrs = self.configs(fs)
        check(capture(fs, self.p)[0] == meta and self.configs(fs) == (configs, attrs), 'conflict')
        check(cam.binary_status(fs, meta['cam']['target']) == state, 'conflict')
        self.verify_receiver(client)
        version = self.save(meta, pair, configs, state, attrs)
        _write(self.directory('Arbeitskopien',version) / 'script', pair['script'])
        return version, pair['script']

    def staged(self, version):
        check(VERSION.fullmatch(version), 'archive_error')
        return {'cam': core.bounded(self.directory('Neu',version,'CAM') / 'cam', LIMITS['cam']),
                'script': core.bounded(self.directory('Startskripte','Neu',version) / 'script', LIMITS['script'])}


def connected(p, client):
    host = client.get_transport().get_remote_server_key().fingerprint
    return Store(p, host, detect(client))


def reopen(p, scope):
    check(scope and scope['profile'][1:] == binding(p)[1:], 'conflict')
    slot=RunningSlot(scope['slot'])
    if len(scope['profile'][0])==64:
        slot.device=scope['profile'][0]
    store = Store(p, scope['host_key'], slot)
    store.boot=scope.get('boot')
    check(store.scope | {'boot':store.boot} == scope | {'boot':store.boot}, 'conflict')
    return store


def first_key(home):
    """Explicit local enrolment only. Never replace an existing or lost archive key."""
    from cryptography.fernet import Fernet
    vault = cam.transfer.Vault()
    check(vault.get('cam-backup-v1') is None, 'keyring')
    def require_empty(folder):
        try:
            core.regular(folder, True)
        except FileNotFoundError:
            return
        for child in folder.iterdir():
            if child.is_dir():
                require_empty(child)
            else:
                check(not child.name.lower().endswith('.enc'), 'keyring')
    require_empty(home/'cam-backups')
    require_empty(storage_path(APP_PATHS.install_dir)/'CAM-Verwaltung')
    key = Fernet.generate_key().decode('ascii')
    check(vault.get('cam-backup-v1') is None, 'keyring')
    vault.put('cam-backup-v1',key)
    check(vault.get('cam-backup-v1') == key,'keyring')


class ScopedArchive(cam.Archive):
    """Single-file editor history, including separate read access to pre-3.4 backups."""
    def __init__(self,home,store,name):
        self.legacy = None
        if (home/'cam-backups').exists():
            core.regular(home/'cam-backups',True)
            self.legacy = cam.Archive(home,store.p,name,store.vault)
        self.store = store
        self.path = store.p.path(name)
        self.vault = store.vault
        self.binding = json.dumps(['editor',store.scope,store.p.receiver().endpoint(),self.path],
                                  sort_keys=True).encode()
        self.prefix = core.digest(self.binding)+'-'
        self.home = store.directory('Konfiguration','Original','Editor')
        self.edited = store.directory('Konfiguration','Neu','Editor')

    def versions(self):
        names = self.legacy.versions() if self.legacy else []
        for folder,ending in ((self.home,'.enc'),(self.edited,'.edited.enc')):
            for path in folder.glob(self.prefix+'*'+ending):
                if VERSION.fullmatch(path.name[len(self.prefix):-len(ending)]):
                    names.append(path.name)
        return sorted(names,key=lambda n:n.split('-',1)[1],reverse=True)

    def load(self,name):
        if self.legacy and name in self.legacy.versions():
            return self.legacy.load(name)
        return super().load(name)

    def _folder(self,name):
        return self.edited if name.endswith('.edited.enc') else self.home


def unassigned_editor(home, profile, name):
    """Never infer a boot slot from FTP credentials, profile name or IP."""
    class Unassigned:
        p = profile
        vault = None
        scope = {'profile':profile.id,'slot':None,'service':profile.service,
                 'manager':profile.manager,'binary':profile.binary}

        def directory(self,*parts):
            return _tree(APP_PATHS.install_dir,'CAM-Verwaltung',
                         'RX-'+_tag(profile.name,profile.id),'Unassigned',
                         _tag(PurePosixPath(profile.binary).name or 'CAM',self.scope),*parts)

    return ScopedArchive(home,Unassigned(),name)
