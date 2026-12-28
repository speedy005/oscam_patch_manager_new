"""Private receiver state. No dependency on the patch or upload pipeline."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from ipaddress import ip_address, ip_network
from collections import Counter
import hashlib
import json
import os
import re
import secrets
import stat
import tempfile
import time
import xml.etree.ElementTree as ET
import zipfile

MAX = 1024 * 1024
NETWORKS = tuple(map(ip_network, ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16',
                                  '127.0.0.0/8','fd00::/8','fc00::/8','::1/128')))


def require(ok):
    if not ok:
        raise ValueError('invalid')


def endpoint(address, port, secure=True):
    require(isinstance(address, str) and '%' not in address)
    ip = ip_address(address.strip())
    require(any(ip in n for n in NETWORKS))
    require(type(port) is int and 1 <= port <= 65535 and type(secure) is bool)
    host = str(ip) if ip.version == 4 else f'[{ip}]'
    return ('https' if secure else 'http') + f'://{host}:{port}'


def account(url):
    require(url.startswith('https://'))
    return hashlib.sha256(url.encode()).hexdigest()


def vault(url, action, user='', password=''):
    """Explicit native backends only. Never fall back to plaintext keyrings."""
    from webif_style_transfer import Vault
    identity = 'receiver-https:' + account(url)
    key = Vault()
    if action == 'forget':
        key.delete(identity)
    elif action == 'save':
        require(user and password)
        key.put(identity, json.dumps([user,password]))
    elif action == 'load':
        pair = json.loads(key.get(identity) or 'null')
        require(isinstance(pair, list) and len(pair)==2 and all(isinstance(s,str) and s for s in pair))
        return pair
    else:
        raise ValueError('invalid')


def status(address, port, secure, user='', password='', *, session_factory=None):
    """Report only counts, never return raw XML, channel names or server errors."""
    import requests
    from requests.auth import HTTPDigestAuth
    url = endpoint(address, port, secure)
    require(not (user or password) or (secure and user and password))
    auth = HTTPDigestAuth(user,password) if user else None
    with (session_factory or requests.Session)() as session:
        session.trust_env = False
        with session.get(url+'/oscamapi.html?part=status', timeout=(3,5), auth=auth,
                         allow_redirects=False, verify=True, stream=True,
                         headers={'Accept-Encoding':'identity'}) as response:
            if response.status_code in (401,403):
                raise PermissionError()
            require(response.status_code == 200)
            require(response.headers.get('Content-Encoding','identity')=='identity')
            buf = bytearray()
            end = time.monotonic()+8
            for chunk in response.iter_content(16384):
                require(len(buf)+len(chunk)<=MAX and time.monotonic()<end)
                buf.extend(chunk)
    text = buf.decode('utf-8-sig')
    require('<!' not in text and '\x00' not in text)
    root = ET.fromstring(text)
    require(root.tag=='oscam' and root.find('status') is not None and root.find('.//error') is None)
    counts = Counter(c.get('type') for c in root.findall('./status/client'))
    return counts['c'],counts['r']+counts['p']


def summary(text):
    """Strict allowlist: each input line contributes one count, no substring."""
    require(len(text)<=MAX)
    counts = Counter()
    for line in text.splitlines():
        if line.strip():
            match = re.search(r'(?i)\b(timeout|error|warning|failed|connected|disconnected|not found|found|rejected)\b',line)
            counts[match[1].lower() if match else 'other'] += 1
    return dict(sorted(counts.items()))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def regular(p, folder=False):
    s = p.lstat()
    require(not getattr(s,'st_file_attributes',0)&1024)
    require(stat.S_ISDIR(s.st_mode) if folder else stat.S_ISREG(s.st_mode) and s.st_nlink==1)


def bounded(p, limit=MAX):
    regular(p)
    with p.open('rb') as f:
        data = f.read(limit+1)
    require(len(data)<=limit)
    return data


def private_dir(p):
    p.mkdir(mode=0o700,parents=True,exist_ok=True)
    regular(p,True)
    if os.name=='posix':
        require(p.stat().st_uid==os.getuid() and p.stat().st_mode & 0o077==0)
    return p


def atomic(path, data):
    if path.exists() or path.is_symlink():
        regular(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix='receiver-',suffix='.tmp',delete=False) as f:
        tmp=Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        require(bounded(tmp, max(MAX,len(data))) == data)
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)


def validate(data):
    obj = json.loads(data)
    require(isinstance(obj,dict) and len(obj)<=100)
    for name,row in obj.items():
        require(re.fullmatch(r'[\w .-]{1,48}',name) and name.strip()==name)
        require(isinstance(row,list) and len(row)==3)
        endpoint(*row)
    return obj


def packed(profiles):
    data=json.dumps(profiles,sort_keys=True,ensure_ascii=False).encode()
    validate(data)
    return data


def read_backup(path):
    regular(path)
    require(path.stat().st_size<=MAX)
    with zipfile.ZipFile(path) as z:
        require(z.namelist()==['profiles.json','SHA256'])
        require(all(i.file_size<=65536 and i.compress_type==zipfile.ZIP_STORED for i in z.infolist()))
        data=z.read('profiles.json')
        require(digest(data).encode()==z.read('SHA256'))
    return validate(data)


class Store:
    def __init__(self, path):
        self.home=private_dir(Path(path))
        self.path=self.home/'profiles.json'
        self.backups=private_dir(self.home/'backups')
        self.rows=validate(bounded(self.path)) if self.path.exists() else {}

    def backup(self):
        data=packed(self.rows)
        stamp=datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-%f')
        p=self.backups/('WebIf-'+stamp+'-'+secrets.token_hex(4)+'.zip')
        with os.fdopen(os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600),'wb') as f:
            with zipfile.ZipFile(f,'w') as z:
                z.writestr('profiles.json',data)
                z.writestr('SHA256',digest(data))
        require(read_backup(p)==self.rows)
        return p

    def replace(self, rows):
        from platform_services import FileLock
        with FileLock(self.home/'profiles.lock', timeout=0):
            self._commit(rows)

    def _commit(self, rows):
        data=packed(rows)
        if self.path.exists():
            require(validate(bounded(self.path))==self.rows)
            self.backup()
        else:
            require(not self.rows)
        atomic(self.path,data)
        self.rows=validate(data)

    def candidates(self):
        for p in self.home.iterdir():
            if re.fullmatch(r'receiver-[a-z0-9_]{8}\.tmp',p.name):
                regular(p)
                if time.time()-p.stat().st_mtime>7*86400:
                    yield p.name, digest(bounded(p,8*MAX))

    def quarantine(self, approved):
        require(bool(approved) and dict(self.candidates())==approved)
        target=private_dir(private_dir(self.home/'quarantine')/secrets.token_hex(8))
        for name,h in approved.items():
            src=self.home/name
            require(digest(bounded(src,8*MAX))==h)
            src.rename(target/name)
        return target


def config(port, bind):
    """Localhost only. Explicit save, no overwriting or automatic deployment."""
    require(bind=='127.0.0.1')
    endpoint(bind,port)
    return (f'[global]\nmaxlogsize = 1024\n\n[webif]\nhttpport = {port}\n'
            f'httpuser = local_{secrets.token_hex(4)}\nhttppwd = {secrets.token_hex(24)}\n'
            f'httpallowed = {bind}\n')


def new_config(path, body):
    require(path.name=='oscam.conf')
    with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'wb') as f:
        f.write(body.encode('ascii'))
