"""Standalone Linux/WSL worker. Inputs are trusted local source trees, never receiver files."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import zipfile
from urllib.error import URLError

TARGETS = {"ARM": ("arm-linux-gnueabihf", 40), "Mipsel": ("mipsel-linux-gnu", 8),
           "SH4": ("sh4-linux-gnu", 42)}
VARIANTS = [f"{arch}-{mode}" for arch in TARGETS for mode in ("Static", "Non-Static")]


def inspect_source(root):
    if not (root/"Makefile").is_file():
        raise ValueError("Makefile")
    def version(filename, macro):
        path = root/filename
        if not path.is_file():
            return "?"
        match = re.search(r'^\s*#define\s+' + macro + r'\s+"?([0-9.-]+)', path.read_text(errors="replace"), re.M)
        return match[1] if match else "?"
    return version("globals.h", "CS_VERSION"), version("module-emulator-osemu.h", "EMU_VERSION")


def verify(binary, arch, static):
    if binary.is_symlink() or not binary.is_file():
        raise ValueError(binary)
    with binary.open("rb") as stream:
        header = stream.read(52)
    if header[:6] != b"\x7fELF\x01\x01" or int.from_bytes(header[18:20], "little") != TARGETS[arch][1]:
        raise ValueError(f"ELF32 LE / {arch}")
    info = subprocess.check_output(["readelf", "-W", "-h", "-A", "-l", "-d", binary], env=dict(os.environ, LC_ALL="C"))
    if static == (b"INTERP" in info or b"(NEEDED)" in info) or (not static and b"INTERP" not in info):
        raise ValueError(f"ELF {arch} static={static}")
    abi = {"ARM": (b"Version5 EABI", b"hard-float ABI", b"Tag_CPU_arch: v7"),
           "Mipsel": (b"o32",), "SH4": (b"sh4",)}[arch]
    if not all(token in info for token in abi):
        raise ValueError(f"{arch} ABI")
    print(arch, "ELF32 LE", "Static" if static else "Non-Static",
          hashlib.sha256(binary.read_bytes()).hexdigest())


GIGA_VARIANT = "GigaBlue-Non-Static"


def giga_compiler(folder):
    if folder:
        for directory in (folder, *folder.glob("SDK-GB-*")):
            cc = directory/"bin/arm-oe-linux-gnueabi-gcc"
            if cc.is_file() and (directory/"sysroots").is_dir():
                return cc
    return None


def find_tools(folder):
    result = {}
    if folder:
        for path in folder.rglob("*-gcc"):
            if "arm-oe-" in path.name or not path.is_file() or not os.access(path, os.X_OK):
                continue
            for arch, (triplet, _) in TARGETS.items():
                if path.name.startswith(("arm" if arch=="ARM" else triplet.split("-")[0]+"-")):
                    result.setdefault(arch, path)
    profiles = {"ARM": "armv7-vuplus4k-linux-gnueabihf", "Mipsel": "mipsel-openpli40-linux-gnu",
                "SH4": "sh4-streamboard-linux-gnu"}
    for arch, (triplet, _) in TARGETS.items():
        for prefix in (profiles[arch], triplet):
            path = shutil.which(prefix+"-gcc")
            if path:
                result.setdefault(arch, Path(path))
        print(arch, result.get(arch, "—"))
    return result


def compile_one(src, compiler, dest, variant, progress):
    arch, mode = variant.split("-", 1)
    giga = variant == GIGA_VARIANT
    if giga:
        arch = "ARM"
    static = mode == "Static"
    prefix = compiler.name[:-3]
    if not re.fullmatch(r"[a-zA-Z0-9_.+-]+-", prefix):
        raise ValueError(prefix)
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        if base.is_relative_to(src):
            raise ValueError(src)
        work = base/"src"
        def copy(a, b):
            a, b = Path(a), Path(b)
            if not a.is_file():
                raise ValueError(a)
            data = a.read_bytes()
            if b"\0" not in data:
                data = data.replace(b"\r\n", b"\n")
            b.write_bytes(data)
            if a.suffix == ".sh" or os.access(a, os.X_OK):
                b.chmod(0o755)
            return b
        shutil.copytree(src, work, copy_function=copy, symlinks=True,
                        ignore=shutil.ignore_patterns(".git", "build", ".build*", "Distribution", "*.o", "*.key", "*.Key", "*.pem"))
        for p in work.rglob("*"):
            if p.is_symlink() and not p.resolve().is_relative_to(work):
                raise ValueError(p)
        if re.search(rb"^\s*#define\s+WITH_SIGNING\b", (work/"config.h").read_bytes(), re.M):
            raise ValueError("WITH_SIGNING")
        output = "Distribution/oscam"
        (work/output).parent.mkdir(exist_ok=True)
        env = dict(PATH=str(compiler.parent)+os.pathsep+os.environ["PATH"], HOME=tmp,
                   TMPDIR=tmp, LC_ALL="C", GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="",
                   GIT_CEILING_DIRECTORIES=tmp)
        args = ["make", "-j"+str(min(os.cpu_count() or 2, 12)), "CROSS="+prefix,
                "OSCAM_BIN="+output, "EXTRA_CFLAGS=-std=gnu99", "EXTRA_LDFLAGS="+("-static" if static else ""), "all"]
        if giga:
            sysroot = next((compiler.parent.parent/"sysroots").glob("cortexa15hf-*"))
            (work/"target-sdk").symlink_to(sysroot, target_is_directory=True)
            flags = "--sysroot="+str(work/"target-sdk")+" -mfpu=neon-vfpv4 -mfloat-abi=hard -mcpu=cortex-a15"
            args[-3:-1] = ["EXTRA_CFLAGS="+flags, "EXTRA_LDFLAGS="+flags]
        progress(20)
        subprocess.run(args, cwd=work, env=env, check=True)
        progress(90)
        binary = work/output
        verify(binary, arch, static)
        shutil.copy2(binary, dest/("oscam-"+variant))


def translate(value):
    if os.name == "nt":
        return Path(value).resolve(strict=True)
    if re.match(r"^[A-Za-z]:[\\/]", value) or value.startswith("\\\\"):
        value = subprocess.check_output(["wslpath", "-a", value], text=True).strip()
    return Path(value).resolve(strict=True)


def report_error(error, variant=""):
    """Keep translated text in the UI and pass through paths and tool identifiers."""
    detail = str(error)
    key = "failed"
    if isinstance(error, URLError):
        key = "download"
    elif isinstance(error, FileExistsError):
        key, detail = "exists", error.filename or detail
    elif isinstance(error, FileNotFoundError) or detail == "Makefile":
        key, detail = "missing", getattr(error, "filename", None) or detail
    elif isinstance(error, KeyError):
        key, detail = "compiler", ""
    elif isinstance(error, subprocess.CalledProcessError):
        detail = f"{error.cmd[0]} ({error.returncode})"
    elif detail.startswith("Workspace: "):
        key, detail = "empty", detail[11:]
    elif detail.startswith("workspace / "):
        key, detail = "folders", ""
    elif detail.startswith("SDK: "):
        key, detail = "select_sdk", detail[5:]
    elif detail.startswith("SHA-256 "):
        key, detail = "checksum", detail[8:]
    elif detail.startswith("ELF") or detail.endswith(" ABI"):
        key, detail = "invalid_binary", ""
    print("@error", key, variant or "-", detail)


def run(action, workspace, source, tools):
    folder = translate(tools) if tools and action != "install" else None
    if action == GIGA_VARIANT:
        compiler = giga_compiler(folder) or giga_compiler(translate(workspace))
        if not compiler:
            raise FileNotFoundError("GigaBlue · cortexa15hf_openpli_scarthgap")
    if workspace and not folder and action not in (GIGA_VARIANT,"install","install_giga"):
        candidates = [p for p in translate(workspace).glob("SDK-*") if p.is_dir() and not p.is_symlink() and not p.name.startswith("SDK-GB-") and p.name != "SDK-Cache"]
        if len(candidates) == 1:
            folder = candidates[0]
        elif len(candidates) > 1:
            raise ValueError("SDK: "+", ".join(p.name for p in candidates))
    if action == "check":
        find_tools(folder)
        print("GigaBlue", giga_compiler(folder) or (workspace and giga_compiler(translate(workspace))) or "—")
        if source:
            print("OSCam / EMU", *inspect_source(translate(source)))
        return
    root = translate(workspace)
    # Never place output inside a populated installation or source tree.
    if any(p.is_symlink() or not p.is_dir() or not p.name.startswith(("SDK-", "Binaries-"))
           for p in root.iterdir() if not (p.name.startswith("Binaries-") and p.suffix==".zip" and p.is_file())):
        raise ValueError("Workspace: "+str(root))
    if action == "install_giga":
        from multi_setup import install
        install(root, keys=["GigaBlue"])
        return
    if action == "install":
        from multi_setup import install
        install(root, keys=tools.split(","))
        return
    src = translate(source)
    if folder and (root == folder or root.is_relative_to(folder)):
        raise ValueError("workspace / SDK")
    if root.is_relative_to(src) or src.is_relative_to(root):
        raise ValueError("workspace / source")
    print("OSCam / EMU", *inspect_source(src))
    compilers = {"GigaBlue": compiler} if action == GIGA_VARIANT else find_tools(folder)
    jobs = VARIANTS if action == "all" else [action]
    if not set(jobs) <= set(VARIANTS+[GIGA_VARIANT]):
        raise ValueError(action)
    dest = Path(tempfile.mkdtemp(prefix="Binaries-", dir=root))
    print("@output", dest.name)
    failures = []
    for i, variant in enumerate(jobs, 1):
        try:
            print(">>>", variant)
            def progress(step):
                print("@progress", ((i-1)*100+step)//len(jobs))
            compile_one(src, compilers[variant.split("-")[0]], dest, variant, progress)
            print("OK", variant)
        except (KeyError, OSError, ValueError, subprocess.CalledProcessError) as error:
            report_error(error, variant)
            failures.append(variant)
        print("@progress", i*100//len(jobs))
    if failures:
        raise RuntimeError(failures)


def export(folder, target):
    files = [folder/("oscam-"+name) for name in VARIANTS+[GIGA_VARIANT]]
    files = [p for p in files if p.is_file() and not p.is_symlink()]
    if not files:
        raise ValueError(folder)
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED) as archive:
        for p in files:
            meta = zipfile.ZipInfo.from_file(p, p.name)
            meta.create_system = 3
            meta.external_attr = 0o100755 << 16
            archive.writestr(meta, p.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    if os.getpgrp() != os.getpid():
        os.setpgid(0, 0)
    def terminate(*_):
        raise SystemExit(130)
    signal.signal(signal.SIGTERM, terminate)
    def cancel():
        if os.read(0, 64).strip() == b"cancel":
            os.killpg(os.getpid(), signal.SIGTERM)
    threading.Thread(target=cancel, daemon=True).start()
    try:
        run(*[arg if arg != "-" else "" for arg in sys.argv[1:]])
    except Exception as error:
        # Individual variant failures were already reported inside the queue.
        if not (isinstance(error, RuntimeError) and error.args and isinstance(error.args[0], list)):
            report_error(error)
        sys.exit(1)
