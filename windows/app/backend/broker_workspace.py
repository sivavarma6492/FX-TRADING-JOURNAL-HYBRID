"""Isolated broker-terminal document. No credentials, market data, or order proxy.
The remote provider retains control of login, session, order entry and framing policy.
"""
import html
import re
from urllib.parse import urlsplit

_HOST = re.compile(r"(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$", re.I)
_PATH = re.compile(r"/[a-zA-Z0-9/._~%+\-]*$")

def validate_terminal_url(value: str) -> tuple[str, str]:
    if not isinstance(value, str) or not 1 <= len(value) <= 1024 or any(ord(c) <= 32 or ord(c) >= 127 for c in value):
        raise ValueError("Enter a public HTTPS broker terminal URL.")
    try:
        u = urlsplit(value)
        host = u.hostname or ""
        if (u.scheme != "https" or not _HOST.fullmatch(host) or
            host.endswith((".localhost", ".local", ".internal", ".lan", ".home", ".onion")) or
            u.netloc.lower() != host or u.query or u.fragment or
            not _PATH.fullmatch(u.path or "/") or "%" in u.path):
            raise ValueError()
    except (ValueError, UnicodeError):
        raise ValueError("Use a public HTTPS terminal address without passwords, tokens, query strings or fragments.") from None
    origin = "https://" + host
    return origin + (u.path or "/"), origin

def document(value: str, journal_origin: str):
    url, origin = validate_terminal_url(value)
    # No scripts or privileged interfaces in this outer document. No network
    # fetching by the journal. The browser enforces both the exact origin and
    # the provider's own framing/cookie policy; never strip those headers.
    body = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Official broker terminal</title><style>
html,body{height:100%%;margin:0;background:#18202e}iframe{border:0;display:block;width:100%%;height:100%%}
</style></head><body><iframe title="Official broker login and trading"
sandbox="allow-scripts allow-forms allow-same-origin allow-popups"
referrerpolicy="no-referrer" allow="fullscreen" src="%s"></iframe></body></html>""" % html.escape(url, quote=True)
    headers = {
        "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; frame-src " + origin + "; frame-ancestors " + journal_origin + "; base-uri 'none'; form-action 'none'; object-src 'none'",
        "Cache-Control": "no-store",
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
        "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=()",
    }
    return body, headers
