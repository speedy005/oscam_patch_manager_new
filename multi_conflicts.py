"""Advisory, read-only preflight for the multi-architecture dialog only."""
from pathlib import Path
import hashlib
import os
import re
import stat

LIBS=('STATIC_LIBDVBCSA','STATIC_LIBCRYPTO','STATIC_LIBSSL')
TOGGLE={'yes':1,'true':1,'on':1,'y':1,'1':1,'no':0,'false':0,'off':0,'n':0,'0':0}
PAIR=re.compile(r'''(?<![\w-])(?:-D)?(STATIC_LIB(?:DVBCSA|CRYPTO|SSL)|STATIC_SSL|(?:CONFIG_)?(?:USE|WITH)_(?:LIB)?(?:DVBCSA|CRYPTO|SSL))(?::BOOL)?[ \t]*(?:[:?]?=)[ \t]*["']?([^\s"';#]+)''')
PATCH=re.compile(r'''(?<![\w./-])([a-zA-Z0-9_+./-]+\.(?:patch|diff))(?=$|[\s"';])''',re.I)
KIND=re.compile(r'(?:^|[._/-])(cfg|emu)(?=[._/-]|\d|$)',re.I)
SOURCE=re.compile(r'(?i)\b(module-(?:emu(?:lator)?|cfg)[\w.-]*\.(?:c|o))\b')


def read(root,name,limit=1048576):
    """No include expansion, link traversal, shell, make evaluation or file writes."""
    path=root
    parts=Path(name).parts
    if not parts or any(not re.fullmatch(r'[\w.+-]+',part) or part=='..' for part in parts):
        return ''
    try:
        for part in parts:
            path=path/part
            meta=path.lstat()
            if stat.S_ISLNK(meta.st_mode) or getattr(meta,'st_file_attributes',0)&0x400:
                return ''
        if not stat.S_ISREG(meta.st_mode) or meta.st_size>limit:
            return ''
        with path.open('rb') as f:
            data=f.read(limit+1)
        if len(data)>limit or b'\0' in data:return ''
        return data.decode('utf8','replace').replace('\r\n','\n')
    except (OSError,ValueError):
        return ''


# Only normalize GNU timestamps on a file header pair before a hunk.
# Header-like removed/added lines inside a hunk must stay byte-distinct.
_STAMP = re.compile(r'\t\d{4}-\d\d-\d\d \d\d:\d\d:\d\d(?:\.\d+)?(?: [+-]\d{4})?$')


def _patch_payload(data):
    git = re.search(r'(?m)^diff --git ', data)
    if git:
        return data[git.start():]
    lines = data.split('\n')
    old = new = 0
    for i, line in enumerate(lines):
        if line.startswith('diff '):
            old = new = 0
        elif line.startswith('@@ '):
            header = re.match(r'^@@ -[0-9]+(?:,([0-9]{1,9}))? \+[0-9]+(?:,([0-9]{1,9}))? @@', line)
            if header:
                old, new = map(int, header.groups('1'))
            else:
                old = new = -1  # Ambiguous input. Preserve the remaining payload.
        elif old or new:
            if line.startswith((' ', '-')):
                old -= 1
            if line.startswith((' ', '+')):
                new -= 1
        elif (line.startswith('--- ') and i+2 < len(lines)
              and lines[i+1].startswith('+++ ') and lines[i+2].startswith('@@ ')):
            for j in (i, i+1):
                lines[j] = _STAMP.sub('', lines[j])
    return '\n'.join(lines)


def check(folder):
    """Return only fixed message keys and non-secret diagnostic tokens."""
    root=Path(folder)
    try:
        meta=root.lstat()
        if not stat.S_ISDIR(meta.st_mode) or getattr(meta,'st_file_attributes',0)&0x400:return []
    except (OSError,ValueError):
        return []
    issues=[]
    digests={}
    def warn(key,detail):
        if (key,detail) not in issues:issues.append((key,detail))
    def patches(names,origin):
        seen=set()
        for name in names[:64]:
            category=KIND.search(name)
            if not category:continue
            category=category[1].upper()
            # Quilt records paths relative to its patch directory, not .pc.
            parent=Path('patches') if origin=='.pc/applied-patches' else Path(origin).parent
            relative=str(parent/name)
            # A missing patches/series entry may already be cached. Keep
            # the older local layout independent of that negative lookup.
            candidates=[relative]
            if origin=='.pc/applied-patches':
                candidates.append(str(Path(origin).parent/name))
            ident=None
            for candidate in candidates:
                if candidate not in digests and len(digests)<64:
                    payload=_patch_payload(read(root,candidate,524288))
                    digests[candidate]=hashlib.sha256(payload.encode()).digest() if payload.strip() else None
                ident=digests.get(candidate)
                if ident:break
            ident=ident or os.path.normcase(os.path.normpath(name))
            if ident in seen:warn('dup_patch',category+' · '+origin)
            seen.add(ident)
    for series in ('series','patches/series','.pc/applied-patches'):
        lines=[line.split('#',1)[0].strip() for line in read(root,series).splitlines()]
        patches([line.split()[0] for line in lines if line],series)
    config=read(root,'config.h')
    macros=set()
    branches=[]
    for number,line in enumerate(config.splitlines()):
        if re.match(r'^\s*#\s*(?:if|ifdef|ifndef)\b',line):branches.append(number)
        elif re.match(r'^\s*#\s*(?:else|elif)\b',line) and branches:branches[-1]=number
        elif re.match(r'^\s*#\s*endif\b',line) and branches:branches.pop()
        m=re.fullmatch(r'\s*#\s*(define|undef)\s+(WITH_EMU|CONFIG_WITH_EMU|CFG_\w+)(?:\s+1)?\s*',line)
        if m:
            entry=(tuple(branches),m[2])
            if m[1]=='undef':macros.discard(entry)
            else:
                if entry in macros:warn('dup_entry',m[2]+' · config.h')
                macros.add(entry)
    make=read(root,'Makefile')
    inputs={'Makefile':make}
    for path in re.findall(r'(?m)^ *-?include +([\w./+-]+) *$',make)[:16]:
        if path not in inputs:inputs[path]=read(root,path,262144)
    used=set()
    for data in inputs.values():
        for line in data.splitlines():
            used.update(re.findall(r'(?:\$[({]|\bifn?def\s+)(STATIC_(?:LIB)?SSL)\b',line.split('#',1)[0]))
    def parameters(values,origin):
        for lib in LIBS:
            if lib not in values:continue
            value=values[lib]
            state=TOGGLE.get(value.lower())
            if re.search(r'\.so(?:\.\d+)*$|\.dylib$|\.dll$',value,re.I):
                warn('shared',lib+' · '+origin)
            if state!=1:continue
            short=lib.removeprefix('STATIC_LIB')
            for k,v in values.items():
                if re.fullmatch(r'(?:CONFIG_)?(?:USE|WITH)_(?:LIB)?'+short,k) and TOGGLE.get(v.lower())==0:
                    warn('disabled',lib+' / '+k+' · '+origin)
            if lib=='STATIC_LIBSSL':
                if TOGGLE.get(values.get('STATIC_SSL','').lower())==0:
                    warn('opposite','STATIC_LIBSSL / STATIC_SSL · '+origin)
                elif 'STATIC_SSL' in used and 'STATIC_LIBSSL' not in used and 'STATIC_SSL' not in values:
                    warn('ssl_name','STATIC_LIBSSL / STATIC_SSL · '+origin)
    for name,data in inputs.items():
        values={}
        groups={}
        depth=0
        target=''
        for raw in re.sub(r'\\\n[ \t]*',' ',data).splitlines():
            line=raw.split('#',1)[0].strip()
            if not line:continue
            if re.match(r'^if(?:n?eq|n?def)\b',line):depth+=1
            if re.match(r'^endif\b',line):depth=max(0,depth-1);continue
            if depth:continue
            if raw.startswith('\t'):
                for command in re.split(r'&&|;|\|\|',line):
                    cmd=command.lstrip(' @+-')
                    if re.match(r'(?:git\s+apply|patch)\s',cmd):
                        if not re.search(r'(?:^|\s)(?:--check|--dry-run|--reverse|-R|--stat|--numstat|--summary)(?:\s|$)',cmd):
                            groups.setdefault(target,[]).extend(PATCH.findall(cmd))
                    if re.match(r'(?:make|\$\(MAKE\)|cmake)\s',cmd):
                        flags={}
                        for k,v in PAIR.findall(cmd):
                            if k in LIBS and k in flags and {TOGGLE.get(v.lower()),TOGGLE.get(flags[k].lower())}=={0,1}:
                                warn('opposite',k+' · '+name)
                            flags[k]=v
                        parameters(flags,name)
                continue
            if re.match(r'^[^=]+:(?!=)',line):target=line
            match=re.match(r'^(?:export\s+|override\s+)?([\w.$(){}-]+)\s*([:+?]?=)\s*(.*)$',line)
            if not match:continue
            key,op,value=match.groups()
            if op=='?=' and key in values:continue
            if op=='+=':value=values.get(key,'')+' '+value
            values[key]=value.strip().strip('"\'')
        parameters(values,name)
        for option in ('MAKEFLAGS','EXTRA_MAKE_FLAGS','CMAKE_ARGS','MAKE_ARGS'):
            args=values.get(option,'')
            if args:parameters(dict(PAIR.findall(args)),name)
        for key,value in values.items():
            if 'PATCH' in key.upper():patches(PATCH.findall(value),name)
            if re.match(r'^(SRC|OBJ|SOURCES|OBJS)',key,re.I):
                seen=set()
                for token in SOURCE.findall(value):
                    if token in seen:warn('dup_entry',token+' · '+name)
                    seen.add(token)
        for names in groups.values():patches(names,name)
    return issues


def warnings(folder,text):
    if not folder:return []
    return [text[key]+' · '+detail for key,detail in check(folder)]
