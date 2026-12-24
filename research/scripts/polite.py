"""A small, polite page fetcher for one-off source probes.

Rules it enforces (the same ones the SADLidp pipeline follows, SPEC section 7):
  * an honest, non-browser User-Agent (we never pretend to be a person's browser);
  * a minimum gap between two requests to the same host (default 5 s, the longest
    crawl-delay any of these sites asks for);
  * no retries on a refusal: a 403/429/challenge is the site's answer, not an obstacle;
  * every body is saved to disk once, so later analysis never needs a second request.

Usage:  python3 -I polite.py OUTDIR URL [URL ...]
Prints one line per URL: status, content type, size, and where the body was saved.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from pathlib import Path

USER_AGENT = "ff-source-probe/0.1 (automated, low-volume research; honours robots.txt)"
GAP_S = 5.0  # seconds between two requests to one host
# Hosts whose robots.txt asks for a longer crawl-delay than our default.
GAP_BY_HOST = {"football.razzball.com": 10.0, "razzball.com": 10.0}
TIMEOUT_S = 30
CHALLENGE_MARKERS = (b"just a moment", b"cf-chl", b"captcha")


def fetch(url: str) -> tuple[int | None, dict, bytes, str | None]:
    """One GET. Returns (status, headers, body, error). Never raises on an HTTP error status."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip, deflate"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
            status, headers, body = r.status, {k.title(): v for k, v in r.headers.items()}, r.read()
    except urllib.error.HTTPError as e:  # a 4xx/5xx still carries a status and a body worth recording
        status, headers, body = e.code, {k.title(): v for k, v in e.headers.items()}, e.read()
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return None, {}, b"", type(e).__name__ + ": " + str(getattr(e, "reason", e))[:160]
    enc = (headers.get("Content-Encoding") or "").lower()
    try:
        if enc == "gzip":
            body = gzip.decompress(body)
        elif enc == "deflate":
            body = zlib.decompress(body)
    except (OSError, zlib.error):
        pass  # leave the body as received
    return status, headers, body, None


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    outdir = Path(argv[1])
    outdir.mkdir(parents=True, exist_ok=True)
    last_hit: dict[str, float] = {}  # host -> time of our last request to it
    index_path = outdir / "index.json"
    index = json.loads(index_path.read_text()) if index_path.exists() else {}
    for url in argv[2:]:
        host = urllib.parse.urlsplit(url).hostname or ""
        wait = GAP_BY_HOST.get(host, GAP_S) - (time.monotonic() - last_hit.get(host, -1e9))
        if wait > 0:
            time.sleep(wait)
        status, headers, body, error = fetch(url)
        last_hit[host] = time.monotonic()
        name = hashlib.sha1(url.encode()).hexdigest()[:12] + ".body"
        (outdir / name).write_bytes(body)
        challenged = status in (403, 503) and any(m in body[:4096].lower() for m in CHALLENGE_MARKERS)
        index[url] = {"file": name, "status": status, "type": headers.get("Content-Type"), "bytes": len(body),
                      "error": error, "challenged": challenged}
        print(f"{status!s:>5}  {len(body):>8} B  {(headers.get('Content-Type') or '-')[:28]:28}  "
              f"{'CHALLENGE ' if challenged else ''}{error or ''}  {url}\n       -> {name}")
    index_path.write_text(json.dumps(index, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
