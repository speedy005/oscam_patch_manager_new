"""Ephemeral pins for a specific SSH endpoint. Never modify known_hosts."""
import base64
import hashlib
from threading import Lock

_pins={}
_lock=Lock()


class UnknownHost(Exception):
    def __init__(self,endpoint,key):
        super().__init__('key_unknown')
        self.endpoint=endpoint
        self.key=key
        self.fingerprint='SHA256:'+base64.b64encode(hashlib.sha256(key.asbytes()).digest()).decode().rstrip('=')

    def confirm(self):
        with _lock:
            existing=_pins.setdefault(self.endpoint,self.key)
            return existing==self.key


def configure(client,host,port,paramiko):
    endpoint=host if port==22 else f'[{host}]:{port}'
    from pathlib import Path
    known=Path.home()/'.ssh'/'known_hosts'
    try:
        known.lstat()
    except FileNotFoundError:
        client.load_system_host_keys()
    else:
        # Explicit path makes unreadable files fatal instead of treating them as empty.
        client.load_host_keys(str(known))
    with _lock:
        pinned=_pins.get(endpoint)
    if pinned is not None:
        keys = client.get_host_keys()
        saved = keys.lookup(endpoint)
        # Paramiko otherwise gives newly loaded disk keys priority over session pins.
        if saved is not None and (len(saved) != 1 or saved.get(pinned.get_name()) != pinned):
            raise paramiko.BadHostKeyException(endpoint, next(iter(saved.values())), pinned)
        keys.add(endpoint,pinned.get_name(),pinned)

    class RequireConfirmation(paramiko.RejectPolicy):
        def missing_host_key(self,client,hostname,key):
            if hostname!=endpoint or pinned is not None:
                return super().missing_host_key(client,hostname,key)
            raise UnknownHost(endpoint,key)

    client.set_missing_host_key_policy(RequireConfirmation())
