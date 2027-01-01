"""Bounded access to a saved receiver. No shell, upload or process console in the UI."""
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import PurePosixPath
from cryptography.fernet import Fernet
import json
import re
import secrets
import receiver_host_keys as keys
import stat
import ssl

import receiver_tools as core
import webif_style_transfer as transfer
from platform_services import FileLock

CONFIGS = tuple(cam + '.' + ext for cam in ('oscam', 'ncam')
                for ext in ('conf', 'server', 'user', 'services', 'dvbapi', 'srvid', 'srvid2', 'whitelist'))
CAM = re.compile(r'(?:oscam|ncambone|ncam)(?:[-_.][a-zA-Z0-9]+)*',re.I|re.ASCII)
def cam_family(path):
    return PurePosixPath(path).name.lower().split('cam')[0]+'cam'

LIMIT = core.MAX


class CamError(Exception):
    """Only fixed message keys leave the worker thread."""


def check(ok, key='invalid'):
    if not ok:
        raise CamError(key)


def identity(name, host):
    return core.digest(json.dumps([name, host]).encode())[:32]


@dataclass(frozen=True)
class Profile:
    name: str
    host: str
    username: str
    protocol: str = 'SFTP'
    port: int = 22
    directory: str = '/etc/tuxbox/config/oscam'
    binary: str = '/usr/bin/oscam'
    service: str = ''
    manager: str = 'systemd'
    ssh_port: int = 22
    ssh_user: str = ''
    search_dir: str = ''

    def __post_init__(self):
        core.endpoint(self.host, self.port)
        core.endpoint(self.host, self.ssh_port)
        check(self.name.strip() and self.username.strip() and self.protocol in transfer.TRANSPORTS)
        check(self.manager in ('systemd','init.d'))
        for user in (self.username,self.ssh_user):
            check(not re.search(r'[\x00-\x1f\x7f]',user) and len(user)<=128)
        if self.search_dir:
            from cam_inventory import valid_dir
            check(valid_dir(self.search_dir) and self.search_dir!='/','cam_file')
        for path in (self.directory,self.binary):
            if path=='':continue
            check(transfer.remote_path(path)==path and path!='/' and len(path.encode())<=4095)
        executable=PurePosixPath(self.binary)
        if not self.binary:
            if self.service:
                (unit_name if self.manager=='systemd' else script_path)(self.service)
            return
        check(CAM.fullmatch(executable.name) and re.fullmatch(r'/[A-Za-z0-9_./+-]+',self.binary))
        if self.service:
            label=PurePosixPath(self.service).name.removesuffix('.service').removeprefix('softcam.')
            if CAM.fullmatch(label):
                check(cam_family(label)==cam_family(executable.name),'cam_scope')
            if self.manager=='systemd':
                unit_name(self.service)
            else:
                script_path(self.service)

    @property
    def id(self):
        return identity(self.name,self.host)

    def receiver(self,*,login_only=False):
        cls=ImageReceiver if core.IMAGE_SEPARATOR in self.name else transfer.Receiver
        check(self.directory or login_only,'config_pick')
        return cls(self.id,self.name,self.protocol,self.host,self.port,self.username,self.directory or '/')

    def path(self, filename):
        check(self.directory,'cam_file')
        check(filename in CONFIGS and (not self.binary or filename.startswith(cam_family(self.binary)+'.')))
        return transfer.receiver_file_path(self.directory,filename)


class ImageReceiver(transfer.Receiver):
    @property
    def image_scope(self):
        return self.name


def credential_id(name, host, protocol, port, user):
    """Separate CAM credentials by profile, endpoint, transport and account."""
    check(protocol in (*transfer.TRANSPORTS, 'SSH'))
    SSHLogin(name, host, port, user)
    return 'cam-login-v1:' + core.digest(json.dumps(
        [name, host, protocol, port, user], separators=(',', ':')).encode())


def credential(action, identifier, secret=None):
    check(re.fullmatch(r'cam-login-v1:[a-f0-9]{64}', identifier))
    check(action in ('store', 'load', 'forget'))
    if action == 'store':
        check(isinstance(secret, str) and secret and '\0' not in secret, 'missing')
    try:
        vault = transfer.Vault()
        if action == 'store':
            vault.put(identifier, secret)
        elif action == 'forget':
            vault.delete(identifier)
        else:
            value = vault.get(identifier)
            if isinstance(value, str) and value:
                return value
            raise CamError('missing')
    except CamError:
        raise
    except Exception:
        raise CamError('keyring') from None


def save_profile(home, profile):
    path=home/('cam-'+profile.id+'.json')
    data=json.dumps(asdict(profile),sort_keys=True).encode()
    with FileLock(home/'cam.lock',timeout=0):
        if path.exists():
            old=core.bounded(path)
            if old==data:
                return
            core.atomic(home/(path.name+'.'+secrets.token_hex(8)+'.bak'),old)
        core.atomic(path,data)


def load_profile(home,name,host):
    path=home/('cam-'+identity(name,host)+'.json')
    if not path.exists():
        return Profile(name,host,'root',directory='',binary='')
    profile=Profile(**json.loads(core.bounded(path)))
    check((profile.name,profile.host)==(name,host))
    return profile


def text(data):
    check(isinstance(data,bytes) and len(data)<=LIMIT and b'\0' not in data,'format')
    try:
        return data.decode('utf-8-sig')
    except UnicodeError:
        raise CamError('format') from None


def edited(data,value):
    before=text(data)
    if before.replace('\r\n','\n')==value:
        return data
    check(value.strip() and '\0' not in value and '\r' not in value,'format')
    if '\r\n' in before:
        value=value.replace('\n','\r\n')
    raw=value.encode('utf-8-sig' if data.startswith(b'\xef\xbb\xbf') else 'utf-8')
    text(raw)
    return raw


class Archive:
    """Encrypted, immutable per-file versions, bound to the receiver and target."""
    def __init__(self,home,profile,filename,vault=None):
        from cam_permissions import storage_path
        self.home=core.private_dir(storage_path(home.absolute())/'cam-backups')
        self.path=profile.path(filename)
        self.binding=json.dumps([profile.id,profile.receiver().endpoint(),profile.service,
                                 profile.binary,profile.manager,self.path],sort_keys=True).encode()
        self.prefix=core.digest(self.binding)+'-'
        self.vault=vault

    def cipher(self,create):
        try:
            vault=self.vault or transfer.Vault()
            key=vault.get('cam-backup-v1')
            # Key enrolment is explicit. Never replace a missing archive key on save.
            check(bool(key), 'keyring')
            return Fernet(key.encode('ascii'))
        except Exception:
            raise CamError('keyring') from None

    def versions(self):
        return sorted((p.name for p in self.home.glob(self.prefix+'*.enc')
                       if re.fullmatch(self.prefix+r'\d{8}-\d{6}-[a-f0-9]{16}(?:\.edited)?\.enc',p.name)),
                      key=lambda name:(name.split('.')[0],not name.endswith('.edited.enc')),reverse=True)

    def _folder(self,name):
        return self.home

    def _header(self,name):
        # Preserve old originals. Bind the edited copy to this exact backup pair.
        if name.endswith('.edited.enc'):
            return self.binding+b' edited '+name.encode('ascii')+b'\n'
        return self.binding+b'\n'

    def load(self,name):
        check(name in self.versions(),'archive_error')
        cipher=self.cipher(False)
        try:
            raw=cipher.decrypt(core.bounded(self._folder(name)/name,2*LIMIT))
            header=self._header(name)
            check(raw.startswith(header),'archive_error')
            data=raw[len(header):]
            text(data)
            return data
        except Exception:
            raise CamError('archive_error') from None

    def save(self,data):
        text(data)
        name=self.prefix+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-')+secrets.token_hex(8)+'.enc'
        return self._store(name,data)

    def save_pair(self,current,new):
        original=self.save(current)
        self._store(original[:-4]+'.edited.enc',new)
        return original

    def _store(self,name,data):
        text(data)
        token=self.cipher(True).encrypt(self._header(name)+data)
        from platform_services import atomic_write_bytes
        atomic_write_bytes(self._folder(name)/name,token,overwrite=False)
        check(self.load(name)==data,'archive_error')
        return name


def check_parents(files,path):
    # Refuse a link anywhere in the directory chain, also on FTP.
    for folder in reversed(PurePosixPath(path).parents):
        if folder.name:
            check(files.entries(str(folder.parent)).get(folder.name)=='dir','remote_error')


def list_configs(files,profile):
    try:
        # Validate every component before listing, including the directory itself.
        check_parents(files,profile.path(config_names(profile)[0]))
        listing=files.entries(profile.directory)
        return tuple(n for n in config_names(profile) if listing.get(n)=='file')
    except (OSError,transfer.StyleError,CamError) as exc:
        reason=connection_error(exc)
        raise CamError('list_error' if reason=='unreachable' else reason) from None


def config_names(profile):
    if not profile.binary:
        return CONFIGS
    family=cam_family(profile.binary)+'.'
    return tuple(n for n in CONFIGS if n.startswith(family))


def read_config(files,path):
    check_parents(files,path)
    data=files.read(path)
    check(data is not None,'remote_error')
    text(data)
    return data


def transaction(files,archive,action,previous=None,content=None,version=None,verify=None):
    path=archive.path
    current=read_config(files,path)
    if action=='read':
        return current,None
    if action=='snapshot':
        return current,archive.save(current)
    check(action in ('write','rollback') and current==previous,'conflict')
    new=archive.load(version) if action=='rollback' else edited(current,content)
    if current==new:
        return current,None
    if verify: verify()
    saved=archive.save_pair(current,new)
    check(read_config(files,path)==current,'conflict')
    if verify: verify()
    try:
        transfer._replace(files,path,current,new)
        if verify: verify()
    except Exception:
        try:
            if verify: verify()
            now=read_config(files,path)
            if now==new:
                transfer._replace(files,path,new,current)
            check(read_config(files,path)==current)
        except Exception:
            raise CamError('review') from None
        raise CamError('restored') from None
    return new,saved


@dataclass(frozen=True)
class SSHLogin:
    """A login test needs no CAM paths, file-transfer credentials or service."""
    name: str
    host: str
    ssh_port: int
    ssh_user: str

    def __post_init__(self):
        core.endpoint(self.host,self.ssh_port)
        check(self.ssh_user.strip() and len(self.ssh_user)<=128
              and not re.search(r'[\x00-\x1f\x7f]',self.ssh_user))


@contextmanager
def ssh_session(profile,password):
    check(password,'ssh_password')
    try:
        import paramiko
        from paramiko.ssh_exception import IncompatiblePeer, NoValidConnectionsError
    except (ImportError,OSError):
        raise CamError('ssh_missing') from None
    with paramiko.SSHClient() as client:
        try:
            if core.IMAGE_SEPARATOR in profile.name:
                keys.configure_image(client,profile.host,profile.ssh_port,paramiko,profile.name)
            else:
                keys.configure(client,profile.host,profile.ssh_port,paramiko)
        except paramiko.BadHostKeyException:
            raise CamError('key_changed') from None
        except (OSError,ValueError,paramiko.SSHException):
            raise CamError('key_file') from None
        user=profile.ssh_user or profile.username
        try:
            client.connect(profile.host,port=profile.ssh_port,username=user,password=password,
                           allow_agent=False,look_for_keys=False,timeout=8,banner_timeout=8,auth_timeout=8)
        except paramiko.BadHostKeyException as mismatch:
            error=CamError('key_changed')
            # Only expose public fingerprints. Never offer to accept a changed key.
            error.fingerprints=tuple(
                key.get_name()+' '+keys.UnknownHost(mismatch.hostname,key).fingerprint
                for key in (mismatch.expected_key,mismatch.key))
            raise error from None
        except paramiko.BadAuthenticationType:
            raise CamError('ssh_policy') from None
        except paramiko.AuthenticationException as exc:
            raise CamError('connection_timeout' if 'timeout' in str(exc).lower() else 'auth_failed') from None
        except IncompatiblePeer:
            raise CamError('ssh_algo') from None
        except NoValidConnectionsError as exc:
            errors=list(exc.errors.values())
            raise CamError('refused' if errors and all(isinstance(e,ConnectionRefusedError) for e in errors)
                           else 'unreachable') from None
        except paramiko.SSHException as exc:
            raise CamError('key_unknown' if 'known_hosts' in str(exc) else 'ssh_handshake') from None
        except EOFError:
            raise CamError('ssh_handshake') from None
        except OSError as exc:
            raise CamError(connection_error(exc)) from None
        transport=client.get_transport()
        check(transport and transport.is_authenticated(),'auth_failed')
        yield client


def run_fixed(client,command):
    try:
        stdin,out,err=client.exec_command(command,timeout=12,get_pty=False)
    except Exception:
        raise CamError('ssh_channel') from None
    stdin.close()
    if command=='systemctl --no-pager --no-legend list-unit-files --type=service':
        # Keep only candidate names. Other systemctl output stays strictly bounded.
        names=set()
        for row in out:
            scan_checkpoint()
            words=row.split(None,1)
            if words:
                unit=words[0] if isinstance(words[0],str) else words[0].decode('utf8','replace')
                if unit.endswith('.service') and NAME.fullmatch(unit):names.add(unit)
        return out.channel.recv_exit_status(),'\n'.join(sorted(names))
    data=out.read(32769)
    check(len(data)<=32768,'service_error')
    return out.channel.recv_exit_status(),data.decode('utf-8','replace')


def check_scope(data,binary):
    # Reject global actions, GUI management, generic service dispatchers and other CAMs.
    check(not re.search(rb'(?i)\b(?:reboot|poweroff|shutdown|halt|enigma2|killall|pkill|telinit|init|systemctl|service|rc-service|killall5)\b',data),'cam_scope')
    check(not re.search(rb'(?m)\bkill\s+(?:-\w+\s+)*(?:-1|0|1)\b',data),'cam_scope')
    paths=re.findall(rb'(?i)/[\w/+.\-]+/(?:oscam|ncambone|ncam)(?:[-_.][a-zA-Z0-9]+)*(?=[\s;"\x27]|$)',data)
    for path in paths:
        check(path==binary.encode(),'cam_scope')


# Service candidates are identified by an executable, not by an image-specific script name.
PATH_PART=re.compile(r'[A-Za-z0-9_][A-Za-z0-9_@.+-]{0,254}')
NAME=re.compile(r'[A-Za-z0-9_][A-Za-z0-9_@.+-]{0,159}')
EXEC_PATH=re.compile(rb'(?i)(?<![\w/.-])((?:/[A-Za-z0-9_+.\-]+)+/(?:oscam|ncambone|ncam)(?:[-_.][a-zA-Z0-9]+)*)(?=[\s;"\x27]|$)')


DEFAULT_INIT='/etc/init.d'  # compatibility with saved short service names
def script_path(service):
    path=service if service.startswith('/') else DEFAULT_INIT+'/'+service
    check(len(path.encode())<=4095 and all(PATH_PART.fullmatch(part) for part in path.split('/')[1:])
          and (service.startswith('/') or '/' not in service),'cam_file')
    check(PurePosixPath(path).name.lower() not in ('init','halt','shutdown','reboot','poweroff','enigma2'),'cam_scope')
    return path


def unit_name(service):
    unit=service.removesuffix('.service')
    check(NAME.fullmatch(unit) and '..' not in unit and unit.lower() not in
          ('enigma2','shutdown','halt','reboot','poweroff','init'),'cam_scope')
    return unit+'.service'


def binary_path(path):
    return bool(path.startswith('/') and len(path.encode())<=4095 and
                all(PATH_PART.fullmatch(part) for part in path.split('/')[1:]) and
                CAM.fullmatch(PurePosixPath(path).name))


def trusted(fs,path):
    try:
        # A regular file under a writable or redirected parent is not a trusted target.
        for directory in reversed(PurePosixPath(path).parents):
            meta=fs.lstat(str(directory))
            check(stat.S_ISDIR(meta.st_mode) and not meta.st_mode & 0o022 and meta.st_uid==0,'cam_file')
        info=fs.lstat(path)
        check(stat.S_ISREG(info.st_mode) and info.st_mode & 0o111 and not info.st_mode & 0o022
              and info.st_uid==0,'cam_file')
    except OSError:
        raise CamError('cam_file') from None


def read_script(fs,path):
    trusted(fs,path)
    try:
        with fs.open(path,'rb') as f:
            raw=f.read(131073)
    except OSError:
        raise CamError('cam_file') from None
    check(len(raw)<=131072 and b'\0' not in raw,'cam_file')
    return raw


def inspect_script(fs,path,metadata=None):
    raw=read_script(fs,path)
    if metadata is not None:
        from cam_native import identify
        spec=identify(path,raw)
        if spec:
            # Inventory shows eligible services. Execution independently checks
            # the full profile binding and always requires confirmation.
            from cam_trust import binary_owners
            try:
                binary_owners(fs,spec.binary)
            except OSError:
                raise CamError('cam_file') from None
            if spec.config:metadata[(path,spec.binary)]=('-c'+spec.config,)
            return spec.binary
    raw=re.sub(rb'(?m)^[ \t]*#.*$',b'',raw)
    check(all(re.search(rb'\b'+action+rb'\b',raw) for action in (b'start',b'stop')),'cam_scope')
    matches=set(EXEC_PATH.findall(raw))
    check(len(matches)==1,'cam_scope')
    binary=matches.pop().decode('ascii')
    check(binary_path(binary) and path!=binary,'cam_scope')
    check_scope(raw,binary)
    trusted(fs,binary)
    if metadata is not None:
        # Keep only path flags, never retain script text or other arguments.
        from cam_inventory import config_args
        args=raw.decode('utf8','replace').replace('"','').replace("'",'').replace(';',' ').split()
        metadata[(path,binary)]=tuple('-c'+p for p in config_args(args))
    return binary


@contextmanager
def service_files(client):
    try:
        channel=client.open_sftp()
    except Exception:
        raise CamError('sftp_check') from None
    with channel as fs:
        fs.get_channel().settimeout(12)
        yield fs


def unit_details(client,unit,binary):
    props=('Id,ExecStart,ExecStop,ExecStopPost,ExecStartPre,ExecStartPost,LoadState,'
           'PropagatesStopTo,ConsistsOf,RequiredBy,BoundBy,Conflicts,OnFailure,OnSuccess,'
           'Requires,Wants,PartOf,BindsTo,PropagatesReloadTo,FailureAction,SuccessAction')
    code,output=run_fixed(client,'systemctl --no-pager show --property='+props+' -- '+unit)
    fields=dict(line.split('=',1) for line in output.splitlines() if '=' in line)
    check(code==0 and fields.get('Id')==unit and fields.get('LoadState')=='loaded'
          and re.findall(r'\bpath=([^ ;]+)',fields.get('ExecStart',''))==[binary],'service_error')
    check(not any(fields.get(k) for k in ('PropagatesStopTo','ConsistsOf','RequiredBy','BoundBy','OnFailure','OnSuccess')),'cam_scope')
    for field in ('ExecStart','ExecStartPre','ExecStartPost','ExecStop','ExecStopPost'):
        check_scope(fields.get(field,'').encode(),binary)
    for field in ('Requires','Wants','PartOf','BindsTo','PropagatesReloadTo'):
        check(not re.search(r'(?i)enigma2|softcam|(?:os|n)cam|reboot|poweroff|shutdown',fields.get(field,'')),'cam_scope')
    check(all(fields.get(key,'none') in ('','none') for key in ('FailureAction','SuccessAction')),'cam_scope')
    check(not set(fields.get('Conflicts','').split())-{'shutdown.target'},'cam_scope')


def process_paths(fs):
    # No command line or environment data: only the kernel's executable links.
    try:
        pids=[n for n in fs.listdir('/proc') if re.fullmatch(r'[1-9][0-9]{0,8}',n)]
        check(len(pids)<=4096,'state_unknown')
        paths=set()
        for pid in pids:
            try:
                path=fs.readlink('/proc/'+pid+'/exe')
            except OSError:
                continue
            if isinstance(path,str) and binary_path(path):
                paths.add(path)
        return paths
    except OSError:
        return set()


def directory_entries(fs,path):
    """Drain READDIR replies before issuing any other request on this channel."""
    if not hasattr(type(fs),'listdir_iter'):
        return fs.listdir_attr(path)
    entries=[]
    for entry in fs.listdir_iter(path,read_aheads=4):
        scan_checkpoint()
        entries.append(entry)
    return entries


def discover(client,search_dir='',include_running=False,metadata=None):
    """Read metadata only. Never invoke a candidate or change a running unit."""
    with service_files(client) as fs:
        systemd=False
        try:
            systemd=stat.S_ISDIR(fs.lstat('/run/systemd/system').st_mode)
        except FileNotFoundError:
            pass
        except OSError:
            raise CamError('service_error') from None
        found=[]
        if systemd:
            code,listing=run_fixed(client,'systemctl --no-pager --no-legend list-unit-files --type=service')
            check(code==0,'service_error')
            names=sorted({line.split()[0] for line in listing.splitlines() if line.split()
                          and line.split()[0].endswith('.service') and NAME.fullmatch(line.split()[0])})
            for pos in range(0,len(names),12):
                scan_checkpoint()
                batch=names[pos:pos+12]
                code,output=run_fixed(client,'systemctl --no-pager show --property=Id,ExecStart -- '+' '.join(batch))
                for block in output.strip().split('\n\n'):
                    fields=dict(line.split('=',1) for line in block.splitlines() if '=' in line)
                    unit=fields.get('Id')
                    paths=re.findall(r'\bpath=([^ ;]+)',fields.get('ExecStart',''))
                    if unit in batch and len(paths)==1 and binary_path(paths[0]):
                        try:
                            trusted(fs,paths[0])
                            unit_details(client,unit_name(unit),paths[0])
                            found.append((unit,paths[0]))
                            if metadata is not None:
                                from cam_inventory import config_args
                                args=fields.get('ExecStart','').replace(';',' ').split()
                                metadata[(unit,paths[0])]=tuple('-c'+p for p in config_args(args))
                        except CamError as exc:
                            if str(exc) not in ('cam_file','cam_scope','service_error'):raise
        roots=[DEFAULT_INIT]
        if include_running:
            # Standard locations are search hints only. Absolute profile paths
            # and the optional search directory take precedence over them.
            roots.extend(('/etc/rc.d/init.d','/etc/rc.d','/usr/local/etc/init.d'))
            if search_dir:
                from cam_inventory import valid_dir
                check(search_dir!='/' and valid_dir(search_dir),'cam_file')
                roots.insert(0,search_dir)
        for directory in dict.fromkeys(roots):
            try:
                entries=directory_entries(fs,directory)
            except OSError as exc:
                if (directory==search_dir and not isinstance(exc,FileNotFoundError)) or (not include_running and not isinstance(exc,FileNotFoundError)):
                    raise CamError('cam_file') from None
                continue
            for entry in entries:
                scan_checkpoint()
                if metadata is not None and stat.S_ISLNK(entry.st_mode or 0) and PATH_PART.fullmatch(entry.filename):
                    from cam_inventory import resolve,reference
                    try:
                        resolved=script_path(resolve(fs,directory+'/'+entry.filename))
                        reference(fs,resolved,metadata)
                        item=(resolved,inspect_script(fs,resolved,metadata))
                        if item not in found:found.append(item)
                    except (CamError,OSError):
                        pass
                    continue
                if not (PATH_PART.fullmatch(entry.filename) and stat.S_ISREG(entry.st_mode)
                        and entry.st_mode & 0o111 and (entry.st_size or 0)<=131072):
                    continue
                try:
                    path=script_path(directory+'/'+entry.filename)
                    if metadata is not None:
                        from cam_inventory import reference
                        reference(fs,path,metadata)
                    item=(path,inspect_script(fs,path,metadata))
                    if item not in found:found.append(item)
                except CamError as exc:
                    if str(exc) not in ('cam_file','cam_scope'):raise
        if include_running and metadata is None:
            for path in process_paths(fs)-{binary for _,binary in found}:
                found.append(('',path))  # never infer a controlling service from a PID
        return ('systemd' if systemd else 'init.d'),sorted(set(found))


def cam_process(fs,binary):
    """Only the exact selected executable counts. Fail closed if /proc cannot be checked."""
    try:
        entries=fs.listdir('/proc')
        pids=[p for p in entries if re.fullmatch(r'[1-9][0-9]{0,8}',p)]
        check('1' in pids and len(pids)<=4096,'state_unknown')
        matches=[]
        for pid in pids:
            try:
                exe=fs.readlink('/proc/'+pid+'/exe')
            except FileNotFoundError:
                check(pid!='1','state_unknown')
                continue
            check(exe!=binary+' (deleted)','state_unknown')
            if exe==binary:matches.append(pid)
        if len(matches)<2:
            return matches[0] if matches else None
        # Accept a single connected process tree only. Unrelated instances
        # sharing a binary do not prove which service should be controlled.
        parents={}
        for pid in matches:
            with fs.open('/proc/'+pid+'/status','rb') as f:
                info=[]
                while True:
                    line=f.readline(8192)
                    if not line:break
                    match=re.fullmatch(rb'(Pid|PPid):[ \t]*([0-9]{1,9})\n?',line)
                    if match:
                        info.append(match.groups())
                        check(len(info)<=2,'state_unknown')
                    while line and not line.endswith(b'\n'):
                        line=f.readline(8192)
            fields=dict(info)
            check(len(info)==2 and fields.get(b'Pid')==pid.encode() and b'PPid' in fields,'state_unknown')
            parents[pid]=fields[b'PPid'].decode()
            check(fs.readlink('/proc/'+pid+'/exe')==binary,'state_unknown')
        roots=[pid for pid,parent in parents.items() if parent not in parents]
        check(len(roots)==1,'state_unknown')
        connected={roots[0]}
        for pid in matches:
            seen=set()
            while pid not in connected:
                check(pid in parents and pid not in seen,'state_unknown')
                seen.add(pid)
                pid=parents[pid]
            connected.update(seen)
        return roots[0]
    except OSError:
        raise CamError('state_unknown') from None


def binary_status(fs,binary):
    """Report exact live executable matches, including parent/worker pairs."""
    try:
        pids=[p for p in fs.listdir('/proc') if re.fullmatch(r'[1-9][0-9]{0,8}',p)]
        check('1' in pids and len(pids)<=4096,'state_unknown')
        uncertain=False
        for pid in pids:
            try:
                exe=fs.readlink('/proc/'+pid+'/exe')
            except FileNotFoundError:
                # Kernel threads and processes that have already exited lack exe.
                uncertain |= pid=='1'
                continue
            except OSError:
                uncertain=True
                continue
            if exe==binary:
                return 'running'
            if not exe or exe==binary+' (deleted)':
                uncertain=True
        check(not uncertain,'state_unknown')
        return 'stopped'
    except OSError:
        raise CamError('state_unknown') from None


def service_state(client,fs,profile):
    if profile.manager=='init.d':
        return 'running' if cam_process(fs,profile.binary) else 'stopped'
    unit=unit_name(profile.service)
    code,out=run_fixed(client,'systemctl --no-pager show --property=ActiveState,MainPID -- '+unit)
    fields=dict(line.split('=',1) for line in out.splitlines() if '=' in line)
    check(code==0,'state_unknown')
    pid=fields.get('MainPID','')
    if fields.get('ActiveState')=='inactive' and pid=='0':
        return 'stopped'
    check(fields.get('ActiveState')=='active' and re.fullmatch(r'[1-9][0-9]{0,8}',pid),'state_unknown')
    try:
        check(fs.readlink('/proc/'+pid+'/exe')==profile.binary,'state_unknown')
    except OSError:
        raise CamError('state_unknown') from None
    return 'running'


def control(client,profile,action,*,confirm=None,home=None):
    check(binary_path(profile.binary),'choose_cam')
    if action in ('start','stop','restart') and profile.manager=='init.d' and profile.service:
        from cam_native import identify,execute
        script=script_path(profile.service)
        with service_files(client) as fs:
            raw=read_script(fs,script)
            spec=identify(script,raw)
            if spec:
                return execute(client,fs,profile,action,script,raw,spec,confirm,home)
        if confirm is not None:
            check(confirm(None,None),'cancel_close')
    if action=='restart':
        # Reuse both guarded transitions; do not invoke an uninspected restart branch.
        check(profile.service,'choose_cam')
        check(control(client,profile,'status')=='running','state_unknown')
        check(control(client,profile,'stop')=='stopped','state_unknown')
        try:
            return control(client,profile,'start')
        except Exception:
            raise CamError('restart_incomplete') from None
    return _transition(client,profile,action)


def _transition(client,profile,action):
    import time
    check(action in ('status','start','stop') and (profile.service or (action=='status' and profile.manager=='init.d')),'service_error')
    with service_files(client) as fs:
        if action=='status' and profile.manager=='init.d':
            # Path observation never grants control privileges. Some images ship
            # /usr owned by the build user. Do not follow redirects or run code.
            try:
                for parent in reversed(PurePosixPath(profile.binary).parents):
                    info=fs.lstat(str(parent))
                    check(stat.S_ISDIR(info.st_mode) and not info.st_mode & 0o022,'cam_file')
                info=fs.lstat(profile.binary)
                check(stat.S_ISREG(info.st_mode) and info.st_uid==0 and info.st_mode & 0o111
                      and not info.st_mode & 0o022,'cam_file')
            except OSError:
                raise CamError('cam_file') from None
            return binary_status(fs,profile.binary)
        trusted(fs,profile.binary)
        if profile.manager=='init.d':
            script=script_path(profile.service)
            check(inspect_script(fs,script)==profile.binary,'cam_scope')
            command=script+' '+action
        else:
            unit=unit_name(profile.service)
            unit_details(client,unit,profile.binary)
            command='systemctl --no-ask-password --no-pager '+action+' -- '+unit
        state=service_state(client,fs,profile)
        desired='running' if action=='start' else 'stopped'
        if action=='status' or state==desired:
            return state
        if profile.manager=='init.d':
            check(inspect_script(fs,script)==profile.binary,'cam_scope')
        check(run_fixed(client,command)[0]==0,'service_error')
        for _ in range(10):
            try:
                state=service_state(client,fs,profile)
                if state==desired:return state
            except CamError as exc:
                if str(exc)!='state_unknown':raise
            time.sleep(0.35)
        raise CamError('state_unknown')


def connection_error(exc):
    # Return only fixed translation keys. Never show server responses or credentials.
    key=str(exc) if isinstance(exc,transfer.StyleError) else ''
    if key in ('key_changed','key_file'):
        return key
    if key in ('host_key','sftp_dependency','ftp_tls'):
        return {'host_key':'host_key','sftp_dependency':'ssh_missing','ftp_tls':'tls_failed'}[key]
    cause=exc
    while cause is not None:
        if isinstance(cause,PermissionError) or type(cause).__name__=='error_perm' and str(cause).startswith('550'):
            return 'access_denied'
        if type(cause).__name__=='NoValidConnectionsError':
            errors=list(cause.errors.values())
            return 'refused' if errors and all(isinstance(e,ConnectionRefusedError) for e in errors) else 'unreachable'
        if type(cause).__name__=='BadHostKeyException':
            return 'key_changed'
        if isinstance(cause,ConnectionRefusedError):
            return 'refused'
        if isinstance(cause,TimeoutError):
            return 'connection_timeout'
        if isinstance(cause,ssl.SSLError):
            return 'tls_failed'
        if isinstance(cause,ImportError):
            return 'ssh_missing'
        if type(cause).__name__ in ('AuthenticationException','BadAuthenticationType','PasswordRequiredException'):
            return 'auth_failed'
        cause=cause.__cause__
    if key=='ftp_login':
        return 'auth_failed'
    return 'unreachable'


def transfer_fingerprints(error):
    mismatch=error.__cause__
    if str(error)=='key_changed' and hasattr(mismatch,'expected_key') and hasattr(mismatch,'key'):
        return tuple(k.get_name()+' '+keys.UnknownHost(mismatch.hostname,k).fingerprint
                     for k in (mismatch.expected_key,mismatch.key))
    return ()


def probe(profile,action,password):
    check(action in ('test_files','test_ssh'))
    try:
        if action=='test_ssh':
            with ssh_session(profile,password) as client:
                transport=client.get_transport()
                check(transport and transport.is_authenticated(),'auth_failed')
        else:
            # Opening the existing session authenticates and negotiates TLS/SFTP.
            with transfer.receiver_files(profile.receiver() if profile.directory else profile.receiver(login_only=True),password):
                pass
    except (CamError,keys.UnknownHost,keys.ImageKeyRequired,keys.ImageKeyMismatch):
        raise
    except Exception as exc:
        error=CamError(connection_error(exc))
        if isinstance(exc,transfer.StyleError) and str(error)=='key_changed':
            error.fingerprints=transfer_fingerprints(exc)
        raise error from None
    return 'login_ok',None


_cancelled=ContextVar('cam_scan_cancelled',default=None)


def scan_checkpoint():
    cancelled=_cancelled.get()
    if cancelled and cancelled():
        raise CamError('cancel_close')


def operate(home,profile,action,password,filename,**options):
    token=_cancelled.set(options.pop('cancelled',None))
    try:
        return _operate(home,profile,action,password,filename,**options)
    finally:
        _cancelled.reset(token)


def _operate(home,profile,action,password,filename,**options):
    with FileLock(home/'cam.lock',timeout=0):
        if action in ('test_files','test_ssh'):
            return probe(profile,action,password)
        if action in ('browse','discover','status','start','stop','restart'):
            with ssh_session(profile,password) as client:
                try:
                    if 'start_scope' in options:
                        from cam_store import reopen
                        from cam_transaction import Operation
                        store=reopen(profile,options['start_scope'])
                        store.verify_receiver(client)
                        if action!='stop':
                            check(not Operation(store,client,None,home,{}).pending(),'review')
                    if action=='stop' and 'roll_guard' in options:
                        from cam_rollout import before_stop
                        state = before_stop(home,profile,client,**options['roll_guard'])
                        result = control(client,profile,action,confirm=options.get('confirm'),home=home)
                        return result,state
                    if action=='browse':
                        from cam_inventory import browse
                        return browse(client,options['folder'],options['kind'],options.get('offset')),None
                    if action=='discover':
                        if options.get('inventory'):
                            from cam_inventory import inventory
                            return inventory(client,options.get('search_dir',''),options.get('binary_hint',''),
                                             options.get('config_hint',''),options.get('service_hint','')),None
                        return discover(client,options.get('search_dir',''),include_running=True),None
                    return control(client,profile,action,confirm=options.get('confirm'),home=home),None
                except TimeoutError:
                    raise CamError('connection_timeout') from None
                except (OSError,EOFError):
                    raise CamError('ssh_channel') from None
        if action=='list_configs':
            with transfer.receiver_files(profile.receiver(),password) as files:
                return list_configs(files,profile),None
        scope=options.pop('editor_scope',None)
        if scope:
            from cam_store import reopen, ScopedArchive
            store=reopen(profile,scope)
            check(profile.protocol=='SFTP' and profile.port==profile.ssh_port and
                  profile.username==(profile.ssh_user or profile.username), 'cam_scope')
            with ssh_session(profile,password) as client, service_files(client) as fs:
                store.verify_receiver(client)
                if action in ('write','rollback'):
                    from cam_transaction import Operation
                    check(not Operation(store,client,fs,home,{}).pending(),'review')
                archive=ScopedArchive(home,store,filename)
                return transaction(transfer.SFTPFiles(fs),archive,action,
                                   verify=lambda:store.verify_receiver(client),**options)
        from cam_store import unassigned_editor
        archive=unassigned_editor(home,profile,filename)
        with transfer.receiver_files(profile.receiver(),password) as files:
            return transaction(files,archive,action,**options)
