"""Static checks shared by the bootstrap installer and the signed updater."""
import ast
import re
import stat
from pathlib import Path


MAX_MARKER_BYTES = 1024 * 1024
RELEASE_NUMBER = re.compile(r"(?:0|[1-9][0-9]{0,5})(?:\.(?:0|[1-9][0-9]{0,5})){2}")


def check_version_files(marker: str, source: str, expected: str) -> None:
    """Check data only. Do not import or execute a candidate paths.py."""
    if not RELEASE_NUMBER.fullmatch(expected) or marker.strip() != expected:
        raise ValueError("version.txt")
    try:
        tree = ast.parse(source, filename="paths.py")
    except (SyntaxError, RecursionError) as exc:
        raise ValueError("paths.py") from exc
    assignments = [
        node for node in tree.body
        if isinstance(node, ast.Assign) and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "APP_VERSION"
    ]
    writes = [node for node in ast.walk(tree) if isinstance(node, ast.Name)
              and node.id == "APP_VERSION" and isinstance(node.ctx, (ast.Store, ast.Del))]
    if (len(writes) != 1 or len(assignments) != 1
            or not isinstance(assignments[0].value, ast.Constant)
            or assignments[0].value.value != expected):
        raise ValueError("paths.py")


def read_marker(path: Path) -> str:
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_size > MAX_MARKER_BYTES
            or getattr(info, "st_file_attributes", 0) & 0x400):
        raise ValueError(path.name)
    return path.read_text(encoding="utf-8")
