"""Bounded access to a saved receiver. No shell, upload or process console in the UI."""
from contextlib import contextmanager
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
CAM = re.compile(r'(?:oscam|ncam)(?:[-_.][a-zA-Z0-9]+)*')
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

    def __post_init__(self):
        core.endpoint(self.host, self.port)
        core.endpoint(self.host, self.ssh_port)
        check(self.name.strip() and self.username.strip() and self.protocol in transfer.TRANSPORTS)
        check(self.manager in ('systemd','init.d'))
        for user in (self.username,self.ssh_user):
            check(not re.search(r'[\x00-\x1f\x7f]',user) and len(user)<=128)
        for path in (self.directory,self.binary):
            check(transfer.remote_path(path)==path and path!='/' and len(path)<=512)
        executable=PurePosixPath(self.binary)
        check(CAM.fullmatch(executable.name) and re.fullmatch(r'/[A-Za-z0-9_./+-]+',self.binary))
        if self.service:
            label=PurePosixPath(self.service).name.removesuffix('.service').removeprefix('softcam.')
            if CAM.fullmatch(label):
                check(label.split('cam')[0]==executable.name.split('cam')[0],'cam_scope')
            if self.manager=='systemd':
                unit_name(self.service)
            else:
                script_path(self.service)

    @property
    def id(self):
        return identity(self.name,self.host)

    def receiver(self):
        return transfer.Receiver(self.id,self.name,self.protocol,self.host,self.port,self.username,self.directory)

    def path(self, filename):
        check(filename in CONFIGS and filename.startswith(PurePosixPath(self.binary).name.split('cam')[0]+'cam.'))
        return transfer.receiver_file_path(self.directory,filename)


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
        return Profile(name,host,'root')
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
        self.home=core.private_dir(home/'cam-backups')
        self.path=profile.path(filename)
        self.binding=json.dumps([profile.id,profile.receiver().endpoint(),profile.service,
                                 profile.binary,profile.manager,self.path],sort_keys=True).encode()
        self.prefix=core.digest(self.binding)+'-'
        self.vault=vault

    def cipher(self,create):
        try:
            vault=self.vault or transfer.Vault()
            key=vault.get('cam-backup-v1')
            if not key and create:
                key=Fernet.generate_key().decode('ascii')
                vault.put('cam-backup-v1',key)
                check(vault.get('cam-backup-v1')==key)
            return Fernet(key.encode('ascii'))
        except Exception:
            raise CamError('keyring') from None

    def versions(self):
        return sorted((p.name for p in self.home.glob(self.prefix+'*.enc')
                       if re.fullmatch(self.prefix+r'\d{8}-\d{6}-[a-f0-9]{16}\.enc',p.name)),reverse=True)

    def load(self,name):
        check(name in self.versions(),'archive_error')
        cipher=self.cipher(False)
        try:
            raw=cipher.decrypt(core.bounded(self.home/name,2*LIMIT))
            check(raw.startswith(self.binding+b'\n'),'archive_error')
            data=raw[len(self.binding)+1:]
            text(data)
            return data
        except Exception:
            raise CamError('archive_error') from None

    def save(self,data):
        text(data)
        name=self.prefix+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-')+secrets.token_hex(8)+'.enc'
        token=self.cipher(True).encrypt(self.binding+b'\n'+data)
        from platform_services import atomic_write_bytes
        atomic_write_bytes(self.home/name,token,overwrite=False)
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
    family=PurePosixPath(profile.binary).name.split('cam')[0]+'cam.'
    return tuple(n for n in CONFIGS if n.startswith(family))


def read_config(files,path):
    check_parents(files,path)
    data=files.read(path)
    check(data is not None,'remote_error')
    text(data)
    return data


def transaction(files,archive,action,previous=None,content=None,version=None):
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
    saved=archive.save(current)
    check(read_config(files,path)==current,'conflict')
    try:
        transfer._replace(files,path,current,new)
    except Exception:
        try:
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
            keys.configure(client,profile.host,profile.ssh_port,paramiko)
        except paramiko.BadHostKeyException:
            raise CamError('key_changed') from None
        except (OSError,ValueError,paramiko.SSHException):
            raise CamError('key_file') from None
        user=profile.ssh_user or profile.username
        try:
            client.connect(profile.host,port=profile.ssh_port,username=user,password=password,
                           allow_agent=False,look_for_keys=False,timeout=8,banner_timeout=8,auth_timeout=8)
        except paramiko.BadHostKeyException:
            raise CamError('key_changed') from None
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
    data=out.read(32769)
    check(len(data)<=32768,'service_error')
    return out.channel.recv_exit_status(),data.decode('utf-8','replace')


def check_scope(data,binary):
    # Reject global actions, GUI management, generic service dispatchers and other CAMs.
    check(not re.search(rb'(?i)\b(?:reboot|poweroff|shutdown|halt|enigma2|killall|pkill|telinit|init|systemctl|service|rc-service|killall5)\b',data),'cam_scope')
    check(not re.search(rb'(?m)\bkill\s+(?:-\w+\s+)*(?:-1|0|1)\b',data),'cam_scope')
    paths=re.findall(rb'/[\w/+.\-]+/(?:oscam|ncam)(?:[-_.][a-zA-Z0-9]+)*(?=[\s;"\x27]|$)',data)
    for path in paths:
        if path.startswith((b'/usr/bin/',b'/usr/local/bin/',b'/bin/',b'/usr/softcams/')):
            check(path==binary.encode(),'cam_scope')


# Service candidates are identified by an executable, not by an image-specific script name.
NAME=re.compile(r'[A-Za-z0-9_][A-Za-z0-9_@.+-]{0,159}')
EXEC_PATH=re.compile(rb'(?<![\w/.-])((?:/[A-Za-z0-9_+.\-]+)+/(?:oscam|ncam)(?:[-_.][a-zA-Z0-9]+)*)(?=[\s;"\x27]|$)')


def script_path(service):
    path=service if service.startswith('/') else '/etc/init.d/'+service
    check(len(path)<=512 and all(NAME.fullmatch(part) for part in path.split('/')[1:])
          and (service.startswith('/') or '/' not in service),'cam_file')
    check(PurePosixPath(path).name.lower() not in ('init','halt','shutdown','reboot','poweroff','enigma2'),'cam_scope')
    return path


def unit_name(service):
    unit=service.removesuffix('.service')
    check(NAME.fullmatch(unit) and '..' not in unit and unit.lower() not in
          ('enigma2','shutdown','halt','reboot','poweroff','init'),'cam_scope')
    return unit+'.service'


def binary_path(path):
    return bool(path.startswith('/') and len(path)<=512 and
                all(NAME.fullmatch(part) for part in path.split('/')[1:]) and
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


def inspect_script(fs,path):
    trusted(fs,path)
    try:
        with fs.open(path,'rb') as f:
            raw=f.read(131073)
    except OSError:
        raise CamError('cam_file') from None
    check(len(raw)<=131072 and b'\0' not in raw,'cam_file')
    raw=re.sub(rb'(?m)^[ \t]*#.*$',b'',raw)
    check(all(re.search(rb'\b'+action+rb'\b',raw) for action in (b'start',b'stop')),'cam_scope')
    matches=set(EXEC_PATH.findall(raw))
    check(len(matches)==1,'cam_scope')
    binary=matches.pop().decode('ascii')
    check(binary_path(binary) and path!=binary,'cam_scope')
    check_scope(raw,binary)
    trusted(fs,binary)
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


def discover(client):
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
            check(len(names)<=1024,'service_error')
            for pos in range(0,len(names),12):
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
                        except CamError as exc:
                            if str(exc) not in ('cam_file','cam_scope','service_error'):raise
        try:
            entries=fs.listdir_attr('/etc/init.d')
        except FileNotFoundError:
            entries=[]
        except OSError:
            raise CamError('cam_file') from None
        check(len(entries)<=1024,'service_error')
        for entry in entries:
            if not (NAME.fullmatch(entry.filename) and stat.S_ISREG(entry.st_mode)
                    and entry.st_mode & 0o111 and (entry.st_size or 0)<=131072):
                continue
            try:
                path=script_path(entry.filename)
                found.append((path,inspect_script(fs,path)))
            except CamError as exc:
                if str(exc) not in ('cam_file','cam_scope'):raise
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
        check(len(matches)<=1,'state_unknown')
        return matches[0] if matches else None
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


def control(client,profile,action):
    import time
    check(action in ('status','start','stop') and profile.service,'service_error')
    with service_files(client) as fs:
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


def probe(profile,action,password):
    check(action in ('test_files','test_ssh'))
    try:
        if action=='test_ssh':
            with ssh_session(profile,password) as client:
                transport=client.get_transport()
                check(transport and transport.is_authenticated(),'auth_failed')
        else:
            # Opening the existing session authenticates and negotiates TLS/SFTP.
            with transfer.receiver_files(profile.receiver(),password):
                pass
    except (CamError,keys.UnknownHost):
        raise
    except Exception as exc:
        raise CamError(connection_error(exc)) from None
    return 'login_ok',None


def operate(home,profile,action,password,filename,**options):
    with FileLock(home/'cam.lock',timeout=0):
        if action in ('test_files','test_ssh'):
            return probe(profile,action,password)
        if action in ('discover','status','start','stop'):
            with ssh_session(profile,password) as client:
                try:
                    if action=='discover':
                        return discover(client),None
                    return control(client,profile,action),None
                except TimeoutError:
                    raise CamError('connection_timeout') from None
                except (OSError,EOFError):
                    raise CamError('ssh_channel') from None
        if action=='list_configs':
            with transfer.receiver_files(profile.receiver(),password) as files:
                return list_configs(files,profile),None
        archive=Archive(home,profile,filename)
        with transfer.receiver_files(profile.receiver(),password) as files:
            return transaction(files,archive,action,**options)
