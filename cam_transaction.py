"""One reviewed, reversible operation on an already authenticated init.d receiver."""
import json
from pathlib import PurePosixPath
import secrets
import stat
import time

import cam_access as cam
from cam_access import check, core
import cam_rollout as roll
from cam_store import _write, new_id


def config_index(configs):
    data, attrs = configs
    check(set(data) == set(attrs), 'conflict')
    return {name: dict(attrs[name], sha256=core.digest(raw)) for name, raw in data.items()}


def flatten(meta, pair, configs):
    return {**meta, **config_index(configs)}, {**pair, **configs[0]}


def read_set(store, fs):
    return flatten(*roll.capture(fs, store.p), store.configs(fs))


def from_backup(store, version):
    record, pair, configs = store.load(version)
    return flatten(record['files'], pair, (configs, record['config_meta']))


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()


def status(fs, index):
    return cam.binary_status(fs, index['cam']['target'])


def check_parent(fs, path):
    for directory in reversed(PurePosixPath(path).parents):
        item = fs.lstat(str(directory))
        check(stat.S_ISDIR(item.st_mode) and item.st_uid == 0 and not item.st_mode & 0o022, 'cam_file')


def check_config(p, name, item):
    check(item['path'] == p.path(name) and 0 <= item['mode'] <= 0o777
          and all(isinstance(item[k],int) and item[k] >= 0 for k in ('uid','gid')), 'cam_file')


def verify_temp(fs, path, key, item):
    if key in roll.LIMITS:
        info,_ = roll.read_remote(fs,path,roll.LIMITS[key])
        check(info == dict(item,path=path,target=path,links=[]), 'conflict')
        return
    check_parent(fs,path)
    info = fs.lstat(path)
    check(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == item['mode']
          and (info.st_uid,info.st_gid) == (item['uid'],item['gid']), 'cam_file')
    with fs.open(path,'rb') as handle:
        raw = handle.read(cam.LIMIT+1)
    check(len(raw) <= cam.LIMIT and core.digest(raw) == item['sha256'], 'conflict')


def permitted(actual, before, after):
    return (set(actual) <= set(before) | set(after) and
            all(actual.get(k) in (before.get(k), after.get(k)) for k in before.keys() | after.keys()))


class Operation:
    def __init__(self, store, client, fs, home, options):
        self.store, self.client, self.fs = store, client, fs
        self.p, self.home = store.p, home
        self.confirm = options.get('service_confirm')
        self.progress = options.get('progress')
        from cam_text import TEXT
        self.t = TEXT.get(options.get('language'),TEXT['en'])

    def verify(self, index, state=None):
        self.store.verify_receiver(self.client)
        check(read_set(self.store,self.fs)[0] == index, 'conflict')
        if state:
            check(status(self.fs,index) == state, 'state_unknown')

    def service(self, action, index):
        # Do not silently downgrade an unsupported init script to generic control.
        from cam_native import identify, execute
        script = cam.script_path(self.p.service)
        raw = cam.read_script(self.fs,script)
        spec = identify(script,raw)
        check(spec and spec.binary == self.p.binary and self.confirm, 'cam_scope')
        previous, desired = ('running','stopped') if action=='stop' else ('stopped','running')
        self.verify(index, previous)
        self.event(action)
        def review(*args):
            result = self.confirm(action,*args)
            self.verify(index, previous)
            return result
        result = execute(self.client,self.fs,self.p,action,script,raw,spec,review,self.home)
        check(result == desired, 'state_unknown')
        self.verify(index,desired)
        if desired == 'running':
            from cam_native import _snapshot
            def root_identity():
                root,rows,_ = _snapshot(self.fs,spec)
                check(root is not None, 'state_unknown')
                return root, next(row[2] for row in rows if row[0]==root)
            identity=root_identity()
            for _ in range(3):
                time.sleep(0.35)
                check(root_identity()==identity,'state_unknown')
            self.verify(index,desired)
        self.event(desired)

    def event(self, phase, key=''):
        # Only labels, sequence numbers and public file names. No config content or hashes.
        _write(self.folder / f'{new_id()}-{phase}', key.encode())
        if self.progress and phase in self.t:
            if not key:
                self.progress(self.t[phase])
                return
            label,path = (('CAM',self.p.binary) if key=='cam' else
                          (self.t['roll_startup'],cam.script_path(self.p.service)) if key=='script' else
                          (key,self.p.path(key)))
            self.progress(' · '.join((self.t[phase],label,path)))

    def replace(self, initial, target, payload, *, undo=False):
        current = dict(initial)
        fs = self.fs
        staged = {}
        self.verify(current, 'stopped')
        try:
            for key, item in target.items():
                if item == current.get(key):
                    continue
                dest = item.get('target',item['path'])
                if key not in roll.LIMITS:
                    check_config(self.p,key,item)
                    check_parent(fs,dest)
                self.event('roll_prepare',key)
                path = str(PurePosixPath(dest).with_name('.opm-'+secrets.token_hex(16)))
                with fs.open(path,'wx') as output:
                    staged[key] = path
                    fs.chmod(path,0o600)
                    output.write(payload[key])
                fs.chown(path,item['uid'],item['gid'])
                fs.chmod(path,item['mode'])
                verify_temp(fs,path,key,item)
            for key,path in list(staged.items()):
                item = target[key]
                dest = item.get('target', item['path'])
                self.event('roll_replace',key)
                self.verify(current,'stopped')
                verify_temp(fs,path,key,item)
                if key in current:
                    fs.posix_rename(path,dest)
                else:
                    # SFTP standard rename must fail on an existing destination.
                    fs.rename(path,dest)
                    self.mark('added-'+key)
                del staged[key]
                current[key] = item
                self.verify(current,'stopped')
                self.event('checked',key)
            for key in current.keys()-target.keys():
                # Only reverse verified additions from this operation.
                check(undo and key not in roll.LIMITS and key not in self.plan['before']
                      and current[key] == self.plan['after'][key], 'conflict')
                marker = 'added-'+key
                check(self.store.cipher().decrypt(core.bounded(self.folder/marker)) == self._marker(marker),'review')
                self.verify(current, 'stopped')
                path = self.p.path(key)
                check_parent(fs,path)
                fs.remove(path)
                del current[key]
                self.event('removed',key)
            self.verify(target,'stopped')
        finally:
            for path in staged.values():
                try:
                    self.store.verify_receiver(self.client)
                    check_parent(fs,path)
                    fs.remove(path)
                except Exception:
                    # Never clean a path on a changed or disconnected receiver.
                    continue

    def _marker(self, name):
        return encode([self.plan['operation'],self.plan['version'],name])

    def mark(self, name):
        _write(self.folder/name,self.store.cipher().encrypt(self._marker(name)))

    def pending(self):
        found=[]
        cipher=self.store.cipher()
        for folder in self.store.directory('Wiederherstellung').iterdir():
            if not roll.VERSION.fullmatch(folder.name):
                continue
            core.regular(folder,True)
            if not (folder/'plan.enc').exists():
                continue
            self.folder=folder
            self.plan=json.loads(cipher.decrypt(core.bounded(folder/'plan.enc')))
            check(self.plan['operation']==folder.name and self.plan['scope']==self.store.scope,'archive_error')
            for name in ('verified','restored'):
                if (folder/name).exists():
                    check(cipher.decrypt(core.bounded(folder/name)) == self._marker(name),'archive_error')
                    break
            else:
                found.append((folder,self.plan))
        return found

    def resume(self):
        found = self.pending()
        check(len(found)==1,'review')
        self.folder,self.plan=found[0]
        check(self.plan['boot']==self.store.boot,'wrong_image')
        self.rollback()
        return self.plan['version']

    def rollback(self):
        plan = self.plan
        self.store.verify_receiver(self.client)
        before, data = from_backup(self.store,plan['version'])
        check(before == plan['before'], 'archive_error')
        actual, _ = read_set(self.store,self.fs)
        check(permitted(actual,before,plan['after']), 'conflict')
        state = status(self.fs,actual)
        if state == 'running' and actual != before:
            check(plan['state']=='running' and actual == plan['after'], 'state_unknown')
            self.service('stop',actual)
        if actual != before:
            self.replace(actual,before,data,undo=True)
        if plan['state']=='running' and status(self.fs,before)=='stopped':
            self.service('start',before)
        self.verify(before,plan['state'])
        self.mark('restored')

    def run(self, version, before, after, data, state, resume):
        check(state in ('running','stopped') and resume in ('running','stopped'),'state_unknown')
        self.verify(before,state)
        check(from_backup(self.store,version)[0] == before,'conflict')
        for name in after.keys()-roll.LIMITS.keys():
            check_config(self.p,name,after[name])
            if before.get(name) != after[name]:
                check_parent(self.fs,after[name]['path'])
        check(before.keys() <= after.keys(), 'conflict')
        check(not self.pending(),'review')
        if before == after and state == resume:
            return 'done', {k:after[k]['sha256'] for k in roll.LIMITS}
        if state == 'running' or resume == 'running':
            check(self.confirm is not None, 'cam_scope')
        self.folder = self.store.directory('Wiederherstellung',new_id())
        self.plan = dict(scope=self.store.scope, version=version, before=before, after=after,
                         state=resume, operation=self.folder.name, boot=self.store.boot)
        cipher = self.store.cipher()
        _write(self.folder/'plan.enc',cipher.encrypt(encode(self.plan)))
        check(cipher.decrypt(core.bounded(self.folder/'plan.enc')) == encode(self.plan), 'archive_error')
        try:
            if state == 'running':
                self.service('stop',before)
            self.replace(before,after,data)
            if resume == 'running':
                self.service('start',after)
            self.verify(after,resume)
            self.mark('verified')
        except Exception:
            try:
                self.rollback()
            except Exception:
                return 'review', {key:'?' for key in after}
            return 'roll_partial', {k:'= '+before[k]['sha256'] for k in roll.LIMITS}
        return 'done', {k:after[k]['sha256'] for k in roll.LIMITS}
