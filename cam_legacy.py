"""Read-only inventory and opt-in immutable copies. No inference of historical slots."""
from pathlib import Path
import json
import re
from cam_access import core, check, config_names, Archive, LIMIT
from cam_rollout import binding, load, LIMITS, VERSION, elf
from cam_store import _write
from cam_permissions import storage_path


def _exists(path):
    try:
        core.regular(path, True)
    except FileNotFoundError:
        return False
    return True


def inventory(home, store):
    """Return only verified items associated with this profile, never a new combined set."""
    p = store.p
    result = {}
    home = storage_path(home.absolute())
    root = home
    for part in ('cam-rollout', p.id, core.digest(json.dumps(binding(p)).encode())):
        root = root / part
        if not _exists(root):
            break
    else:
        backups = root/'backups'
        if _exists(backups):
            for folder in backups.iterdir():
                if not VERSION.fullmatch(folder.name):
                    continue
                record, _ = load(root, p, folder.name)
                if record['host_key'] != store.scope['host_key']:
                    continue
                for name in ('cam','script','manifest.json'):
                    path = folder / name
                    data = core.bounded(path, LIMITS.get(name,core.MAX))
                    if name == 'manifest.json':
                        check(json.loads(data) == record, 'conflict')
                    else:
                        check(core.digest(data) == record['files'][name]['sha256'],'conflict')
                    result[path.relative_to(home)] = core.digest(data)
        for part in ('work','new'):
            directory = root / part
            if _exists(directory):
                for path in directory.iterdir():
                    if part == 'work' and not VERSION.fullmatch(path.name):
                        continue
                    if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9._+-]{0,119}',path.name):
                        continue
                    raw = core.bounded(path,LIMITS['cam'])
                    if part == 'new':
                        # An unclassified file might be an unencrypted configuration.
                        try:
                            elf(raw)
                        except Exception:
                            continue
                    result[path.relative_to(home)] = core.digest(raw)
    if _exists(home/'cam-backups'):
        for name in config_names(p):
            archive = Archive(home,p,name,store.vault)
            for item in archive.versions():
                path = archive.home/item
                raw = core.bounded(path,2*LIMIT)
                archive.load(item)
                check(raw == core.bounded(path,2*LIMIT),'conflict')
                result[path.relative_to(home)] = core.digest(raw)
    return result


def import_reviewed(home, store, reviewed):
    """Require a separately confirmed, exact inventory. Do not remove any originals."""
    home = storage_path(home.absolute())
    check(reviewed and reviewed == inventory(home, store),'conflict')
    for relative, digest in reviewed.items():
        check(isinstance(relative,Path) and not relative.is_absolute() and '..' not in relative.parts)
        source = home
        for part in relative.parts[:-1]:
            source /= part
            core.regular(source,True)
        source=home/relative
        original=source.lstat()
        raw = core.bounded(source,LIMITS['cam'])
        check(original.st_mtime_ns==source.lstat().st_mtime_ns,'conflict')
        check(core.digest(raw) == digest,'conflict')
        # Preserve the original hierarchy below the already-bound CAM folder.
        folder = store.directory('Altbestand', *relative.parts[:-1])
        target = folder / relative.name
        try:
            previous = core.bounded(target,LIMITS['cam'])
        except FileNotFoundError:
            _write(target,raw,mtime_ns=original.st_mtime_ns)
        else:
            check(previous == raw, 'conflict')
        check(core.digest(core.bounded(target,LIMITS['cam'])) == digest,'archive_error')
        check(target.lstat().st_mtime_ns == original.st_mtime_ns,'conflict')
    return len(reviewed)
