"""Private, checksum-pinned S4 SDK setup. No system package changes."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request

BASE = "https://simplebuild.dedyn.io/toolchains/"
ARCHIVES = {
    "vuplus4k_armv7": (BASE+"current/Toolchain-vuplus4k_armv7.tar.xz",
                       "8970a65246c85f59a445b91ab1d0251a3143ec18a914c5bb711c11a040841862"),
    "openpli40": (BASE+"legacy/Toolchain-OpenPLI_4.0.tar.xz",
                  "3d65103a6a0e783c4b2ea86c37ee894120c8109434fa0cfe3fd181b6a85762c4"),
    "sh_4": (BASE+"legacy/Toolchain-NEWSH4-Streamboard_s_u_p.tar.xz",
             "da9f4faba56c06ea482959313f07d6065cb61d06e87cf826ba849c38b036b6ce"),
    "OpenSSL": ("https://github.com/openssl/openssl/releases/download/openssl-3.5.10/openssl-3.5.10.tar.gz",
                "809c73022dfbda5dc7c6c6908cb838d59cbbace61c02f4e6b5cbf0b3c456ca03"),
}


GIGA = "cortexa15hf_openpli_scarthgap"
GIGA_URL = BASE+"current/Toolchain-"+GIGA+".tar.xz"
GIGA_SHA = "5367b6421addc22f653d1ed4f095854b0299f056abfc359591db18f6fbee32f0"



PROFILES = {
    "ARM": ("vuplus4k_armv7", "3.5.10", "armv7-vuplus4k-linux-gnueabihf-gcc"),
    "Mipsel": ("openpli40", "1.0.0k", "mipsel-openpli40-linux-gnu-gcc"),
    "SH4": ("sh_4", "0.9.8", "sh4-streamboard-linux-gnu-gcc"),
    "GigaBlue": (GIGA, "3.2.6", "arm-oe-linux-gnueabi-gcc"),
}
LIMIT = 2 ** 30


def source(name):
    return (GIGA_URL, GIGA_SHA) if name == GIGA else ARCHIVES[name]


def dependencies(keys):
    if not keys or len(set(keys)) != len(keys) or not set(keys) <= PROFILES.keys():
        raise ValueError("SDK: selection")
    return [PROFILES[k][0] for k in keys] + (["OpenSSL"] if "ARM" in keys else [])


def digest(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > LIMIT:
        raise ValueError("SHA-256 "+path.name)
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024*1024):
            h.update(chunk)
    return h.hexdigest()


def installed(root, key):
    name, _, cc = PROFILES[key]
    giga = name == GIGA
    for folder in sorted(root.glob("SDK-GB-*" if giga else "SDK-*")):
        if folder.is_symlink() or not folder.is_dir():
            continue
        tree = folder if giga else folder/name
        if tree.is_symlink() or not tree.is_dir():
            continue
        if giga and not (tree/"sysroots").is_dir():
            continue
        for path in tree.rglob(cc):
            if (path.is_file() and path.resolve().is_relative_to(tree)
                    and (os.name == "nt" or os.access(path, os.X_OK))):
                if key == "ARM" and not any(tree.rglob("libssl.a")):
                    continue
                return folder
    return None


def capacity(path, size):
    if size < 0 or shutil.disk_usage(path).free < size + 64*1024**2:
        raise OSError(28, os.strerror(28))


def reusable(name, project):
    url, expected = source(name)
    for folder in ("s3","s3_speedy005","s3_ncam_bonecrew"):
        path = project/folder/"support/downloads"/url.split("/")[-1]
        try:
            if (path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(project)
                    and digest(path)==expected):
                return path
        except (OSError,ValueError):
            continue
    return None


def download(url,part,cache):
    with urllib.request.urlopen(url, timeout=90) as response, part.open("xb") as out:
        if not response.geturl().startswith("https://"):
            raise ValueError("HTTPS")
        length = int(response.headers.get("Content-Length", "0"))
        if not 0 <= length <= LIMIT:
            raise ValueError("Content-Length")
        capacity(cache, length)
        while chunk := response.read(1024*1024):
            if out.tell()+len(chunk) > LIMIT:
                raise ValueError("Content-Length")
            out.write(chunk)
            if length:
                percent = out.tell()*100//length
                print("@download",percent,url.split("/")[-1])
        if length and out.tell()!=length:
            raise ValueError("Content-Length")


def unpack(name, dest, cache):
    url, expected = source(name)
    archive = cache/url.split("/")[-1]
    if cache.is_symlink() or archive.is_symlink():
        raise ValueError("SHA-256 "+name)
    if not archive.exists():
        capacity(cache,0)
        print(url)
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            part = Path(tmp)/"download.part"
            previous = reusable(name,Path(__file__).resolve().parent)
            if previous:
                capacity(cache,previous.stat().st_size)
                with previous.open('rb') as f, part.open("xb") as out:
                    shutil.copyfileobj(f,out)
            else:
                download(url,part,cache)
            if digest(part) != expected:
                raise ValueError("SHA-256 "+name)
            os.link(part, archive)
    if digest(archive) != expected:
        raise ValueError("SHA-256 "+name)
    dest.mkdir()
    with tarfile.open(archive) as package:
        total = count = 0
        def checked(member, directory):
            nonlocal total, count
            count += 1
            total += member.size
            if count > 500000 or total > 12*LIMIT or member.size < 0:
                raise ValueError("SDK: archive")
            if count % 256 == 1 or member.size > 1024**2:
                capacity(dest, member.size)
            if member.issym() and member.name.endswith("/etc/ld.so.cache") and member.linkname.startswith("/"):
                return None
            if Path(member.name).is_absolute() or ".." in Path(member.name).parts:
                raise ValueError("SDK: path")
            return tarfile.data_filter(member, directory)
        package.extractall(dest, filter=checked)


def install(root, cache=None, *, keys):
    dependencies(keys)
    if not hasattr(tarfile, "data_filter"):
        raise RuntimeError("Python tarfile.data_filter")
    cache = cache or root/"SDK-Cache"
    if cache.is_symlink():
        raise ValueError("SDK: cache")
    cache.mkdir(mode=0o700, exist_ok=True)
    for i, key in enumerate(keys):
        print(">>>", key)
        existing = installed(root,key)
        if existing:
            print("@tools", existing.name)
        elif key == "GigaBlue":
            install_giga(root,cache)
        else:
            install_one(root,cache,key)
        print("OK", key)
        print("@progress", (i+1)*100//len(keys))


def install_one(root, cache, key):
    name, _, cc = PROFILES[key]
    final = root/"SDK-Selected"
    if final.is_symlink():
        raise ValueError("SDK: path")
    final.mkdir(mode=0o700, exist_ok=True)
    if os.path.lexists(final/name):
        raise FileExistsError(final/name)
    if key == "ARM":
        for tool in ("gcc", "make", "perl", "readelf"):
            if not shutil.which(tool):
                raise FileNotFoundError(tool)
    with tempfile.TemporaryDirectory(dir=root) as staging:
        target = Path(staging)
        unpack(name,target/name,cache)
        compiler = next((target/name).rglob(cc),None)
        if not compiler or not compiler.resolve().is_relative_to(target/name) or not os.access(compiler,os.X_OK):
            raise FileNotFoundError(cc)
        if key == "ARM":
            with tempfile.TemporaryDirectory() as working:
                work = Path(working)
                unpack("OpenSSL",work/"OpenSSL",cache)
                build_ssl(target,work,working,compiler)
        if final.is_symlink() or os.path.lexists(final/name):
            raise FileExistsError(final/name)
        (target/name).rename(final/name)
        print("@tools",final.name)


def build_ssl(target, work, working, compiler):
    env = dict(PATH=str(compiler.parent)+os.pathsep+os.environ["PATH"], HOME=working,
               TMPDIR=working, LC_ALL="C")
    sysroot = Path(
        subprocess.check_output([compiler, "-print-sysroot"], text=True).strip()).resolve(strict=True)
    if not sysroot.is_relative_to(target/"vuplus4k_armv7"):
        raise ValueError(sysroot)
    dest = work/"out"
    src = next((work/"OpenSSL").glob("openssl-*"))
    for step, cmd in enumerate((
        ["./Configure", "linux-armv4", "--cross-compile-prefix="+compiler.name[:-3],
         "--prefix="+str(dest), "--libdir=lib", "shared", "no-tests", "no-docs",
         "no-apps", "no-asm", "no-module", "no-async"],
        ["make", "-j"+str(min(16, os.cpu_count() or 2)), "build_libs"],
        ["make", "install_dev"],
    )):
        subprocess.run(cmd, check=True, env=env, cwd=src)
        print("ARM · OpenSSL", (45, 85, 95)[step], "%")
    shutil.copytree(dest/"include/openssl", sysroot/"usr/include/openssl")
    for library in (dest/"lib").glob("lib*.*"):
        shutil.copy2(library, sysroot/"usr/lib", follow_symlinks=False)
    if not all((sysroot/"usr/lib"/n).is_file() for n in ("libssl.a","libcrypto.a")):
        raise FileNotFoundError("libssl.a")


def install_giga(root, cache=None):
    """Relocate the host loader only inside this fresh SDK, before exposing it."""
    import re
    import sys
    if not hasattr(tarfile, "data_filter"):
        raise RuntimeError("Python tarfile.data_filter")
    with tempfile.TemporaryDirectory(dir=root) as staging:
        stage = Path(staging)
        sdk = stage/GIGA
        unpack(GIGA, sdk, cache or stage)
        compiler = sdk/"bin/arm-oe-linux-gnueabi-gcc"
        info = subprocess.check_output(["readelf", "-Wl", compiler], env=dict(os.environ, LC_ALL="C"))
        old = re.search(rb"interpreter: (.+)/sysroots/", info)[1]
        script = sdk/"relocate_sdk.py"
        script.write_bytes(script.read_bytes().replace(b"##DEFAULT_INSTALL_DIR##", old))
        final = root/("SDK-GB-"+stage.name)
        host = next((sdk/"sysroots").glob("x86_64-*"))
        loader = final/host.relative_to(sdk)/"lib/ld-linux-x86-64.so.2"
        paths = [p for p in host.rglob("*") if not p.is_symlink() and p.is_file() and os.access(p,os.X_OK)]
        for i in range(0,len(paths),80):
            subprocess.run([sys.executable,"-I",script,final,loader,*paths[i:i+80]],check=True)
        if os.path.lexists(final):
            raise FileExistsError(final)
        sdk.rename(final)
        print("@tools", final.name)
