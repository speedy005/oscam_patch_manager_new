"""Resolve a selected WebIF style and embed it in an isolated patch worktree."""

from pathlib import Path, PurePosixPath
import re

from webif_style_transfer import StyleError, catalogue, css_name, download, read_css


def selected_patch_style(settings):
    if settings.get("patch_design") is not True:
        return None
    style = settings.get("style", {"kind": "original"})
    if not isinstance(style, dict):
        raise StyleError("patch_css_unavailable")
    if style.get("kind") == "original":
        return None
    path = style.get("path")
    if not isinstance(path, str) or not path:
        raise StyleError("patch_css_unavailable")
    if style.get("kind") == "local":
        try:
            css_name(Path(path).name)
            return read_css(Path(path))
        except OSError as error:
            raise StyleError("patch_css_unavailable") from error
    if style.get("kind") == "github":
        matches = [item for item in catalogue() if item.path == path]
        if len(matches) == 1:
            return download(matches[0])
    raise StyleError("patch_css_unavailable")


def embed_patch_style(worktree, css):
    """Update the CSS named by the WebIF build index in a disposable worktree."""
    root = Path(worktree).resolve(strict=True)
    webif = root / "webif"
    index = webif / "pages_index.txt"
    if webif.is_symlink() or index.is_symlink() or not index.is_file():
        raise StyleError("patch_css_target")
    matches = re.findall(rb"(?m)^CSS[ \t]+([^\s]+)[ \t]*\r?$", index.read_bytes())
    if len(matches) != 1:
        raise StyleError("patch_css_target")
    name = PurePosixPath(matches[0].decode("utf-8"))
    if name.is_absolute() or ".." in name.parts or "\\" in str(name) or ":" in str(name):
        raise StyleError("patch_css_target")
    css_name(name.name)
    target = webif.joinpath(*name.parts)
    if target.resolve() != target or not target.is_file():
        raise StyleError("patch_css_target")
    target.write_bytes(css)
    return target.relative_to(root).as_posix()
