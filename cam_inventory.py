"""Read-only, bounded SFTP inventory. Never execute a discovered path."""
import re
import stat
from pathlib import PurePosixPath as Path

import cam_access as cam


def valid_dir(path):
    if not isinstance(path,str) or not path.startswith('/') or len(path.encode())>4095:
        return False
    return path=='/' or all(
        part not in ('','.','..') and len(part.encode())<=255
        and all(ch.isprintable() and ch not in '\\#;=$|\x60<>&' for ch in part)
        for part in path.split('/')[1:])


def resolve(fs,path):
    """Resolve SFTP selection hints only. Return a concrete path, never a command."""
    cam.check(valid_dir(path),'cam_file')
    parts=list(Path(path).parts[1:])
    current=Path('/')
    hops=0
    while parts:
        name=parts.pop(0)
        if name=='..':
            current=current.parent
            continue
        target=current/name
        cam.check(valid_dir(str(target)),'cam_file')
        mode=fs.lstat(str(target)).st_mode
        if stat.S_ISLNK(mode):
            hops+=1
            cam.check(hops<=40,'cam_file')
            link=fs.readlink(str(target))
            cam.check(isinstance(link,str) and link and len(link.encode())<=4095,'cam_file')
            if link.startswith('/'):
                current=Path('/')
                link=link.lstrip('/')
            parts=list(Path(link).parts)+parts
        else:
            if parts:cam.check(stat.S_ISDIR(mode),'cam_file')
            current=target
    return str(current)


def directory(fs,path):
    cam.check(valid_dir(path),'cam_file')
    for parent in (*reversed(Path(path).parents),Path(path)):
        cam.check(stat.S_ISDIR(fs.lstat(str(parent)).st_mode),'cam_file')


def children(fs,path):
    directory(fs,path)
    for entry in cam.directory_entries(fs,path):
        cam.scan_checkpoint()
        if '/' in entry.filename or entry.filename in ('','.','..'):continue
        target=str(Path(path)/entry.filename)
        if not valid_dir(target):continue
        mode=entry.st_mode or 0
        if stat.S_ISLNK(mode):
            try:
                target=resolve(fs,target)
                mode=fs.lstat(target).st_mode
            except (OSError,cam.CamError):
                continue
        if stat.S_ISDIR(mode):
            yield 'folder',target
        elif stat.S_ISREG(mode) and mode & 0o111:
            yield 'file',target


def browse(client,path,kind,offset=None):
    cam.check(kind in ('binary','service','directory','search_dir'),'cam_file')
    with cam.service_files(client) as fs:
        try:
            rows=((k,n) for k,n in children(fs,path) if k=='folder'
                  or (kind=='binary' and cam.binary_path(n)) or kind=='service')
            if offset is not None:
                from itertools import islice
                page=list(islice(rows,offset,offset+201))
                return page[:200],len(page)>200
            return sorted(rows,key=lambda pair:(pair[0]!='folder',pair[1].casefold()))
        except OSError:
            raise cam.CamError('cam_file') from None


def config_args(args):
    # Return only literal absolute paths. Never evaluate shell expansions.
    for i,arg in enumerate(args):
        if arg in ('-c','--config-dir','--config') and i+1<len(args):
            candidate=args[i+1]
        elif arg.startswith(('-c/','--config-dir=/','--config=/')):
            candidate=arg[2:] if arg.startswith('-c/') else arg.split('=',1)[1]
        else:
            continue
        path=candidate.rstrip('/')
        if path and valid_dir(path):
            yield path


def configs(fs,binary,hints):
    found=set()
    for path in sorted(hints):
        cam.scan_checkpoint()
        if not path or path=='/':
            continue
        try:
            try:
                path=resolve(fs,path)
            except KeyError:
                continue
            directory(fs,path)
            if stat.S_ISREG(fs.lstat(str(Path(path)/(cam.cam_family(binary)+'.conf'))).st_mode):
                found.add(path)
        except (OSError,cam.CamError):
            continue
    return tuple(sorted(found))


def process_configs(stream):
    # Retain only the current argument. Long unrelated values are discarded.
    pending=b''
    skip=True
    expect=False
    while True:
        cam.scan_checkpoint()
        chunk=stream.read(4096)
        if not chunk:return
        fields=chunk.split(b'\0')
        for i,part in enumerate(fields):
            if len(pending)+len(part)>4120:
                skip=True
            if not skip:pending+=part
            if i==len(fields)-1:break
            arg='' if skip else pending.decode('utf8','replace')
            yield from config_args(['-c',arg] if expect else [arg])
            expect=arg in ('-c','--config-dir','--config')
            pending=b''
            skip=False


def processes(fs):
    paths={}
    complete=True
    try:
        pids=[n for n in fs.listdir('/proc') if re.fullmatch(r'[1-9][0-9]{0,8}',n)]
        cam.check(len(pids)<=4096,'state_unknown')
        complete='1' in pids
        for pid in pids:
            cam.scan_checkpoint()
            try:
                binary=fs.readlink('/proc/'+pid+'/exe')
            except FileNotFoundError:
                if pid=='1':complete=False
                continue
            except OSError:
                complete=False
                continue
            if not isinstance(binary,str) or not cam.binary_path(binary):
                continue
            paths.setdefault(binary,set())
            try:
                with fs.open('/proc/'+pid+'/cmdline','rb') as f:
                    hints=set(process_configs(f))
                if fs.readlink('/proc/'+pid+'/exe')==binary:
                    paths[binary].update(hints)
            except OSError:
                pass
    except OSError:
        complete=False
    return paths,complete


VARIABLE=re.compile(r'\$(?:\{([a-zA-Z_]\w*)\}|([a-zA-Z_]\w*))')


# Literal patterns only. The caller supplies the resolved script basename.
CAM_FROM_SCRIPT=(
    r'CAM=$(basename $(readlink -f $0) | sed s#^softcam\.##)',
    r'CAM=$(basename $0 | sed s#^softcam\.##)',
)


def assignments(text,name=''):
    """Only expand preceding literal assignments for inventory hints, never execute."""
    values={'CAM':name} if name else {}
    expanded=[]
    for line in text.splitlines():
        if line.lstrip().startswith('#'):continue
        def value(match):
            return values.get(match[1] or match[2],match[0])
        if len(line)>8192 or line.count('$')>32:continue
        if line.strip() in CAM_FROM_SCRIPT and cam.CAM.fullmatch(name):
            line='CAM='+name
        line=VARIABLE.sub(value,line)
        assignment=re.fullmatch(r'\s*(?:export\s+)?([A-Za-z_]\w*)=(["\x27]?)([A-Za-z0-9_./+@-]+)\2\s*(?:#.*)?',line)
        if assignment and len(assignment[3])<=4095:
            values[assignment[1]]=assignment[3]
        elif re.match(r'\s*\w+=',line):
            values.pop(line.strip().split('=',1)[0],None)
        if len(line)<=8192:expanded.append(line)
    return '\n'.join(expanded)


def reference(fs,path,metadata):
    """Variable-based scripts are suggestions, never evidence of control authority."""
    name=Path(path).name.removeprefix('softcam.')
    try:
        directory(fs,str(Path(path).parent))
        entry=fs.lstat(path)
        if not stat.S_ISREG(entry.st_mode) or not entry.st_mode & 0o111:return
        with fs.open(path,'rb') as f:
            raw=f.read(131073)
        if len(raw)>131072 or b'\0' in raw:return
        text=assignments(raw.decode('utf8','replace'),name if cam.CAM.fullmatch(name) else '')
        words=text.replace('"','').replace("'",'').replace(';',' ').split()
        daemons={word.partition('=')[2] for word in words if word.startswith(('DAEMON=','BINARY=','EXEC='))}
        calls={match.decode('ascii') for match in cam.EXEC_PATH.findall(text.encode())}
        paths={arg for arg in (daemons or calls) if cam.binary_path(arg)}
        if len(paths)!=1:return
        binary=resolve(fs,paths.pop())
        if not cam.binary_path(binary):return
        hints=tuple(config_args(words))
        metadata.setdefault('references',{})[path]=(binary,hints)
    except (OSError,cam.CamError):
        return


def inventory(client,search_dir='',binary_hint='',config_hint='',service_hint=''):
    metadata={}
    if not search_dir and service_hint.startswith('/') and str(Path(service_hint).parent)!='/' and valid_dir(str(Path(service_hint).parent)):
        search_dir=str(Path(service_hint).parent)
    manager,services=cam.discover(client,search_dir,True,metadata=metadata)
    with cam.service_files(client) as fs:
        live,complete=processes(fs)
        references=metadata.get('references',{})
        binaries=set(live)|{b for _,b in services}|{b for b,_ in references.values()}
        roots={str(Path(b).parent) for b in binaries}
        if binary_hint and valid_dir(binary_hint):
            roots.add(str(Path(binary_hint).parent) if cam.binary_path(binary_hint) else binary_hint)
        if search_dir:roots.add(search_dir)
        for folder in sorted(roots):
            cam.scan_checkpoint()
            try:
                for kind,path in children(fs,folder):
                    if kind=='file' and cam.binary_path(path):
                        binaries.add(path)
            except (OSError,cam.CamError):
                continue
        pairs=set(services)
        pairs.update((path,b) for path,(b,_) in references.items())
        pairs.update(('',b) for b in binaries-{path for _,path in pairs})
        rows=[]
        for service,binary in sorted(pairs):
            cam.scan_checkpoint()
            try:
                directory(fs,str(Path(binary).parent))
                info=fs.lstat(binary)
                if not stat.S_ISREG(info.st_mode) or not info.st_mode & 0o111:
                    continue
            except (OSError,cam.CamError):
                continue
            state='running' if binary in live else ('stopped' if complete else 'state_unknown')
            hints=set(live.get(binary,()))|set(config_args(metadata.get((service,binary),())))
            if service in references:
                hints.update(references[service][1])
            if config_hint and binary==binary_hint:
                hints.add(config_hint)
            active=configs(fs,binary,live.get(binary,()))
            choices=tuple(dict.fromkeys(active+configs(fs,binary,hints-set(active))))
            if not choices:
                choices=configs(fs,binary,{str(Path(binary).parent)})
            rows.append((service,binary,state,choices,(service,binary) in services))
        return manager,sorted(rows,key=lambda r:(r[2]!='running',r[1],r[0]))
