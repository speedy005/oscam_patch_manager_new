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


def unpack(name, dest, cache):
    url, digest = (GIGA_URL, GIGA_SHA) if name == GIGA else ARCHIVES[name]
    archive = cache/url.split("/")[-1]
    print(url)
    if not archive.exists():
        with urllib.request.urlopen(url, timeout=90) as response, archive.open("xb") as out:
            shutil.copyfileobj(response, out)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
        raise ValueError("SHA-256 "+name)
    dest.mkdir()
    with tarfile.open(archive) as package:
        def checked(member, directory):
            if member.issym() and member.name.endswith("/etc/ld.so.cache") and member.linkname.startswith("/"):
                return None
            return tarfile.data_filter(member, directory)
        package.extractall(dest, filter=checked)


def install(root, cache=None):
    if not hasattr(tarfile, "data_filter"):
        raise RuntimeError("Python tarfile.data_filter")
    for tool in ("gcc", "make", "perl", "readelf"):
        if not shutil.which(tool):
            raise FileNotFoundError(tool)
    with tempfile.TemporaryDirectory(dir=root) as staging, tempfile.TemporaryDirectory() as working:
        base, work = Path(staging), Path(working)
        target = base/"sdk"
        target.mkdir()
        for i, name in enumerate(ARCHIVES, 1):
            unpack(name, (work if name == "OpenSSL" else target)/name, cache or work)
            print("@progress", i*10)
        compiler = next((target/"vuplus4k_armv7").rglob("*-gcc"))
        env = dict(PATH=str(compiler.parent)+os.pathsep+os.environ["PATH"], HOME=working,
                   TMPDIR=working, LC_ALL="C")
        sysroot = Path(
            subprocess.check_output([compiler, "-print-sysroot"], text=True).strip()).resolve(strict=True)
        if not sysroot.is_relative_to(target):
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
            print("@progress", (45, 85, 95)[step])
        shutil.copytree(dest/"include/openssl", sysroot/"usr/include/openssl")
        for library in (dest/"lib").glob("lib*.*"):
            shutil.copy2(library, sysroot/"usr/lib", follow_symlinks=False)
        final = root/("SDK-"+base.name)
        if final.exists():
            raise FileExistsError(final)
        target.rename(final)
        print("@tools", final.name)
        print("@progress 100")

GIGA = "cortexa15hf_openpli_scarthgap"
GIGA_URL = BASE+"current/Toolchain-"+GIGA+".tar.xz"
GIGA_SHA = "5367b6421addc22f653d1ed4f095854b0299f056abfc359591db18f6fbee32f0"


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
        if final.exists():
            raise FileExistsError(final)
        sdk.rename(final)
        print("@tools", final.name)
        print("@progress 100")
