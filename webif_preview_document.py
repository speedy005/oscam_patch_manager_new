"""Static demo pages and self-contained CSS for the isolated WebIF renderer."""

from base64 import b64encode
from html import escape
from pathlib import Path, PurePosixPath
import posixpath
import re
from urllib.parse import unquote, urlsplit

from webif_style_texts import text
from webif_style_transfer import MAX_FILE, download, download_blob, read_css

PAGES = ("status", "readers", "services", "config", "logs")
IMAGE_TYPES = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".webp": "image/webp", ".gif": "image/gif", ".svg": "image/svg+xml",
    ".avif": "image/avif", ".ico": "image/x-icon",
}
MAX_ASSETS = 8 * MAX_FILE
CSS_URL = re.compile(
    r'''/\*.*?\*/|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|'''
    r'''(?<![\w-])url\(\s*(?:"(?P<double>(?:\\.|[^"\\])*)"'''
    r'''|'(?P<single>(?:\\.|[^'\\])*)'|(?P<bare>[^\s'")][^)]*))\s*\)''',
    re.IGNORECASE | re.DOTALL,
)
CSS_ESCAPE = re.compile(r"\\(?:([0-9a-f]{1,6})[ \t\r\n\f]?|(\r\n|[\r\n\f])|(.))",
                        re.IGNORECASE)


def as_data(mime, value):
    return f"data:{mime};base64,{b64encode(value).decode('ascii')}"


def _unescape_css(value):
    def decode(match):
        if match[1]:
            number = int(match[1], 16)
            return chr(number) if 0 < number <= 0x10FFFF and not 0xD800 <= number <= 0xDFFF else "\uFFFD"
        return "" if match[2] else match[3]
    return CSS_ESCAPE.sub(decode, value)


def _catalog_asset(path, url):
    if not url.scheme and not url.netloc:
        return posixpath.normpath(
            url.path.lstrip("/") if url.path.startswith("/") else posixpath.join(posixpath.dirname(path), url.path)
        )
    parts = url.path.strip("/").split("/")
    repo = ["speedy005", "speedy_neon_oscam_style-css"]
    if (url.scheme != "https" or parts[:2] != repo or url.username or url.password):
        return None
    if url.netloc == "raw.githubusercontent.com":
        tail = parts[4:] if parts[2:4] == ["refs", "heads"] else parts[2:]
    elif url.netloc == "github.com" and parts[2:3] in (["raw"], ["blob"]):
        tail = parts[5:] if parts[3:5] == ["refs", "heads"] else parts[3:]
    else:
        return None
    # Match the resolved repository path against the verified catalogue tree.
    return "/".join(tail[1:]) if len(tail) >= 2 else None


def preview_css(selection):
    """Fetch selected bytes before rendering, then inline only known image assets."""
    if selection is None:
        return b""
    local = isinstance(selection, Path)
    source = read_css(selection) if local else download(selection)
    root = selection.parent.resolve() if local else None
    assets = {} if local else {asset.path: asset for asset in selection.assets}
    cached = {}
    total = 0

    def inline(match):
        nonlocal total
        reference = next((match[key] for key in ("double", "single", "bare") if match[key] is not None), None)
        if reference is None:
            return match[0]
        reference = _unescape_css(reference.strip())
        if reference.lower().startswith("data:") or reference.startswith("#"):
            return match[0]
        try:
            url = urlsplit(reference)
        except ValueError:
            return 'url("")'
        path = unquote(url.path)
        mime = IMAGE_TYPES.get(PurePosixPath(path).suffix.lower())
        if not mime:
            return 'url("")'
        try:
            if local:
                if url.scheme or url.netloc or path.startswith(("/", "\\")):
                    return 'url("")'
                candidate = (root / path).resolve()
                if not candidate.is_relative_to(root) or not candidate.is_file():
                    return 'url("")'
                key = candidate
                if key not in cached:
                    size = candidate.stat().st_size
                    if size > MAX_FILE or total + size > MAX_ASSETS:
                        return 'url("")'
                    content = candidate.read_bytes()
                    if len(content) != size:
                        return 'url("")'
            else:
                key = _catalog_asset(selection.path, url._replace(path=path))
                asset = assets.get(key)
                if asset is None:
                    return 'url("")'
                if key not in cached:
                    if total + asset.size > MAX_ASSETS:
                        return 'url("")'
                    content = download_blob(asset)
            if key not in cached:
                cached[key] = as_data(mime, content)
                total += len(content)
            return f'url("{cached[key]}")'
        except (OSError, ValueError):
            return 'url("")'

    return CSS_URL.sub(inline, source.decode("utf-8-sig", "replace")).encode("utf-8")


BASE_STYLE = """
body {font: 15px system-ui, sans-serif; color: #172436; background: #e8eef5; margin: 0}
#main, .panel, #statusfooter {margin: 12px auto; width: min(96%, 1280px)}
#mainmenu, .subnav {display: flex; flex-wrap: wrap; gap: .35rem; padding: 0; list-style: none}
#mainmenu li, .subnav li {background: #253953; padding: .6rem .9rem; border-radius: 4px; color: white}
#mainmenu a, .subnav a {color: inherit; text-decoration: none}
#mainmenu .menu_selected {background: #096f90}
#subheadline {padding: .6rem; font-weight: bold; text-align: center}
table {border-collapse: collapse; width: 100%; background: #f7faff}
th, td {padding: .55rem; border: 1px solid #aebccd; text-align: left}
tr:nth-child(even) {background: #dae5ef}
.logbox {background: #111b26; color: #ecf8ff; padding: .8rem; overflow: auto}
.good {color: #16864b} .warning {color: #a95200}
"""


def _table(css_class, identifier, headings, rows):
    header = "".join(f"<th>{escape(value)}</th>" for value in headings)
    body = "".join("<tr>" + "".join(f"<td>{value}</td>" for value in row) + "</tr>" for row in rows)
    return f'<table class="{css_class}" id="{identifier}"><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>'


def _panel(page, tr):
    online = f'<span class="good">{tr("preview_online")}</span>'
    if page == "status":
        return _table("status", "status", (tr("preview_client"), "IP", tr("preview_protocol"), tr("preview_service"), tr("preview_state")), (
            ("dvbapi", "127.0.0.1", "DVBAPI", "Demo HD", online),
            ("local-qa", "192.0.2.14", "CCcam", "Demo News", online),
            ("monitor", "192.0.2.25", "WebIF", "—", "—"),
        )) + '<div class="logbox" id="livelog"><pre id="livelogdata">12:34:01 (webif) HTTP Server running\n12:34:02 (reader) Demo reader ready</pre></div>'
    if page == "readers":
        return _table("readers", "dataTable", (tr("preview_name"), tr("preview_protocol"), tr("preview_state"), tr("preview_groups")), (
            ("demo-local", "internal", online, "1"),
            ("demo-ecmbin", "ecmbin", online, "2"),
            ("demo-emu", "emu", online, "3"),
        ))
    if page == "services":
        return _table("services", "servicesedit", (tr("preview_service"), "CAID", "PROVID", "SRVID"), (
            ("Demo HD", "0D00", "000000", "0001"),
            ("Demo News", "FFFF", "000000", "0002"),
            ("Demo Radio", "FFFF", "000000", "0003"),
        ))
    if page == "config":
        return ('<div id="subnav"><ul class="subnav" id="nav"><li class="configmenu_selected">Global</li>'
                '<li>WebIF</li><li>DVBAPI</li></ul></div>'
                '<table class="config" id="config"><tr><th colspan="2">Logging</th></tr>'
                '<tr><td>Log file</td><td><input value="stdout"></td></tr>'
                '<tr><td>EMM log dir</td><td><input value="/demo/emm"></td></tr>'
                '<tr><td>ECM/CW log dir</td><td><input value="/demo/ecm"></td></tr>'
                '<tr><td>http_prepend_embedded_css</td><td><input type="checkbox" checked></td></tr>'
                '</table>')
    return ('<div class="logbox" id="livelog"><pre id="livelogdata">'
            '12:34:01 00000000 s (main) Demo session started\n'
            '12:34:02 00000000 h (webif) HTTP Server running\n'
            '12:34:03 00000000 r (reader) Demo reader ready\n'
            '<span class="warning">12:34:04 00000000 c (client) Demo timeout</span>\n'
            '<span class="good">12:34:05 00000000 c (client) Demo request accepted</span></pre></div>')


def preview_document(language, page):
    if page not in PAGES:
        raise ValueError(f"Unknown preview page: {page}")

    def tr(key):
        return escape(text(language, key))

    menu = "".join(f'<li class="{"menu_selected" if item == page else ""}">'
                   f'<a href="#{item}">{tr("preview_" + item)}</a></li>' for item in PAGES)
    return f'''<!doctype html>
<html lang="{escape("el" if language == "gr" else language, quote=True)}">
<head>
<meta charset="UTF-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'none';
style-src 'self' 'unsafe-inline' data:; img-src data:; font-src data:; connect-src 'none'; object-src 'none';
frame-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{tr("preview")}</title>
<style>{BASE_STYLE}</style>
<link rel="stylesheet" href="style.css">
</head>
<body><div id="wrapper"><div id="content">
<div id="main"><ul id="mainmenu">{menu}</ul></div>
<table class="status" id="subheadline"><tr><td class="subheadline">OSCam 2.26.12-r12049</td></tr></table>
<div class="panel"><h1>{tr("preview_" + page)}</h1>{_panel(page, tr)}</div>
<div id="statusfooter">{tr("preview_sample")}</div></div></div></body></html>'''
