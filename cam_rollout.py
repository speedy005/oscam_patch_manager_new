"""Profile-bound SFTP replacement of a reviewed init.d pair. No service commands."""
from datetime import datetime, timezone
from pathlib import PurePosixPath
import json
import re
import secrets
import stat
import struct

import cam_access as cam
from cam_access import check, core
from cam_inventory import resolve
from cam_native import identify

LIMITS = {'cam': 64 << 20, 'script': 131072}
VERSION = re.compile(r'[0-9]{8}-[0-9]{6}-[a-f0-9]{16}')


def binding(p):
    check(p.manager == 'init.d' and p.service and cam.binary_path(p.binary), 'choose_cam')
    return [p.id, p.ssh_port, p.ssh_user or p.username, p.binary, cam.script_path(p.service), p.directory]


def workspace(home, p):
    key = core.digest(json.dumps(binding(p)).encode())
    root = core.private_dir(home / 'cam-rollout')
    root = core.private_dir(root / p.id)
    root = core.private_dir(root / key)
    for name in ('new', 'work', 'backups'):
        core.private_dir(root / name)
    return root


def elf(data):
    """Read ELF headers and DT_NEEDED without executing the selected file."""
    check(data[:4] == b'\x7fELF' and len(data) >= 64 and data[6] == 1, 'roll_elf')
    bits, order = data[4:6]
    check(bits in (1, 2) and order in (1, 2), 'roll_elf')
    endian = '<' if order == 1 else '>'
    word = 'I' if bits == 1 else 'Q'

    def unpack(fmt, offset):
        try:
            return struct.unpack_from(endian + fmt, data, offset)
        except struct.error:
            raise cam.CamError('roll_elf') from None

    kind, machine, version, entry, start, _, flags, _, size, count = unpack('HHI'+word*3+'IHHH',16)
    check(kind in (2,3) and machine and version == 1 and 0 < count <= 256, 'roll_elf')
    fmt = '8I' if bits == 1 else 'II6Q'
    check(size == struct.calcsize(endian+fmt), 'roll_elf')
    loads, dynamic, interp = [], [], b''
    runnable = False
    for i in range(count):
        fields = unpack(fmt,start+i*size)
        if bits == 1:
            tag,off,addr,_,length,mem,mode,_ = fields
        else:
            tag,mode,off,addr,_,length,mem,_ = fields
        check(off+length <= len(data), 'roll_elf')
        if tag == 1:
            check(length <= mem, 'roll_elf')
            loads.append((addr,off,length))
            runnable |= bool(mode & 1 and addr <= entry < addr+length)
        elif tag == 3:
            check(not interp and 2 <= length <= 4096, 'roll_elf')
            interp = data[off:off+length]
            check(interp.startswith(b'/') and interp.endswith(b'\0'), 'roll_elf')
        elif tag == 2:
            step = 8*bits
            check(not dynamic and length <= 65536 and length % step == 0, 'roll_elf')
            for pos in range(off,off+length,step):
                code,value = unpack(word*2,pos)
                if not code:
                    break
                dynamic.append((code,value))
            else:
                raise cam.CamError('roll_elf')
    check(runnable, 'roll_elf')
    libs = set()
    table = dict(dynamic)
    for code,value in dynamic:
        if code not in (1,15,29):
            continue
        base = table.get(5,-1)
        extent = table.get(10,0)
        check(value < extent, 'roll_elf')
        for addr,off,length in loads:
            if addr <= base and base+extent <= addr+length:
                index = off+base-addr
                name,sep,_ = data[index+value:index+extent].partition(b'\0')
                check(name and sep, 'roll_elf')
                libs.add((code,name))
                break
        else:
            raise cam.CamError('roll_elf')
    return (bits*32,order,machine,data[7:9],flags,interp), libs


def validate(p, old, new):
    abi, libs = elf(old['cam'])
    target, needs = elf(new['cam'])
    check(abi == target and needs <= libs, 'roll_elf')
    for pair in (old,new):
        script = pair['script']
        check(b'\r' not in script and len(script) <= LIMITS['script'], 'roll_script')
        spec = identify(cam.script_path(p.service),script)
        check(spec and spec.binary == p.binary, 'roll_script')
    return abi


class Trace:
    def __init__(self, fs):
        self.fs = fs
        self.links = []

    def lstat(self, path):
        item = self.fs.lstat(path)
        check(item.st_uid == 0 and (stat.S_ISLNK(item.st_mode) or not item.st_mode & 0o022), 'cam_file')
        return item

    def readlink(self, path):
        link = self.fs.readlink(path)
        self.links.append([path,link])
        return link


def read_remote(fs, path, limit):
    trace = Trace(fs)
    target = resolve(trace,path)
    cam.trusted(fs,target)
    item = fs.lstat(target)
    check(0 < item.st_size <= limit and not item.st_mode & 0o7000, 'cam_file')
    with fs.open(target,'rb') as f:
        data = f.read(item.st_size+1)
    check(len(data) == item.st_size, 'conflict')
    return dict(path=path,target=target,links=trace.links,uid=item.st_uid,gid=item.st_gid,
                mode=stat.S_IMODE(item.st_mode),sha256=core.digest(data)),data


def capture(fs,p):
    meta, pair = {}, {}
    for key,path in zip(LIMITS,binding(p)[3:5]):
        meta[key],pair[key] = read_remote(fs,path,LIMITS[key])
    check(cam.binary_path(meta['cam']['target']) and
          cam.cam_family(meta['cam']['target']) == cam.cam_family(p.binary), 'cam_scope')
    check(meta['cam']['target'] != meta['script']['target'], 'cam_file')
    return meta,pair


def archive(root,p,host_key,meta,pair):
    version = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-')+secrets.token_hex(8)
    folder = root/'backups'/version
    folder.mkdir(mode=0o700)
    for key,data in pair.items():
        core.atomic(folder/key,data)
    record = dict(version=version,profile=binding(p),host_key=host_key,files=meta)
    core.atomic(folder/'manifest.json',json.dumps(record,sort_keys=True).encode())
    check(load(root,p,version) == (record,pair), 'archive_error')
    return version


def load(root,p,version):
    check(version and VERSION.fullmatch(version), 'archive_error')
    folder = root/'backups'/version
    core.regular(folder,True)
    record = json.loads(core.bounded(folder/'manifest.json'))
    check(record['version'] == version and record['profile'] == binding(p), 'archive_error')
    pair = {k:core.bounded(folder/k,limit) for k,limit in LIMITS.items()}
    for key,data in pair.items():
        check(core.digest(data) == record['files'][key]['sha256'], 'archive_error')
    return record,pair


def expected(meta,pair):
    return {k:dict(meta[k],sha256=core.digest(data)) for k,data in pair.items()}


def install(fs,p,meta,pair,progress=None,*,language=None):
    """Stage both files before either rename. Never remove an original or restart."""
    staged = {}
    current = dict(meta)
    wanted = expected(meta,pair)

    def notify(phase, key, path):
        if not progress:
            return
        if language is None:
            progress(path)
            return
        from cam_text import TEXT
        labels = TEXT.get(language,TEXT['en'])
        title = 'CAM' if key == 'cam' else labels['roll_startup']
        progress(f"{labels[phase]} · {title} · {path}")

    def verify():
        check(capture(fs,p)[0] == current, 'conflict')
        check(cam.binary_status(fs,meta['cam']['target']) == 'stopped', 'state_unknown')

    verify()
    try:
        for key,data in pair.items():
            item = meta[key]
            notify('roll_prepare',key,item['path'])
            if item == wanted[key]:
                continue
            path = str(PurePosixPath(item['target']).with_name('.opm-'+secrets.token_hex(16)))
            with fs.open(path,'wx') as output:
                staged[key] = path
                fs.chmod(path,0o600)
                output.write(data)
            fs.chown(path,item['uid'],item['gid'])
            fs.chmod(path,item['mode'])
            info,_ = read_remote(fs,path,LIMITS[key])
            check(info == dict(wanted[key],path=path,target=path,links=[]), 'conflict')
        for key,path in list(staged.items()):
            verify()
            notify('roll_replace',key,meta[key]['target'])
            info,_ = read_remote(fs,path,LIMITS[key])
            check(info == dict(wanted[key],path=path,target=path,links=[]), 'conflict')
            fs.posix_rename(path,meta[key]['target'])
            del staged[key]
            current[key] = wanted[key]
            verify()
    finally:
        for path in staged.values():
            try:
                fs.remove(path)
            except OSError:
                pass


def _script_format(data, labels):
    try:
        data.decode('utf-8')
        encoding = 'UTF-8 BOM' if data.startswith(b'\xef\xbb\xbf') else 'UTF-8'
    except UnicodeDecodeError:
        encoding = labels['roll_bad_utf8']
    crlf = data.count(b'\r\n')
    counts = [('LF', data.count(b'\n')-crlf), ('CRLF', crlf), ('CR', data.count(b'\r')-crlf)]
    parts = [encoding] + [f'{name} × {count}' for name,count in counts if count]
    if not data.endswith((b'\n', b'\r')):
        parts.append(labels['roll_no_eol'])
    return ' · '.join(parts)


def _architecture(abi):
    bits, order, machine, osabi, flags, interp = abi
    names = {3:'x86', 8:'MIPS', 20:'PowerPC', 21:'PowerPC64', 40:'ARM',
             42:'SuperH', 62:'x86-64', 183:'AArch64', 243:'RISC-V', 252:'C-SKY'}
    fields = [f"ELF{bits}", ('LE','BE')[order-1], names.get(machine,''),
              f'e_machine={machine}', f'OSABI={osabi[0]}.{osabi[1]}', f'e_flags={flags:#x}']
    if interp:
        fields.append('PT_INTERP=' + ascii(interp[:-1].decode('utf-8','backslashreplace')))
    return ' · '.join(filter(None,fields))


def preview(meta,old,new,*,language='en',source=None,backup=None,restore=False):
    """Describe the exact bytes being compared. Never rewrite the editor or the backup."""
    from difflib import diff_bytes, unified_diff
    from cam_text import TEXT
    t = TEXT.get(language,TEXT['en'])
    # Keep strict UTF-8 for the proposed file. During recovery the receiver
    # copy can be corrupt; only its display uses escaped bytes.
    new['script'].decode('utf-8')
    if not restore:
        old['script'].decode('utf-8')
    current = t['roll_current']
    saved = t['roll_backup'] + (f' · {backup}' if backup else '')
    lines = []
    for key in LIMITS:
        item = meta[key]
        title = 'CAM' if key == 'cam' else t['roll_startup']
        candidate = str(source) if key == 'cam' and source else title
        if key == 'script':
            candidate = t['roll_edit']
        if lines:
            lines.append('')
        lines.append(f"[{title}] {item['path']} → {item['target']}")
        lines.append(f"{item['mode']:04o}  UID/GID {item['uid']}/{item['gid']}")
        lines.extend(f'{path} → {link}' for path,link in item['links'])
        for sign,label,data in (('-',current if restore else saved,old[key]),
                                ('+',saved if restore else candidate,new[key])):
            lines.append(f'{sign} {label}')
            lines.append(f'  {len(data)} B  SHA256 {core.digest(data)}')
            if key == 'cam':
                try:
                    detail = _architecture(elf(data)[0])
                except cam.CamError:
                    # Only the existing receiver file may already be damaged.
                    if not restore or sign != '-':
                        raise
                    detail = t['roll_unknown_elf']
            else:
                detail = _script_format(data,t)
            lines.append('  ' + detail)
        if old[key] == new[key]:
            lines.append('= ' + t['roll_identical'])

    before = current if restore else saved
    after = saved if restore else t['roll_edit']
    show_endings = any(b'\r' in data or not data.endswith(b'\n')
                       for data in (old['script'], new['script']))
    diff = diff_bytes(unified_diff, old['script'].splitlines(True), new['script'].splitlines(True),
                      fromfile=before.encode(), tofile=after.encode(), lineterm=b'')
    for index,raw in enumerate(diff):
        # Strip only the line delimiter already supplied by join below.
        content = raw.removesuffix(b'\n').removesuffix(b'\r')
        line = content.decode('utf-8','backslashreplace').replace('\0',r'\x00')
        if show_endings and index >= 2 and raw[:1] in (b'-', b'+', b' '):
            ending = {b'\n':'LF', b'\r':'CR', b'\r\n':'CRLF'}.get(raw[len(content):], t['roll_no_eol'])
            line += f'  ⟦{ending}⟧'
        lines.append(line)
    return '\n'.join(lines)


def before_stop(home,p,client,version,source,text,approval,restore):
    """Called under cam.lock before delegating to the existing manual control."""
    from pathlib import Path
    record,old = load(workspace(home,p),p,version)
    check(client.get_transport().get_remote_server_key().fingerprint == record['host_key'], 'key_changed')
    with cam.service_files(client) as fs:
        meta,_ = capture(fs,p)
    if restore:
        check(approval == (meta,record) and expected(meta,old) == record['files'], 'conflict')
        validate(p,old,old)
    else:
        new = {'cam':core.bounded(Path(source),LIMITS['cam']), 'script':text.encode('utf-8')}
        check(meta == record['files'] and approval == (expected(meta,new),record), 'conflict')
        validate(p,old,new)


def execute(home,p,action,password,version,*,source=None,text=None,approval=None,**kwargs):
    from pathlib import Path
    with cam.FileLock(home/'cam.lock',timeout=0):
        root = workspace(home,p)
        if action == 'roll_folder':
            versions = sorted((d.name for d in (root/'backups').iterdir()
                               if VERSION.fullmatch(d.name)),reverse=True)
            return (root,versions),None
        if action == 'roll_fetch':
            with cam.ssh_session(p,password) as client, cam.service_files(client) as fs:
                host = client.get_transport().get_remote_server_key().fingerprint
                meta,old = capture(fs,p)
                version = archive(root,p,host,meta,old)
                script = old['script'].decode('utf-8')
                check('\r' not in script and '\0' not in script, 'roll_script')
                core.atomic(root/'work'/version,old['script'])
                return (version,script,root),None
        record,original = load(root,p,version)
        if action == 'roll_compare':
            new = {'cam':core.bounded(Path(source),LIMITS['cam']), 'script':text.encode('utf-8')}
            validate(p,original,new)
            report = preview(record['files'],original,new, language=kwargs.get('language','en'),
                             source=source, backup=version)
            return (report,(expected(record['files'],new),record)),None
        with cam.ssh_session(p,password) as client, cam.service_files(client) as fs:
            host = client.get_transport().get_remote_server_key().fingerprint
            check(record['host_key'] == host, 'key_changed')
            meta,old = capture(fs,p)
            recovery = None
            if action == 'roll_transfer':
                check(meta == record['files'], 'conflict')
                new = {'cam':core.bounded(Path(source),LIMITS['cam']), 'script':text.encode('utf-8')}
                check((expected(meta,new),record) == approval, 'conflict')
                validate(p,old,new)
                core.atomic(root/'work'/version,new['script'])
            else:
                check(action in ('roll_restore_check','roll_restore'), 'invalid')
                new = original
                check(expected(meta,new) == record['files'], 'conflict')
                validate(p,new,new)
                if action == 'roll_restore_check':
                    report = preview(meta,old,new, language=kwargs.get('language','en'),
                                     backup=version, restore=True)
                    return (report,(meta,record)),None
                check((meta,record) == approval, 'conflict')
                # Avoid creating a recovery archive for a running or unknown service.
                check(cam.binary_status(fs,meta['cam']['target']) == 'stopped', 'state_unknown')
                recovery = archive(root,p,host,meta,old)
            check(cam.binary_status(fs,meta['cam']['target']) == 'stopped', 'state_unknown')
            try:
                install(fs,p,meta,new,kwargs.get('progress'),language=kwargs.get('language'))
            except Exception:
                results = {}
                for key in LIMITS:
                    try:
                        actual,_ = read_remote(fs,meta[key]['path'],LIMITS[key])
                        marker = '✓' if actual == expected(meta,new)[key] else ('=' if actual == meta[key] else '!')
                        results[key] = marker+' '+actual['sha256']
                    except Exception:
                        results[key] = '?'
                return ('roll_partial',results),recovery
            return ('done',{k:core.digest(v) for k,v in new.items()}),recovery
