"""Remove credentials before rendering console messages or recording events."""
import re
from urllib.parse import quote

MASK = "[***]"
KEY = r"(?:[\w.-]*?(?:password|passphrase|passwd|passwort|pwd|token|secret|api[ _-]?(?:key|schlüssel)|access[_-]?key|private[_-]?key|credentials?|authorization|cookie|signature|user[_-]?name|benutzername|session[_-]?id|client[_-]?secret|passcode|parola|kullanıcı adı|nome utente|όνομα χρήστη|użytkownik)|login|user|auth|key|sig|пароль|şifre|hasło|κωδικός)"
FIELD = re.compile(rf"""(?i)(?<!\w)({KEY}["']?\s*(?:[:=]|\s+is\s+)\s*)[^\r\n<]*""")
OPTION = re.compile(rf"(?i)(--{KEY}\s+|(?<!\S)-u\s+|\b(?:basic|bearer)\s+)[^\r\n<]+")
USERINFO = re.compile(r"(?i)((?:\b[a-z][a-z0-9+.-]*:)?//)[^/\s<>]*@")
TOKEN = re.compile(r"(?i)\b(?:gh[pousr]_|github_pat_|glpat-|sk-|AIza|xox[baprs]-)[\w.-]+|\beyJ[\w-]+\.[\w-]+\.[\w-]+")
INCOMPLETE_URL = re.compile(r"(?i)(https?://)[^/\s@<>:]+:(?![0-9]+(?:[/\s]|$))[^/\s@<>]*$")
PRIVATE = re.compile(r"-----BEGIN [^-]*PRIVATE KEY-----.*?(?:-----END [^-]*PRIVATE KEY-----|\Z)", re.S)


def _configured_values(config):
    if not isinstance(config, dict):
        return
    for name, value in config.items():
        if isinstance(value, dict):
            yield from _configured_values(value)
        elif isinstance(value, str) and value and re.fullmatch(KEY, str(name), re.I):
            yield value
            yield quote(value, safe="")


def scrub(value, config=None):
    text = PRIVATE.sub(MASK, str(value))
    for secret in sorted(set(_configured_values(config)), key=len, reverse=True):
        text = text.replace(secret, MASK)
    text = INCOMPLETE_URL.sub(r"\1" + MASK, text)
    text = USERINFO.sub(r"\1" + MASK + "@", text)
    text = OPTION.sub(r"\1" + MASK, text)
    return TOKEN.sub(MASK, FIELD.sub(r"\1" + MASK, text))


# Remove display formatting only. Never feed untrusted terminal data to Qt's HTML renderer.
_FORMAT = re.compile(r"(?i)</?(span|div|p|font|strong|b|em|i|u|br|center|small|big|pre|code|h[1-6]|a)(?:\s+[^<>]*)?\s*/?>")
_ENCODED = re.compile(r"(?i)&lt;(/?(?:span|div|p|font|strong|b|em|i|u|br|center|small|big|pre|code|h[1-6]|a)(?:\s+[^<>]*?)?\s*/?)&gt;")


def console_text(value):
    from html import unescape
    text=str(value)
    if '<' not in text and '&lt;' not in text:
        return text
    def replace(match):
        if match[1].lower()=='br' or (match[0].startswith('</') and match[1].lower() in ('p','div','pre','center')):
            return '\n'
        return ''
    text=_ENCODED.sub(lambda m:'<'+m[1]+'>',text)
    plain,count=_FORMAT.subn(replace,text)
    if not count:
        return text
    return unescape(plain)
