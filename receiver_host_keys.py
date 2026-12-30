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


def verified_fingerprint(value):
    import re
    if not isinstance(value,str) or not re.fullmatch(r'SHA256:[A-Za-z0-9+/]{43}', value):
        raise ValueError('image_key')
    if base64.b64encode(base64.b64decode(value[7:]+'=',validate=True)).decode().rstrip('=')!=value[7:]:
        raise ValueError('image_key')
    return value


def image_id(profile,host,port):
    import json
    return 'receiver-image-host-v1:'+hashlib.sha256(json.dumps([profile,host,port]).encode()).hexdigest()


def configure_image(client,host,port,paramiko,profile):
    """A distinct host identity for each explicitly selected boot image.
    Never inherit endpoint-only session trust, auto-accept, or retry on mismatch.
    """
    import hmac
    from webif_style_transfer import Vault
    endpoint=host if port==22 else f'[{host}]:{port}'
    try:
        fingerprint=verified_fingerprint(Vault().get(image_id(profile,host,port)))
    except Exception:
        raise ImageKeyRequired() from None

    class PinnedImage(paramiko.RejectPolicy):
        def missing_host_key(self,client,hostname,key):
            offered=UnknownHost(endpoint,key).fingerprint
            if hostname!=endpoint or not hmac.compare_digest(offered,fingerprint):
                raise ImageKeyMismatch(fingerprint,offered)

    # All callers create a new SSHClient. A client with loaded host keys
    # could skip the policy callback, so never allow it here.
    if len(client.get_host_keys()) or client._system_host_keys:
        raise ImageKeyRequired()
    client.set_missing_host_key_policy(PinnedImage())


class ImageKeyRequired(Exception):
    pass


class ImageKeyMismatch(Exception):
    pass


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
