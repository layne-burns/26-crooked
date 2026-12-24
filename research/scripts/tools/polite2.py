"""A polite fetcher that many processes can share (idea search, 2026-12-24).

Every outside request in this research goes through this one file, so the rules below hold for all agents
together, not for each one separately:

  * hosts: only the ones listed in HOSTS (the session's allow-list). Anything else is refused here.
  * robots.txt is read first, once per host, and obeyed: a disallowed path is refused, a longer crawl-delay
    replaces our gap. (Three documented public APIs are exempt: they serve no usable robots.txt.)
  * one request at a time per host, across all processes, with a minimum gap after the previous one finished
    (a lock file per host; 5 s for web pages, the site's own crawl-delay if longer).
  * a hard cap on requests per host for the whole research session (BUDGET). When it is spent, we stop.
  * a 403/503 challenge is a "no": the host is marked blocked for the rest of the session. Never retried.
  * every body is saved once and shared: asking for a URL that any process already fetched returns the saved
    copy and costs no request.
  * an honest, generic User-Agent with no personal or project details.

Usage:  python3 -I polite2.py URL [URL ...]     fetch (or reuse) each URL; prints status and the saved path
        python3 -I polite2.py --status          requests used per host, and blocked hosts
        python3 -I polite2.py --espn-filter 'JSON' URL
              ESPN's fantasy API reads its player filter from an X-Fantasy-Filter header (the model's own ESPN
              source sends one); this option sends it, for the ESPN host only.
State and saved bodies live under POLITE_HOME (default: the folder above this file).
"""

from __future__ import annotations

import fcntl
import gzip
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
import zlib
from pathlib import Path

UA_TOKEN = "ff-source-probe"
USER_AGENT = f"{UA_TOKEN}/0.2 (automated, low-volume research; honours robots.txt)"
HOME = Path(os.environ.get("POLITE_HOME") or Path(__file__).resolve().parent.parent)
STATE, CACHE = HOME / "netstate", HOME / "netcache"
TIMEOUT_S = 60
CHALLENGE = (b"just a moment", b"cf-chl", b"captcha", b"attention required")
API = {"gap": 1.5, "budget": 400, "robots": False}  # documented public JSON APIs
CDN = {"gap": 1.0, "budget": 300, "robots": False}  # GitHub's file hosts (public open data)
HOSTS = {
    "api.sleeper.app": API, "api.sleeper.com": API,
    "lm-api-reads.fantasy.espn.com": {"gap": 2.0, "budget": 150, "robots": False},
    "github.com": CDN, "raw.githubusercontent.com": CDN, "objects.githubusercontent.com": CDN,
    "release-assets.githubusercontent.com": CDN, "codeload.github.com": CDN,
    "www.fantasypros.com": {"gap": 5.0, "budget": 150, "robots": True},
    "www.fftoday.com": {"gap": 5.0, "budget": 100, "robots": True},
    "www.cbssports.com": {"gap": 5.0, "budget": 40, "robots": True},
    "fantasydata.com": {"gap": 5.0, "budget": 50, "robots": True},
    "www.rotoballer.com": {"gap": 5.0, "budget": 50, "robots": True},
    "razzball.com": {"gap": 10.0, "budget": 12, "robots": True},
    "football.razzball.com": {"gap": 10.0, "budget": 12, "robots": True},
    "www.fantasysharks.com": {"gap": 10.0, "budget": 0, "robots": True},  # challenged us on robots.txt: out
}  # fmt: skip


def _raw_get(url: str, extra: dict | None = None) -> tuple[int | None, dict, bytes, str | None]:
    """One GET. (status, headers, body, error); an HTTP error status is a result, not an exception."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip, deflate", **(extra or {})})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
            status, headers, body = r.status, {k.title(): v for k, v in r.headers.items()}, r.read()
    except urllib.error.HTTPError as e:
        status, headers, body = e.code, {k.title(): v for k, v in e.headers.items()}, e.read()
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return None, {}, b"", type(e).__name__ + ": " + str(getattr(e, "reason", e))[:200]
    enc = (headers.get("Content-Encoding") or "").lower()
    try:
        body = gzip.decompress(body) if enc == "gzip" else zlib.decompress(body) if enc == "deflate" else body
    except (OSError, zlib.error):
        pass
    return status, headers, body, None


def _challenged(status, body: bytes) -> bool:
    return status in (403, 429, 503) and any(m in body[:6000].lower() for m in CHALLENGE)


ESPN_HOST = "lm-api-reads.fantasy.espn.com"


class Host:
    """One host's shared state, held under an exclusive file lock while a request is in flight."""

    def __init__(self, name: str):
        self.name, self.rules = name, HOSTS[name]
        STATE.mkdir(parents=True, exist_ok=True)
        (CACHE / name).mkdir(parents=True, exist_ok=True)
        self._fh = open(STATE / f"{name}.lock", "a+")  # noqa: SIM115 (held for the object's life)
        self.path = STATE / f"{name}.json"

    def __enter__(self):
        fcntl.flock(self._fh, fcntl.LOCK_EX)
        self.s = json.loads(self.path.read_text()) if self.path.exists() else {"count": 0, "last": 0.0, "urls": {}}
        return self

    def __exit__(self, *exc):
        self.path.write_text(json.dumps(self.s, indent=1))
        fcntl.flock(self._fh, fcntl.LOCK_UN)
        self._fh.close()

    def _spend(self, url: str, extra: dict | None = None):
        """Wait out the gap, check the budget, make the request, record it."""
        if self.s.get("blocked"):
            return None, {}, b"", f"REFUSED: {self.name} is blocked for this session ({self.s['blocked']})"
        if self.s["count"] >= self.rules["budget"]:
            return None, {}, b"", f"REFUSED: the request budget for {self.name} is spent ({self.rules['budget']})"
        gap = max(self.rules["gap"], float(self.s.get("crawl_delay") or 0))
        wait = self.s["last"] + gap - time.time()
        if wait > 0:
            time.sleep(wait)
        out = _raw_get(url, extra)
        self.s["count"] += 1
        self.s["last"] = time.time()
        if _challenged(out[0], out[2]):
            self.s["blocked"] = f"challenge on {urllib.parse.urlsplit(url).path[:60]}"
        return out

    def robots_ok(self, url: str) -> str | None:
        """None if we may fetch `url`; else the reason we may not. Reads robots.txt once per host."""
        if not self.rules["robots"]:
            return None
        if "robots" not in self.s:
            status, _h, body, err = self._spend(f"https://{self.name}/robots.txt")
            if err and err.startswith("REFUSED"):
                return err
            if status == 200:
                self.s["robots"] = body.decode("utf-8", "replace")
            elif status is not None and 400 <= status < 500 and not self.s.get("blocked"):
                self.s["robots"] = ""  # no robots.txt: nothing is disallowed (RFC 9309)
            else:
                self.s["blocked"] = self.s.get("blocked") or f"robots.txt unreadable ({status or err})"
                return f"REFUSED: {self.name}: {self.s['blocked']}"
            rp = urllib.robotparser.RobotFileParser()
            rp.parse(self.s["robots"].splitlines())
            delay = rp.crawl_delay(UA_TOKEN) or rp.crawl_delay("*")
            self.s["crawl_delay"] = float(delay) if delay else 0.0
        rp = urllib.robotparser.RobotFileParser()
        rp.parse(self.s["robots"].splitlines())
        if not rp.can_fetch(UA_TOKEN, url):
            return f"REFUSED: robots.txt of {self.name} disallows this path"
        return None

    def get(self, url: str, espn_filter: str | None = None) -> dict:
        extra = {"X-Fantasy-Filter": espn_filter} if espn_filter and self.name == ESPN_HOST else None
        name = url + (" #filter=" + espn_filter if extra else "")  # the same URL with another filter is another page
        key = hashlib.sha1(name.encode()).hexdigest()[:16]
        if name in self.s["urls"]:
            return {**self.s["urls"][name], "cached": True}
        why = self.robots_ok(url)
        if why:
            return {"status": None, "error": why, "file": None, "cached": False}
        status, headers, body, err = self._spend(url, extra)
        if err and err.startswith("REFUSED"):
            return {"status": None, "error": err, "file": None, "cached": False}
        path = CACHE / self.name / f"{key}.body"
        path.write_bytes(body)
        rec = {"status": status, "error": err, "file": str(path), "bytes": len(body),
               "type": headers.get("Content-Type"), "challenged": bool(self.s.get("blocked")),
               "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}  # fmt: skip
        if status is not None:  # a network error is not an answer: it may be asked again (and costs budget)
            self.s["urls"][name] = rec
        return {**rec, "cached": False}


def get(url: str, espn_filter: str | None = None) -> dict:
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    if urllib.parse.urlsplit(url).scheme != "https" or host not in HOSTS:
        return {"status": None, "error": f"REFUSED: {host or url} is not a host this research may contact",
                "file": None, "cached": False}  # fmt: skip
    with Host(host) as h:
        return h.get(url, espn_filter)


def status() -> None:
    for name, rules in HOSTS.items():
        path = STATE / f"{name}.json"
        s = json.loads(path.read_text()) if path.exists() else {"count": 0}
        print(f"{name:40} {s['count']:>4} / {rules['budget']:<4} requests"
              + (f"   crawl-delay {s['crawl_delay']:g}s" if s.get("crawl_delay") else "")
              + (f"   BLOCKED: {s['blocked']}" if s.get("blocked") else ""))  # fmt: skip


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    if argv[1] == "--status":
        status()
        return 0
    espn_filter = None
    if argv[1] == "--espn-filter":
        espn_filter, argv = argv[2], argv[:1] + argv[3:]
    for url in argv[1:]:
        r = get(url, espn_filter)
        print(f"{r['status']!s:>5}  {r.get('bytes', 0):>9} B  {'cached ' if r['cached'] else 'fetched'}  "
              f"{(r.get('type') or '-')[:30]:30} {'CHALLENGE ' if r.get('challenged') else ''}{r.get('error') or ''}\n"
              f"       {url}\n       -> {r['file']}")  # fmt: skip
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
