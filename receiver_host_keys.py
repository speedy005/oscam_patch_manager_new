"""Ephemeral pins for a specific SSH endpoint. Never modify known_hosts."""
import base64
import hashlib
from threading import Lock
from contextvars import ContextVar

# Only a foreground CAM job may request interactive enrollment.
image_review = ContextVar("image_review", default=None)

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
    review = image_review.get()
    account = image_id(profile,host,port)
    try:
        vault = Vault()
        fingerprint = vault.get(account)
        if fingerprint is not None:
            verified_fingerprint(fingerprint)
        elif review is None:
            raise ImageKeyRequired()
    except Exception:
        raise ImageKeyRequired() from None

    class PinnedImage(paramiko.RejectPolicy):
        def missing_host_key(self,client,hostname,key):
            offered = UnknownHost(endpoint,key).fingerprint
            if hostname != endpoint:
                raise ImageKeyMismatch(fingerprint or "—",offered)
            known = fingerprint is not None and hmac.compare_digest(offered,fingerprint)
            if review is None:
                if not known:
                    raise ImageKeyMismatch(fingerprint,offered)
                return
            names, confirm = review
            others = [name for name in names if name != profile and
                      vault.get(image_id(name,host,port)) == offered]
            if not known or others:
                # A known different image must never receive this profile's password.
                conflict = bool(others and fingerprint and not known)
                if not confirm((profile,host,port,key.get_name(),fingerprint,offered,others,conflict)) or conflict:
                    raise ImageReviewCancelled()
            if vault.get(account) != fingerprint:
                raise ImageKeyRequired()
            if not known:
                vault.put(account,offered)
                if vault.get(account) != offered:
                    raise ImageKeyRequired()

    # All callers create a new SSHClient. A client with loaded host keys
    # could skip the policy callback, so never allow it here.
    if len(client.get_host_keys()) or client._system_host_keys:
        raise ImageKeyRequired()
    client.set_missing_host_key_policy(PinnedImage())


class ImageReviewCancelled(Exception):
    pass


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
