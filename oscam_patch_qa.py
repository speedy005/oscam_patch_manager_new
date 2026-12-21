"""Fail closed before replacing an EMU patch. No receiver or upload actions."""
import hashlib
import io
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile

from oscam_revision import message
from oscam_feature_guard import InventoryError, check_inventory

LOG_FIELDS = ("ecmcwlogdir", "record_ecm_start_byte", "record_ecm_end_byte",
              "ecmbin_folder", "ecmbin_start_byte", "ecmbin_end_byte")
FEATURES = {
    "TVCAS/Conax": {
        "module-emulator-osemu.c": ("module-emulator-tvcas.h", "conax_ecm(", "ConaxKeys"),
        "module-emulator-tvcas.c": ("conax_ecm(",),
        "Makefile": ("module-emulator-tvcas.c", "reader-conax.c", "oscam-ecm-logging.c"),
    },
    "CCcam.cfg": {
        "oscam-config-reader.c": ("cccam_cfg_import_line(",),
        "oscam-config-global.c": ('"cccam_cfg_enabled"', '"cccam_cfg_path"',
                                 '"cccam_cfg_reconnect_delay"', '"cccam_cfg_reconnect_attempts"'),
        "module-webif.c": ('"CCcam.cfg"', "FTYPE_CCCAMCFG", "cccam_cfg_authenticated"),
    },
    "ECM/CW + ECMBIN + EMM": {
        "oscam-config-global.c": tuple('"' + field + '"' for field in (*LOG_FIELDS, "emmlogdir")),
        "webif/config/global.html": tuple('name="' + field + '"' for field in LOG_FIELDS),
        "module-webif.c": ("ECMCWLOGDIR", "RECORDECMSTART", "RECORDECMEND", "ECMBINFOLDER",
                           "ECMBINSTART", "ECMBINEND", "ecm_logging_activate(", "IC_ecmbin_local"),
        "oscam-ecm.c": ("ecm_logging_record(",),
        "oscam-ecm-logging.c": ("ecmbin_do_ecm(", "ecm_logging_record("),
        "oscam-config-reader.c": ("ecmbin_reload(",),
        "webif/pages_index.txt": ("images/IC_ecmbin_local.tpl",),
    },
}


def check_selected_header(data, variant, version, css, base, globals_header):
    """Match the generated header against the selected job and actual source."""
    from patch_format import published_patch_version
    expected = {"standard": 802, "speedy-802": 802, "speedy-803": 803}
    release, number = published_patch_version(data)
    versions = re.findall(rb'(?m)^#define[ \t]+CS_VERSION[ \t]+"([^"]+)"', globals_header)
    lines = data.partition(b"\ndiff --git ")[0].splitlines()
    if (expected.get(variant) != version or number != version or len(versions) != 1
            or release != versions[0].decode("ascii") + "-" + str(version)
            or (variant == "standard" and css is not None)):
        raise ValueError("EMU_VERSION / CS_VERSION")
    for field, value in (("variant", variant), ("base commit", base),
                         ("webif design", "custom" if css is not None else "original")):
        prefix = ("patch " + field + ": ").encode()
        if [line for line in lines if line.startswith(prefix)] != [prefix + value.encode()]:
            raise ValueError(field)


def check_features(read, version, css=None, *, variant=None):
    if version not in (802, 803):
        raise ValueError("EMU")
    found = re.findall(rb"(?m)^[ \t]*#[ \t]*define[ \t]+EMU_VERSION[ \t]+(\d+)[ \t]*\r?$",
                       read("module-emulator-osemu.h"))
    if found != [str(version).encode()]:
        raise ValueError("EMU_VERSION")
    if variant in ("standard", "speedy-802"):
        if version != 802 or b"module-emulator-tvcas" in read("Makefile") or b"ConaxKeys" in read("module-emulator-osemu.c"):
            raise ValueError("EMU 802 / TVCAS")
    if variant == "standard":
        for name, marker in (("Makefile", b"oscam-ecm-logging.c"),
                             ("oscam-config-reader.c", b"cccam_cfg_import_line(")):
            if marker in read(name):
                raise ValueError(name)
        for marker in (b"webif_wait", b"webif_remaining_ms", b"webif_ssl_accept"):
            if marker not in read("module-webif.c"):
                raise ValueError("TLS / module-webif.c")
    else:
        _check_addons(read, variant)
    if css is not None:
        _check_css(read, css)


def _check_addons(read, variant):
    for group, files in FEATURES.items():
        if group == "TVCAS/Conax" and variant == "speedy-802":
            if not all(name in read("Makefile") for name in (b"reader-conax.c", b"oscam-ecm-logging.c")):
                raise ValueError("Makefile")
            continue
        for file, markers in files.items():
            body = read(file)
            missing = [m for m in markers if m.encode() not in body]
            if missing:
                raise ValueError(f"{group} / {file} / {', '.join(missing)}")
    if hashlib.sha256(read("webif/images/IC_ecmbin_local.tpl")).hexdigest() != (
            "17dfbfae4462cd6d538d3a36dccdae6ff202f9a349b69a125e09ac72f6e5049e"):
        raise ValueError("IC_ecmbin_local.tpl")


def _check_css(read, css):
    files = re.findall(rb"(?m)^CSS[ \t]+([^\s]+)[ \t]*\r?$", read("webif/pages_index.txt"))
    if len(files) != 1 or read("webif/" + files[0].decode()) != css:
        raise ValueError("WebIF CSS")


def checked_archive(run, tree, version, css, *, base=None, mirror_source=None, variant=None):
    """Package verified blobs, preserving executable bits and omitting only the wiki gitlink."""
    entries = {}
    verified = {}
    for entry in run("ls-tree", "-rz", tree).split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        mode, kind, oid = meta.split()
        name = name.decode("utf-8")
        if kind == b"commit" and mode == b"160000" and name == "wiki":
            continue
        if mode not in (b"100644", b"100755") or kind != b"blob":
            raise ValueError(name)
        entries[name] = (oid, mode == b"100755")
    # git archive can silently omit or substitute paths via export attributes.
    # Do not let the system or user checkout policy rewrite LF on export.
    # Keep validating every exported byte against its original blob below.
    archive = run("-c", "core.autocrlf=false", "-c", "core.eol=lf",
                  "archive", "--format=tar", tree)
    result = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(archive)) as src, \
            tarfile.open(fileobj=result, mode="w") as dst:
        for member in src:
            if member.isdir():
                continue
            if not member.isreg() or member.name not in entries:
                raise ValueError(member.name)
            data = src.extractfile(member).read()
            oid, executable = entries.pop(member.name)
            if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest().encode() != oid:
                raise ValueError(member.name)
            verified[member.name] = ("100755" if executable else "100644", data)
            info = tarfile.TarInfo(member.name)
            info.mode = 0o755 if executable else 0o644
            info.size = len(data)
            dst.addfile(info, io.BytesIO(data))
    if entries:
        raise ValueError("Missing source files: " + str(sorted(entries)[:4]))
    if variant is not None and base is not None:
        import oscam_upstream_replay as replay
        if base not in replay.PINS:
            # Compare a separate inventory with the approved parent. The
            # archive compiled below always contains the current Git blobs.
            verified = replay.parent_inventory(verified, replay.reader_update(run, base))
            base = replay.R12081
    if variant in ("standard", "speedy-802"):
        from oscam_mirror import check_variant_files
        check_variant_files(verified, variant, version, css, base, mirror_source)
    else:
        check_inventory(verified, version, css, base=base, mirror_source=mirror_source)
    return result.getvalue()


def compile_candidate(archive):
    if os.name != "nt":
        from oscam_build_probe import compile_tree
        return compile_tree(archive)
    # Pass bytes to WSL, never interpolate paths or data into a shell command.
    probe = Path(__file__).with_name("oscam_build_probe.py").read_text(encoding="utf-8")
    exe = Path(os.environ["SystemRoot"]) / "System32" / "wsl.exe"
    result = subprocess.run([str(exe), "--exec", "python3", "-IB", "-c", probe],
                            input=archive, capture_output=True, timeout=660)
    digest = result.stdout.decode("ascii", "replace").strip()
    if result.returncode or not re.fullmatch("[a-f0-9]{64}", digest):
        log = result.stderr.decode(errors="replace")
        raise RuntimeError("WSL / make " + log.rsplit("RuntimeError: ", 1)[-1][:1800])
    return digest


def trial(repo, git, base, expected, patch, version, css=None, *, mirror_source=None, variant=None):
    """Reapply to the exact base, compare trees and undo in a disposable index."""
    if not all(re.fullmatch("[a-f0-9]{40}", oid) for oid in (base, expected)):
        raise ValueError("Git ID")
    env = {k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_NO_REPLACE_OBJECTS="1", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    with tempfile.TemporaryDirectory(prefix="oscam-check-") as scratch:
        def run(*args, data=None, cwd=scratch):
            proc = subprocess.run([git, *args], cwd=cwd, input=data, capture_output=True,
                                  env=env, timeout=90)
            if proc.returncode:
                raise RuntimeError(proc.stderr.decode(errors="replace")[-1200:])
            return proc.stdout
        run("init", "--bare", "--quiet", "--template=", "--object-format=sha1")
        obj = run("rev-parse", "--path-format=absolute", "--git-path", "objects", cwd=repo).strip()
        if b"\n" in obj or b"\r" in obj:
            raise ValueError("objects")
        Path(scratch,"objects/info/alternates").write_bytes(obj+b"\n")
        original = run("rev-parse","--verify",base+"^{tree}").strip()
        import oscam_r12076 as current
        from oscam_replay_pins import PINS
        if base in PINS and original.decode() != PINS[base]["tree"]:
            raise ValueError("r12076 / source tree")
        run("read-tree", base)
        run("apply", "--cached", "--binary", "--whitespace=nowarn", "-", data=patch)
        if run("write-tree").strip() != expected.encode():
            raise ValueError("Git target tree")
        checked_tree, reference = expected, base
        if variant is not None and base not in PINS:
            import oscam_upstream_replay as replay
            changes = replay.reader_update(run, base)
            checked_tree = replay.transfer_tree(run, expected, changes, reverse=True)
            reference = replay.R12081
            run("read-tree", expected)
        if variant in ("standard", "speedy-802"):
            import oscam_mirror as mirror
            mirror.check_variant_output(run, checked_tree, variant, version, css, reference, mirror_source)
        elif mirror_source is not None:
            import oscam_mirror as mirror
            mirror.require(mirror_source == mirror.EMU, "EMU commit")
            mirror.check_output(run, checked_tree, version, css, reference)
        elif reference in PINS:
            current.check_output(run, checked_tree, version, css, reference)
        check_features(lambda name: run("show", expected+":"+name), version, css, variant=variant)
        run("apply", "--cached", "--binary", "--reverse", "--whitespace=nowarn", "-", data=patch)
        if run("write-tree").strip() != original:
            raise ValueError("Git reverse tree")
        archive = checked_archive(run, expected, version, css, base=base, mirror_source=mirror_source, variant=variant)
    return compile_candidate(archive)


def allowed_sources(stream, emu, branch):
    from oscam_source_integration import OSCAM_UPSTREAMS
    allowed = {
        "https://github.com/speedy005/oscam-emu": ("master", "emu-802", "emu-803"),
        "https://github.com/oscam-mirror/oscam-emu": ("master",),
    }
    def canonical(url):
        return url.rstrip("/").lower().removesuffix(".git")
    return (canonical(stream) in {canonical(x) for x in OSCAM_UPSTREAMS}
            and branch in allowed.get(canonical(emu), ()))


def snapshot(path):
    p = Path(path)
    if p.is_symlink() or (p.exists() and not p.is_file()):
        raise ValueError(p.name)
    return hashlib.sha256(p.read_bytes()).digest() if p.exists() else None


def verify_candidate(repo, git, base, expected, patch, version, css, language, target,
                     previous, resolve, emu_head, selected_emu, log, *, mirror_source=None,
                     build_service=None, approved=False, variant=None):
    from oscam_revision import error_kind
    from oscam_source_integration import IntegrationError
    try:
        log(message(language, "build"))
        if mirror_source is not None and selected_emu != mirror_source:
            raise ValueError("Mirror source mismatch")
        if build_service is None:
            from build_service import OSCamBuildService
            from functools import partial
            build_service = (OSCamBuildService(trial=partial(trial, variant=variant))
                             if variant is not None else OSCamBuildService())
        result = build_service.run_gui_confirmed(
            repo, git, base, expected, patch, version, css, mirror_source,
            approved=approved,
        )
        binary = result["binary_sha256"]
    except InventoryError as exc:
        raise RuntimeError(message(language, "inventory") + " · " + str(exc)) from exc
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError, tarfile.TarError) as exc:
        raise RuntimeError(message(language, "failed") + " · " + str(exc)) from exc
    log("[QA] EMU %s · ELF SHA256 %s" % (version, binary))
    try:
        final = resolve()
        head = emu_head()
    except (IntegrationError, OSError, subprocess.SubprocessError, RuntimeError) as exc:
        kind = error_kind(exc)
        detail = "\n" + str(exc) if kind == "sync_pending" else ""
        raise RuntimeError(message(language, kind) + detail) from exc
    if (final != base or head != selected_emu or snapshot(target) != previous):
        raise RuntimeError(message(language, "changed"))


def replace_candidate(target, staged, data, previous, previous_alt, language):
    """Replace only after validation, including a rollback of .alt on final rename failure."""
    import shutil
    target, staged = Path(target), Path(staged)
    alt = target.with_name(target.name + ".alt")
    backup = staged.with_name("previous.patch")
    saved_alt = staged.with_name("previous.alt")

    def unchanged():
        if (snapshot(target) != previous or snapshot(alt) != previous_alt or
                staged.is_symlink() or staged.read_bytes() != data):
            raise RuntimeError(message(language, "changed"))

    unchanged()
    if previous is None:
        os.replace(staged, target)
        return
    shutil.copy2(target, backup)
    if previous_alt is not None:
        shutil.copy2(alt, saved_alt)
    if snapshot(backup) != previous or snapshot(saved_alt) != previous_alt:
        raise RuntimeError(message(language, "changed"))
    unchanged()
    os.replace(backup, alt)
    try:
        os.replace(staged, target)
    except OSError:
        if previous_alt is None:
            alt.unlink()
        else:
            os.replace(saved_alt, alt)
        raise
