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
    from urllib.parse import urlsplit
    parts = urlsplit(url)
    require(url == endpoint(parts.hostname, parts.port, parts.scheme == 'https'))
    return hashlib.sha256(url.encode()).hexdigest()


IMAGE_SEPARATOR = ' · '


def image_name(receiver, image):
    base = receiver.split(IMAGE_SEPARATOR, 1)[0]
    require(re.fullmatch(r'[\w .-]{1,48}', base) and base.strip()==base)
    require(re.fullmatch(r'[\w .\u2013-]{1,48}', image) and image.strip()==image)
    return base+IMAGE_SEPARATOR+image


class MissingLogin(ValueError):
    """The backend confirmed that no entry exists for this account."""


def vault(url, action, user='', password='', *, profile=''):
    """Explicit native backends only. Never fall back to plaintext keyrings."""
    from webif_style_transfer import Vault
    identity = ('receiver-https:' if url.startswith('https://') else 'receiver-http:') + account(url)
    if profile:
        identity += ':' + digest(profile.encode())
    key = Vault()
    if action == 'forget':
        key.delete(identity)
    elif action == 'save':
        require(user and password)
        key.put(identity, json.dumps([user,password]))
    elif action == 'load':
        raw = key.get(identity)
        if raw is None:
            raise MissingLogin('missing')
        pair = json.loads(raw)
        require(isinstance(pair, list) and len(pair)==2 and all(isinstance(s,str) and s for s in pair))
        return pair
    else:
        raise ValueError('invalid')


class WebIfError(Exception):
    """Fixed labels only. No raw receiver response crosses the UI boundary."""


STATUS_PATH = '/oscamapi.html?part=status'
_MEDIA = {'application/xml', 'text/xml', 'text/html', 'application/json',
          'text/plain', 'application/xhtml+xml', 'application/octet-stream'}


def _parse_status(text, detail):
    detail['stage'] = 'XML'
    if not text.strip():
        detail['stage'] = 'EMPTY'
        raise ValueError
    start = text.lstrip()[:32].lower()
    if start.startswith(('<html','<!doctype html','{','[')):
        detail['stage'] = 'HTML' if start.startswith('<') else 'JSON'
        raise ValueError
    require('\x00' not in text)
    has_log = '<!' in text
    if has_log:
        # Only OSCam's single trailing log CDATA is permitted. Never expand
        # declarations, entities or comments. Do not repair malformed XML.
        detail['stage'] = 'XML-BLOCKED'
        require(text.count('<!') == 1)
        before, marker, after = text.partition('<![CDATA[')
        require(marker and before.rstrip().endswith('<log>'))
        _, end, tail = after.partition(']]>')
        require(end and re.fullmatch(r'\s*</log>\s*</oscam>\s*',tail))
    detail['stage'] = 'XML'
    root = ET.fromstring(text)
    detail['stage'] = 'OSCAM-ROOT'
    require(root.tag == 'oscam')
    detail['stage'] = 'API-ERROR'
    require(root.find('.//error') is None)
    detail['stage'] = 'STATUS'
    require(len(root.findall('status')) == 1)
    if has_log:
        detail['stage'] = 'LOG-FORMAT'
        require(len(root.findall('log')) == 1 and root[-1].tag == 'log' and not len(root[-1]))
        root[-1].clear()
    detail['stage'] = 'XML-OK'
    return root


def _read_status(session, url, user, password, detail):
    from requests.auth import HTTPBasicAuth, HTTPDigestAuth
    auth = HTTPDigestAuth(user,password) if user else None
    for attempt in range(2):
        with session.get(url+STATUS_PATH, timeout=(3,5), auth=auth,
                         allow_redirects=False, verify=True, stream=True,
                         headers={'Accept-Encoding':'identity'}) as response:
            media = response.headers.get('Content-Type','').partition(';')[0].strip().lower()
            detail.update(code=response.status_code if 100 <= response.status_code <= 599 else 0,
                          media=media if media in _MEDIA else ('OTHER' if media else '—'),
                          stage='HTTP')
            if response.status_code == 403:
                raise WebIfError('forbidden')
            if response.status_code == 401:
                challenge = response.headers.get('WWW-Authenticate','').strip()
                # Only a Basic-only challenge from the selected origin after policy checks.
                if (attempt == 0 and user and not response.history
                        and re.match(r'(?i)^basic(?:\s|$)',challenge)
                        and not re.search(r'(?i)\bdigest\s',challenge)):
                    if ':' in user:
                        raise WebIfError('denied')
                    if re.search(r'(?i)charset\s*=\s*"?utf-8',challenge):
                        auth = HTTPBasicAuth(user.encode(), password.encode())
                    else:
                        auth = HTTPBasicAuth(user,password)
                    continue
                raise PermissionError()
            if response.status_code != 200:
                raise WebIfError('api')
            detail['stage'] = 'CONTENT-ENCODING'
            require(response.headers.get('Content-Encoding','identity').lower()=='identity')
            detail['stage'] = 'BODY'
            buf = bytearray()
            end = time.monotonic()+8
            for chunk in response.iter_content(16384):
                detail['stage'] = 'SIZE'
                require(len(buf)+len(chunk)<=MAX)
                detail['stage'] = 'TIME'
                require(time.monotonic()<end)
                detail['stage'] = 'BODY'
                buf.extend(chunk)
            detail['stage'] = 'UTF-8'
            return buf.decode('utf-8-sig')


def report(address, port, secure, user='', password='', *, approved_http=None, session_factory=None, diagnostic=None):
    """Only totals and fixed status categories leave this function."""
    import requests
    detail = {} if diagnostic is None else diagnostic
    url = endpoint(address, port, secure)
    require(bool(user) == bool(password))
    if user and not secure:
        require(approved_http == url)
    try:
        with (session_factory or requests.Session)() as session:
            session.trust_env = False
            text = _read_status(session,url,user,password,detail)
    except requests.exceptions.SSLError:
        raise WebIfError('tls') from None
    except requests.exceptions.Timeout:
        raise WebIfError('timeout') from None
    except (UnicodeError, ValueError):
        raise WebIfError('api') from None
    try:
        root = _parse_status(text,detail)
    except (ET.ParseError,ValueError):
        raise WebIfError('api') from None
    counts = Counter()
    states = Counter()
    for client in root.findall('./status/client'):
        kind = client.get('type')
        if kind not in ('c','r','p'):
            continue
        counts[kind] += 1
        state = client.findtext('connection','').strip().lower()
        states[state if state in ('connected','disconnected','error','timeout','rejected') else 'other'] += 1
    return counts['c'],counts['r']+counts['p'],dict(sorted(states.items()))


def status(*args, **kwargs):
    return report(*args,**kwargs)[:2]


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
        if IMAGE_SEPARATOR in name:
            require(image_name(*name.split(IMAGE_SEPARATOR, 1)) == name)
        else:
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


class BackupError(OSError):
    pass


class Store:
    def __init__(self, path):
        self.home=private_dir(Path(path))
        self.path=self.home/'profiles.json'
        self.rows=validate(bounded(self.path)) if self.path.exists() else {}

    @property
    def backups(self):
        if os.name=='nt':
            try:
                # Same project directory as the release manager's D: snapshots.
                root=Path(os.environ.get('OSCAM_PROJECT_CENTER',
                                         'D:/18147/Projektzentralen-Sicherungen/OSCam-Release-Manager'))
                require(root.is_absolute() and root.drive.upper()=='D:' and '..' not in root.parts)
                for directory in reversed(root.parents):
                    regular(directory,True)
                regular(root,True)
                return private_dir(root/'Receiver-Sicherungen')
            except (OSError,ValueError) as exc:
                raise BackupError from exc
        return private_dir(self.home/'backups')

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


def anonymous_report(rows, raw, labels):
    """Use aggregate counts only. Avoid interpolating any receiver or log value."""
    from paths import APP_VERSION
    counts = summary(raw)
    images = sum(IMAGE_SEPARATOR in name for name in rows)
    tls = sum(row[2] is True for row in rows.values())
    lines = [f"OSCam Patch Manager {APP_VERSION}", labels['report339'],
             f"{labels['profiles']}: {len(rows)} · Multiboot: {images}",
             f"HTTPS: {tls} · HTTP: {len(rows)-tls}", "", labels['logs']]
    lines.extend(f"{labels[key]}: {counts[key]}" for key in
                 ('timeout', 'error', 'warning', 'failed', 'connected',
                  'disconnected', 'not found', 'found', 'rejected', 'other') if key in counts)
    if not counts:
        lines.append(labels['no_log'])
    return '\n'.join(lines)


def profile_overview(store, labels):
    from cam_access import CamError, load_profile, identity
    lines = [labels['rx_hint']]
    for name, row in sorted(store.rows.items()):
        host, port, secure = row
        base, _, image = name.partition(IMAGE_SEPARATOR)
        lines.extend(('', base + (f" · Multiboot: {image}" if image else ''),
                      f"WebIF · {endpoint(host, port, secure)}"))
        try:
            path = store.home / ('cam-' + identity(name, host) + '.json')
            if not path.exists():
                lines.append("CAM · —")
                continue
            p = load_profile(store.home, name, host)
            lines.append(f"{p.protocol} · {p.port}   SSH · {p.ssh_port}")
            for key in ('manager', 'service', 'binary', 'directory'):
                lines.append(f"{labels[key]}: {getattr(p, key) or '—'}")
        except (CamError, OSError, ValueError, TypeError, RuntimeError):
            lines.append("CAM · " + labels['invalid'])
    return '\n'.join(lines if store.rows else [labels['empty']])
