"""One local, revocable exception per receiver/image. Never grants a service action."""
import hashlib
import json
from pathlib import PurePosixPath
import stat

import cam_access as cam


def record(home, profile):
    return home / ('native-trust-' + profile.id + '.sha256')


def revoke(home, profile):
    with cam.FileLock(home/'cam.lock',timeout=0):
        record(home,profile).unlink(missing_ok=True)


def binary_owners(fs,path):
    # Only the native service's binary ancestors may have a different owner.
    # The script, binary itself, write modes and symlink rules stay strict.
    exceptions=[]
    for parent in reversed(PurePosixPath(path).parents):
        a=fs.lstat(str(parent))
        cam.check(stat.S_ISDIR(a.st_mode) and not a.st_mode & 0o022,'cam_file')
        if a.st_uid!=0:
            cam.check(parent!=PurePosixPath('/') and isinstance(a.st_uid,int) and a.st_uid>0,'cam_file')
            exceptions.append((str(parent),a.st_uid,a.st_gid,stat.S_IMODE(a.st_mode)))
    info=fs.lstat(path)
    cam.check(stat.S_ISREG(info.st_mode) and info.st_mode & 0o111 and not info.st_mode & 0o022
              and info.st_uid==0,'cam_file')
    return exceptions,info


def inspect(client,fs,profile,script,raw):
    path=profile.binary
    try:
        exceptions,info=binary_owners(fs,path)
    except OSError:
        raise cam.CamError('cam_file') from None
    if not exceptions:
        return None
    key=client.get_transport().get_remote_server_key()
    binary=hashlib.sha256()
    with fs.open(path,'rb') as f:
        if hasattr(f,'prefetch'):
            f.prefetch(info.st_size,max_concurrent_requests=16)
        size=0
        while size<info.st_size:
            chunk=f.read(min(65536,info.st_size-size))
            cam.check(chunk,'cam_file')
            size+=len(chunk)
            binary.update(chunk)
        cam.check(size>0 and not f.read(1),'cam_file')
    binding=['native-owner-v1',profile.name,profile.host,profile.ssh_port,
             profile.ssh_user or profile.username,key.get_name(),key.fingerprint,
             profile.manager,profile.service,script,cam.core.digest(raw),path,
             binary.hexdigest(),profile.directory,exceptions]
    return (cam.core.digest(json.dumps(binding).encode()).encode(),exceptions)


def review(home,profile,binding,confirm,spec,snapshot):
    if binding is None:
        cam.check(confirm(spec,snapshot),'cancel_close')
        return False
    token,owners=binding
    saved=False
    if home is not None:
        path=record(home,profile)
        if path.exists():
            saved=cam.core.bounded(path,128)==token
            if not saved:
                path.unlink()
    if saved:
        cam.check(confirm(spec,snapshot),'cancel_close')
        return False
    choice=confirm(spec,snapshot,owners)
    cam.check(choice in ('once','save'),'cancel_close')
    cam.check(choice!='save' or home is not None,'cam_file')
    return choice=='save'
