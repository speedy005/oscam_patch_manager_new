"""Profile-bound CAM backup, comparison and guarded SFTP rollout."""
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
from cam_permissions import storage_path, create_private

LIMITS = {'cam': 64 << 20, 'script': 131072}
VERSION = re.compile(r'[0-9]{8}-[0-9]{6}-[a-f0-9]{16}')


def binding(p):
    check(p.manager == 'init.d' and p.service and cam.binary_path(p.binary), 'choose_cam')
    return [p.id, p.ssh_port, p.ssh_user or p.username, p.binary, cam.script_path(p.service), p.directory]


def workspace(home, p):
    key = core.digest(json.dumps(binding(p)).encode())
    root = core.private_dir(storage_path(home.absolute()) / 'cam-rollout')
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
    create_private(folder)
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


def before_stop(home,p,client,version,source,text,approval,restore,scope,selected=None):
    from cam_store import reopen
    store = reopen(p,scope)
    store.verify_receiver(client)
    record,old,configs = store.load(version)
    from cam_transaction import config_index, status, Operation
    with cam.service_files(client) as fs:
        check(not Operation(store,client,fs,home,{}).pending(), 'review')
        meta,current = capture(fs,p)
        state = status(fs,meta)
        if restore:
            validate(p,current,current)
            check(approval == (meta,record,config_index(store.configs(fs)),state), 'conflict')
        else:
            check(state == record['state'], 'conflict')
            check(store.configs(fs) == (configs,record['config_meta']),'conflict')
    if restore:
        check(expected(meta,old) == record['files'], 'conflict')
        validate(p,old,old)
    else:
        approved_pair(store, p, old, record, meta, text, approval)
    store.verify_receiver(client)
    return state


def approved_pair(store, p, old, record, meta, text, approval):
    check(approval and len(approval)==4 and record == approval[1], 'conflict')
    new = store.staged(approval[2])
    check(meta == record['files'] and approval[0] == expected(meta,new)
          and new['script'] == text.encode('utf-8'), 'conflict')
    validate(p,old,new)
    approved_configs(store,approval)
    return new


def approved_configs(store,approval):
    configs = store.inputs((approval[2],sorted(approval[3])))
    check({n:core.digest(d) for n,d in configs.items()} == approval[3], 'conflict')
    return configs


def execute(home,p,action,password,version,*,source=None,text=None,approval=None,scope=None,**kwargs):
    from cam_store import connected, reopen
    from cam_transaction import Operation, config_index, flatten, status
    from paths import APP_PATHS
    with cam.FileLock(home/'cam.lock',timeout=0):
        if action == 'roll_key':
            from cam_store import first_key
            first_key(home)
            return 'cam-backup-v1',None
        if action in ('roll_legacy','roll_import'):
            from cam_legacy import inventory, import_reviewed
            store = reopen(p,scope)
            if action == 'roll_legacy':
                return inventory(home,store),None
            return import_reviewed(home,store,kwargs['reviewed']),None
        if action == 'roll_folder':
            if not scope:
                from cam_store import _tree
                return (_tree(APP_PATHS.install_dir,'CAM-Verwaltung'),[]),None
            store = reopen(p,scope)
            return (store.root,store.versions()),None
        if action == 'roll_resume':
            with cam.ssh_session(p,password) as client, cam.service_files(client) as fs:
                store=connected(p,client)
                check(scope and store.scope == {k:v for k,v in scope.items() if k != 'boot'}
                      and store.boot==scope.get('boot'), 'wrong_image')
                return Operation(store,client,fs,home,kwargs).resume(),None
        if action == 'roll_fetch':
            with cam.ssh_session(p,password) as client, cam.service_files(client) as fs:
                store = connected(p,client)
                version,raw = store.snapshot(client,fs)
                script = raw.decode('utf-8')
                check('\r' not in script and '\0' not in script, 'roll_script')
                return (version,script,store.root,dict(store.scope,boot=store.boot),store.versions()),None
        store = reopen(p,scope)
        if action == 'roll_configs':
            return store.select_configs(kwargs['selected']),None
        if action == 'roll_select':
            return store.select(source),None
        record,original,configs = store.load(version)
        if action == 'roll_compare':
            selected = store.inputs(kwargs.get('selected'))
            check(selected.keys() <= configs.keys(), 'config_pick')
            if not source:
                check(selected or text.encode('utf-8') != original['script'], 'conflict')
                source = store.directory('Original',version,'CAM')/'cam'
            staged,new = store.stage(source,text.encode('utf-8'),selected)
            validate(p,original,new)
            check(store.staged(staged) == new,'conflict')
            report = preview(record['files'],original,new, language=kwargs.get('language','en'),
                             source=source, backup=version)
            from cam_text import TEXT
            labels = TEXT.get(kwargs.get('language'),TEXT['en'])
            report += '\n'+labels[record['state']]+' · '+store.scope['slot']
            for name,data in selected.items():
                report += '\n'+('=' if data==configs[name] else '↺')+' '+p.path(name)
            from cam_review import inspect_config, FILES
            findings=[i for n,data in selected.items() for i in inspect_config(n,data) if n in FILES]
            for issue in findings:
                report += '\n'+issue.render(labels)
            if any(issue.error for issue in findings):
                return (report,None),None
            hashes = {n:core.digest(d) for n,d in selected.items()}
            return (report,(expected(record['files'],new),record,staged,hashes)),None
        with cam.ssh_session(p,password) as client, cam.service_files(client) as fs:
            store.verify_receiver(client)
            meta,old = capture(fs,p)
            live = store.configs(fs)
            state = status(fs,meta)
            before,_ = flatten(meta,old,live)
            recovery = None
            if action == 'roll_transfer':
                check(live == (configs,record['config_meta']), 'conflict')
                new = approved_pair(store,p,old,record,meta,text,approval)
                desired = (live[0] | approved_configs(store,approval),live[1])
                reviewed_state = record['state']
            else:
                check(action in ('roll_restore_check','roll_restore'), 'invalid')
                new = original
                check(expected(meta,new) == record['files'], 'conflict')
                validate(p,new,new)
                desired = (live[0] | configs,live[1] | record['config_meta'])
                if action == 'roll_restore_check':
                    from cam_text import TEXT
                    t = TEXT.get(kwargs.get('language'),TEXT['en'])
                    report = preview(meta,old,new, language=kwargs.get('language','en'),
                                     backup=version, restore=True)
                    report += '\n'+t[state]+' · '+store.scope['slot']
                    prior, wanted = config_index(live), config_index(desired)
                    for name in sorted(wanted):
                        marker = '=' if prior.get(name)==wanted[name] else ('+' if name not in prior else '↺')
                        report += f'\n{marker} {p.path(name)}'
                    return (report,(meta,record,prior,state)),None
                validate(p,old,old)
                check(approval and len(approval)==4 and
                      approval[:3] == (meta,record,config_index(live)), 'conflict')
                reviewed_state = approval[3]
            manually_stopped = kwargs.get('stopped_by_panel',False)
            check((not manually_stopped and state == reviewed_state) or
                  (manually_stopped and reviewed_state=='running' and state=='stopped'),'state_unknown')
            if action == 'roll_restore':
                check(not Operation(store,client,fs,home,kwargs).pending(),'review')
                recovery,_ = store.snapshot(client,fs)
            wanted,data = flatten(expected(meta,new),new,desired)
            operation = Operation(store,client,fs,home,kwargs)
            return operation.run(recovery or version,before,wanted,data,state,reviewed_state),recovery
