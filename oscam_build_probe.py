"""One disposable Linux/WSL test compilation. Never run the resulting OSCam."""
from pathlib import Path
import hashlib
import io
import os
import signal
import stat
import subprocess
import sys
import tarfile
import tempfile


def compile_tree(archive):
    with tempfile.TemporaryDirectory(prefix="oscam-trial-") as tmp:
        root = Path(tmp)
        with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tar:
            for entry in tar:
                dest = root / entry.name
                if (not entry.isreg() or entry.name.startswith("/") or "\\" in entry.name
                        or ".." in Path(entry.name).parts or ".git" in Path(entry.name).parts):
                    raise ValueError("Invalid source entry")
                dest.parent.mkdir(parents=True, exist_ok=True)
                with dest.open("xb") as target:
                    target.write(tar.extractfile(entry).read())
                dest.chmod(0o755 if entry.mode & 0o111 else 0o644)
        out = root / "Distribution" / "oscam-trial"
        if out.exists() or out.with_suffix(".debug").exists():
            raise ValueError("Unexpected build output in source")
        env = dict(PATH="/usr/bin:/bin", HOME=tmp, TMPDIR=tmp, LC_ALL="C",
                   GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="",
                   GIT_CEILING_DIRECTORIES=str(root.parent))
        with tempfile.TemporaryFile() as logs:
            task = subprocess.Popen(
                ["make", "-j1", "OSCAM_BIN=Distribution/oscam-trial", "all"],
                cwd=root, env=env, start_new_session=True,
                stdin=subprocess.DEVNULL, stdout=logs, stderr=subprocess.STDOUT,
            )
            try:
                code = task.wait(timeout=600)
            except BaseException:
                try:
                    os.killpg(task.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                task.wait()
                raise
            if code:
                logs.seek(max(0, logs.tell()-65536))
                lines = logs.read().decode("utf-8", "replace").splitlines()
                errors = [line for line in lines if any(token in line.lower() for token in
                          ("error:", "undefined reference", "cannot find", "no rule to make", "***"))]
                detail = (errors or lines or ["make"])[0][:300]
                raise RuntimeError("make (%d) · %s\n%s" % (code, detail, "\n".join(lines[-12:])[-1400:]))
        if (out.resolve() != out or not stat.S_ISREG(out.lstat().st_mode)
                or not os.access(out, os.X_OK) or out.stat().st_size < 64):
            raise ValueError("Missing test binary")
        binary = out.read_bytes()
        if not binary.startswith(b"\x7fELF"):
            raise ValueError("Invalid test binary")
        return hashlib.sha256(binary).hexdigest()


if __name__ == "__main__":
    print(compile_tree(sys.stdin.buffer.read()))
