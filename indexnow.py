#!/usr/bin/env python3
"""Submit URLs to IndexNow (Bing, Yandex, Naver, Seznam, Yep).

Usage:
  python indexnow.py                       # submit every URL in dist/sitemap.xml
  python indexnow.py <url> [<url> ...]     # submit specific changed URLs (daily publish)

The ownership key lives in content/verification/<key>.txt and build.py copies it
to the site root as <key>.txt on every build.
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, "dist")
VERIFY = os.path.join(ROOT, "content", "verification")
ENDPOINT = "https://api.indexnow.org/indexnow"
PROXY = "http://127.0.0.1:7897"


def get_key():
    if not os.path.isdir(VERIFY):
        raise SystemExit("ERROR: content/verification/ not found")
    files = [f for f in os.listdir(VERIFY)
             if re.fullmatch(r"[0-9a-f]{8,128}\.txt", f) and os.path.isfile(os.path.join(VERIFY, f))]
    if len(files) != 1:
        raise SystemExit(f"ERROR: expected exactly one hex key file in content/verification/, got {files}")
    key = os.path.splitext(files[0])[0]
    with open(os.path.join(VERIFY, files[0]), encoding="utf-8") as f:
        if f.read().strip() != key:
            raise SystemExit("ERROR: key file content does not match its filename")
    return key


def sitemap_urls():
    path = os.path.join(DIST, "sitemap.xml")
    with open(path, encoding="utf-8") as f:
        return re.findall(r"<loc>([^<]+)</loc>", f.read())


def submit(urls, key):
    urls = [u.strip() for u in urls if u.strip()]
    if not urls:
        raise SystemExit("ERROR: no URLs to submit")
    host = urllib.parse.urlparse(urls[0]).netloc
    bad = [u for u in urls if urllib.parse.urlparse(u).netloc != host]
    if bad:
        raise SystemExit(f"ERROR: all URLs must belong to {host}; offending: {bad}")
    payload = {
        "host": host,
        "key": key,
        "keyLocation": f"https://{host}/{key}.txt",
        "urlList": urls,
    }
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    opener = urllib.request.build_opener(
        urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
    )
    try:
        with opener.open(req, timeout=40) as resp:
            body = resp.read().decode("utf-8", "replace")[:400]
            print(f"IndexNow HTTP {resp.status} | host={host} | urls={len(urls)} | body={body!r}")
            return resp.status in (200, 202)
    except urllib.error.HTTPError as e:
        print(f"IndexNow HTTP {e.code} | host={host} | body={e.read().decode('utf-8','replace')[:400]!r}")
        return False
    except Exception as e:
        print(f"IndexNow request failed: {type(e).__name__}: {e}")
        return False


if __name__ == "__main__":
    k = get_key()
    target = sys.argv[1:] if len(sys.argv) > 1 else sitemap_urls()
    ok = submit(target, k)
    sys.exit(0 if ok else 1)
