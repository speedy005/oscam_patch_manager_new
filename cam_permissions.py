"""Private CAM directory creation, including Windows Python before 3.13."""
import os
import re
import receiver_tools as core


def private_acl(sddl, user):
    # Only basic allow entries for the current user, administrators and SYSTEM.
    acl=sddl.partition('D:')[2]
    entries=re.findall(r'\(([^()]*)\)',acl)
    if not entries or not re.fullmatch(r'[PAIR]*(?:\([^()]*\))+',acl):
        return False
    inherited=False
    for entry in entries:
        fields=entry.split(';')
        if len(fields)!=6 or fields[0]!='A' or fields[5] not in {user,'BA','SY'}:
            return False
        if fields[5]==user and fields[2]=='FA' and all(f in fields[1] for f in ('OI','CI')):
            inherited=True
    return inherited


def extended_local(path):
    """Preserve path components and reject device, UNC and traversal paths."""
    prefix='\\\\?\\'
    if not path.is_absolute() or '..' in path.parts:
        raise ValueError('Absolute CAM directory required')
    if not re.fullmatch('[A-Za-z]:',path.drive.removeprefix(prefix)):
        raise PermissionError('Local CAM storage required')
    return path if str(path).startswith(prefix) else type(path)(prefix+str(path))


def storage_path(path):
    return extended_local(path) if os.name=='nt' else path


def windows_private(path, *, exclusive=False):
    import ctypes as c
    from ctypes import wintypes as w
    ptr=c.c_void_p
    ref=c.byref
    size=w.DWORD()
    api=c.WinDLL('advapi32',use_last_error=True)
    kernel=c.WinDLL('kernel32',use_last_error=True)
    class Attributes(c.Structure):
        _fields_=[('size',w.DWORD),('descriptor',ptr),('inherit',w.BOOL)]
    def require(ok):
        if not ok:
            raise c.WinError(c.get_last_error())
    token=w.HANDLE()
    require(api.OpenProcessToken(w.HANDLE(-1),8,ref(token)))
    try:
        api.GetTokenInformation(token,1,None,0,ref(size))
        buffer=c.create_string_buffer(size.value)
        require(api.GetTokenInformation(token,1,buffer,size,ref(size)))
        sid=w.LPWSTR()
        require(api.ConvertSidToStringSidW(ptr.from_buffer(buffer),ref(sid)))
        try:
            user=sid.value
        finally:
            kernel.LocalFree(sid)
    finally:
        kernel.CloseHandle(token)
    path=extended_local(path)
    name=str(path)
    if exclusive or not os.path.lexists(path):
        descriptor=ptr()
        policy=f'D:P(A;OICI;FA;;;{user})(A;OICI;FA;;;SY)(A;OICI;FA;;;BA)'
        require(api.ConvertStringSecurityDescriptorToSecurityDescriptorW(policy,1,ref(descriptor),None))
        try:
            attrs=Attributes(c.sizeof(Attributes),descriptor,False)
            if not kernel.CreateDirectoryW(name,ref(attrs)):
                code=c.get_last_error()
                if exclusive or code!=183:
                    raise c.WinError(code)
        finally:
            kernel.LocalFree(descriptor)
    core.regular(path,True)
    descriptor=ptr()
    error=api.GetNamedSecurityInfoW(name,1,4,None,None,None,None,ref(descriptor))
    if error:
        raise c.WinError(error)
    try:
        text=w.LPWSTR()
        require(api.ConvertSecurityDescriptorToStringSecurityDescriptorW(descriptor,1,4,ref(text),None))
        try:
            if not private_acl(text.value,user):
                raise PermissionError('CAM directory ACL')
        finally:
            kernel.LocalFree(text)
    finally:
        kernel.LocalFree(descriptor)
    return path


def create_private(path):
    """Reserve a new snapshot once. Never reuse an existing version directory."""
    if os.name=='nt':
        return windows_private(path,exclusive=True)
    path.mkdir(mode=0o700)
    return core.private_dir(path)


def private_dir(path):
    return windows_private(path) if os.name=='nt' else core.private_dir(path)
