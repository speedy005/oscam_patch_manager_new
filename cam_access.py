"""Bounded access to a saved receiver. No shell, upload or process console in the UI."""
from contextlib import contextmanager
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import PurePosixPath
from cryptography.fernet import Fernet
import json
import re
import secrets
import stat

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
    service: str = 'oscam'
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
        check(self.service==self.service.strip() and len(self.service)<=80)
        unit=self.service.removesuffix('.service') if self.manager=='systemd' else self.service
        check(CAM.fullmatch(unit.removeprefix('softcam.')))
        check(unit.removeprefix('softcam.').split('cam')[0]==executable.name.split('cam')[0])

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


def read_config(files,path):
    # Refuse a link anywhere in the directory chain, also on FTP.
    for folder in reversed(PurePosixPath(path).parents):
        if folder.name:
            check(files.entries(str(folder.parent)).get(folder.name)=='dir','remote_error')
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


@contextmanager
def ssh_session(profile,password):
    import paramiko
    with paramiko.SSHClient() as client:
        client.load_system_host_keys()
        client.set_missing_host_key_policy(paramiko.RejectPolicy())
        user=profile.ssh_user or profile.username
        try:
            client.connect(profile.host,port=profile.ssh_port,username=user,password=password,
                           allow_agent=False,look_for_keys=False,timeout=8,banner_timeout=8,auth_timeout=8)
        except (paramiko.BadHostKeyException,paramiko.SSHException):
            raise CamError('ssh_error') from None
        yield client


def run_fixed(client,command):
    stdin,out,err=client.exec_command(command,timeout=12,get_pty=False)
    stdin.close()
    data=out.read(32769)
    check(len(data)<=32768,'service_error')
    return out.channel.recv_exit_status(),data.decode('utf-8','replace')


def control(client,profile,action):
    check(action in ('status','start','stop'),'service_error')
    unit=profile.service
    with client.open_sftp() as sftp:
        sftp.get_channel().settimeout(12)
        def trusted(path):
            info=sftp.lstat(path)
            check(stat.S_ISREG(info.st_mode) and info.st_mode & 0o111 and not info.st_mode & 0o022
                  and info.st_uid==0,'service_error')
        trusted(profile.binary)
        if profile.manager=='init.d':
            script='/etc/init.d/'+unit
            trusted(script)
            with sftp.open(script,'rb') as f:
                raw=f.read(131073)
            check(len(raw)<=131072,"service_error")
            raw=re.sub(rb"(?m)^[ \t]*#.*$",b"",raw)
            check(re.search(rb'(?<![\w/.-])'+re.escape(profile.binary.encode())+rb'(?![\w/.-])',raw)
                  and not re.search(rb'(?i)\b(?:reboot|poweroff|shutdown|halt|enigma2|killall|pkill|telinit|init)\b',raw),'service_error')
    if profile.manager=='systemd':
        unit=unit.removesuffix('.service')+'.service'
        code,output=run_fixed(client,'systemctl --no-pager show --property=Id,ExecStart,LoadState,PropagatesStopTo,ConsistsOf,RequiredBy,BoundBy,Conflicts -- '+unit)
        fields=dict(line.split('=',1) for line in output.splitlines() if '=' in line)
        check(code==0 and fields.get('Id')==unit and fields.get('LoadState')=='loaded'
              and re.findall(r'\bpath=([^ ;]+)',fields.get('ExecStart',''))==[profile.binary]
              and not any(fields.get(k) for k in ('PropagatesStopTo','ConsistsOf','RequiredBy','BoundBy')),'service_error')
        if action=='start':
            check(not set(fields.get('Conflicts','').split())-{'shutdown.target'},'service_error')
        prefix='systemctl --no-ask-password --no-pager '
        change=prefix+action+' -- '+unit
        probe=prefix+'is-active -- '+unit
    else:
        change=script+' '+action
        probe=script+' status'
    if action!='status':
        check(run_fixed(client,change)[0]==0,'service_error')
    code,output=run_fixed(client,probe)
    if profile.manager=='systemd':
        check((code,output.strip()) in ((0,'active'),(3,'inactive')),'service_error')
    check(code in (0,3) and (action=='status' or (action=='start')==(code==0)),'service_error')
    return 'running' if code==0 else 'stopped'


def operate(home,profile,action,password,filename,**options):
    with FileLock(home/'cam.lock',timeout=0):
        if action in ('status','start','stop'):
            with ssh_session(profile,password) as client:
                return control(client,profile,action),None
        archive=Archive(home,profile,filename)
        with transfer.receiver_files(profile.receiver(),password) as files:
            return transaction(files,archive,action,**options)
