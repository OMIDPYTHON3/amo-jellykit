#!/usr/bin/env python3
"""Fetch Next.js RSC payload files (*.txt) missed by the first pass.

For every route Next.js requests:
  <route>/index.txt            (RSC payload)
  <route>/__next._tree.txt     (route tree)
These are required for client-side navigation/hydration.
"""
from __future__ import annotations

import concurrent.futures as cf
import os
import re
import subprocess
import threading
import time

BASE = "https://jellykit.site"
ROOT = "/root/opencode/pro3/jellykit-offline"
LOG = "/root/opencode/pro3/tools/fetch-rsc.log"
WORKERS = 6

open(LOG, "w").close()
lock = threading.Lock()
counts = {"ok": 0, "failed": 0}


def log(msg: str) -> None:
    with lock:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")


def fetch(path: str) -> None:
    out = os.path.join(ROOT, path.lstrip("/"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".part"
    for attempt in range(1, 6):
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
            r = subprocess.run(
                ["curl", "-fsSL", "--http1.1", "--compressed", "--max-time", "60",
                 "-o", tmp, BASE + path],
                capture_output=True, timeout=75,
            )
            if r.returncode == 0 and os.path.exists(tmp) and os.path.getsize(tmp) > 0:
                # IMPORTANT: keep RSC payloads byte-for-byte identical.
                # Rows like "7:T426,[...]" include a length prefix; rewriting
                # URLs inside them breaks React Flight decoding (error #412).
                os.replace(tmp, out)
                with lock:
                    counts["ok"] += 1
                return
            log(f"retry {attempt} {path} rc={r.returncode}")
        except Exception as e:
            log(f"retry {attempt} {path} exc={e}")
        time.sleep(min(attempt, 3))
    if os.path.exists(tmp):
        os.remove(tmp)
    with lock:
        counts["failed"] += 1
    log(f"FAILED {path}")


def main() -> None:
    sitemap = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    from urllib.parse import urlparse
    routes = []
    for loc in re.findall(r"<loc>([^<]+)</loc>", sitemap):
        p = urlparse(loc).path
        if p and p != "/":
            routes.append(p.rstrip("/") + "/")
    routes = ["/"] + routes
    paths = []
    for r in routes:
        base = r.rstrip("/")
        paths.append((base or "") + "/index.txt")
        paths.append((base or "") + "/__next._tree.txt")
    paths = sorted(set(paths))
    print(f"Fetching {len(paths)} RSC files")
    with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for f in cf.as_completed([ex.submit(fetch, p) for p in paths]):
            try:
                f.result()
            except Exception as e:
                log(f"worker exc {e}")
    print(f"DONE ok={counts['ok']} failed={counts['failed']}")


if __name__ == "__main__":
    main()
