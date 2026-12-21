"""Reviewed r12073 anchors for automatic builds only. Do not learn hashes from candidates."""
import hashlib
import json
from pathlib import Path
import re

MANIFEST = Path(__file__).with_name("oscam_features_r12073.json")
DIGEST = '51a3811efd61a96f3ed463baa3c599ab5835709c7ca53021785b90813f5eb0bf'
CSS = "webif/include/css.css"

class InventoryError(ValueError):
    """The candidate needs review, not necessarily a functional defect."""


def reference():
    try:
        data = MANIFEST.read_bytes().replace(b"\r\n", b"\n")
    except OSError as exc:
        raise InventoryError(MANIFEST.name) from exc
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise InventoryError(MANIFEST.name)
    return json.loads(data)


def check_inventory(files, version, css, *, base=None, mirror_source=None):
    """Check verified blob bytes and Git modes. Only explicitly selected CSS may differ."""
    if version not in (802, 803):
        raise InventoryError("EMU_VERSION")
    import oscam_r12076 as current
    from oscam_replay_pins import PINS
    pins = {}
    if mirror_source is not None:
        import oscam_mirror as mirror
        if mirror_source != mirror.EMU or base not in mirror.INVENTORY:
            raise InventoryError("mirror source")
        pins = mirror.INVENTORY[base]
    elif base in PINS:
        # Exact reviewed upstream changes. Mode checks and all other reference
        # hashes, including the independent globals.h checks, remain mandatory.
        pins = PINS[base]["speedy"].get("inventory", {})
    errors = []
    for path, ref in reference()["files"].items():
        if ref.get("metadata"):
            continue
        if path not in files:
            errors.append("-" + path)
            continue
        mode, data = files[path]
        if mode != ref["mode"]:
            errors.append("mode " + path)
            continue
        if path == CSS and css is not None:
            if data != css:
                errors.append(path)
            continue
        if path == "module-cacheex.c" and base in PINS and "cacheex" in PINS[base]:
            if hashlib.sha256(data).hexdigest() != PINS[base]["cacheex"]:
                errors.append(path)
            continue
        if path in pins:
            if hashlib.sha256(data).hexdigest() != pins[path]:
                errors.append(path)
            continue
        expected = ref.get("sha256_802", ref["sha256"]) if version == 802 else ref["sha256"]
        if base in PINS and path == "module-webif.c":
            expected = current.WEBIF
        if path == "globals.h":
            if base in PINS and hashlib.sha256(data).hexdigest() != PINS[base]["speedy"]["globals"]:
                errors.append(path)
                continue
            data, count = re.subn(rb'(?m)^(#define CS_VERSION[ \t]+)"[0-9]+(?:\.[0-9]+)*-[0-9]{1,10}"$',
                                  rb'\1"VERSION"', data)
            if count != 1:
                errors.append(path)
                continue
            expected = PINS.get(base, {}).get("normalized_globals", ref["normalized"])
        if hashlib.sha256(data).hexdigest() != expected:
            errors.append(path)
    if errors:
        raise InventoryError(", ".join(errors))
