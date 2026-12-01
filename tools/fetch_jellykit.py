#!/usr/bin/env python3
"""Static mirror fetcher for https://jellykit.site/

Legal, public-file-only mirror. Respects robots.txt (skips /settings/,
/favorites/, /recent/). Uses curl with HTTP/1.1 + gzip for reliability.
"""
from __future__ import annotations

import concurrent.futures as cf
import os
import re
import subprocess
import sys
import threading
import time
from urllib.parse import urljoin

BASE = "https://jellykit.site"
ROOT = "/root/opencode/pro3/jellykit-offline"
LOG = "/root/opencode/pro3/tools/fetch.log"
WORKERS = 6
MAX_RETRIES = 5

CURL = [
    "curl", "-fsSL", "--http1.1", "--compressed",
    "--max-time", "60", "--connect-timeout", "15",
]

SKIP_PREFIXES = ("/settings/", "/favorites/", "/recent/")
ASSET_EXT = re.compile(
    r"\.(?:js|css|wasm|woff2?|ttf|otf|eot|png|jpe?g|gif|webp|avif|svg|ico|json|webmanifest|map)$",
    re.I,
)

seen: set[str] = set()
lock = threading.Lock()
counts = {"pages": 0, "assets": 0, "failed": 0}
log_lock = threading.Lock()


def log(msg: str) -> None:
    with log_lock:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")


def local_path(url_path: str) -> str:
    p = url_path.split("?", 1)[0].split("#", 1)[0]
    if not p or p == "/":
        return os.path.join(ROOT, "index.html")
    if p.endswith("/"):
        return os.path.join(ROOT, p.lstrip("/"), "index.html")
    return os.path.join(ROOT, p.lstrip("/"))


def fetch(url_path: str) -> tuple[bool, bytes]:
    out = local_path(url_path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    url = urljoin(BASE, url_path)
    tmp = out + ".part"
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
            cmd = CURL + ["-o", tmp, url]
            r = subprocess.run(cmd, capture_output=True, timeout=75)
            if r.returncode == 0 and os.path.exists(tmp) and os.path.getsize(tmp) > 0:
                os.replace(tmp, out)
                return True, open(out, "rb").read()
            log(f"retry {attempt}/{MAX_RETRIES} {url_path} rc={r.returncode} err={r.stderr.decode(errors='replace')[:120]}")
        except Exception as e:
            log(f"retry {attempt}/{MAX_RETRIES} {url_path} exc={e}")
        time.sleep(min(attempt, 3))
    if os.path.exists(tmp):
        os.remove(tmp)
    return False, b""


def add(url_path: str, queue: set[str], kind: str) -> None:
    if not url_path.startswith("/"):
        return
    if url_path.startswith(SKIP_PREFIXES):
        return
    if url_path in seen:
        return
    with lock:
        if url_path in seen:
            return
        seen.add(url_path)
        queue.add(url_path)


def discover(data: bytes, url_path: str, queue: set[str]) -> None:
    text = data.decode("utf-8", errors="ignore")
    # Next.js absolute references
    for m in re.findall(r'/_next/static/[A-Za-z0-9_.\-/]+', text):
        if ASSET_EXT.search(m):
            add(m, queue, "asset")
    # Turbopack registry uses paths relative to /_next/
    for m in re.findall(r'\bstatic/(?:chunks|media)/[A-Za-z0-9_.\-/]+', text):
        if ASSET_EXT.search(m):
            add("/_next/" + m, queue, "asset")
    # CSS url(../media/...)
    for m in re.findall(r'url\(\s*[\'"]?\.\./([^\'")]+)', text):
        if ASSET_EXT.search(m):
            add("/_next/static/" + m, queue, "asset")
    # Any other local absolute asset path
    for m in re.findall(r'["\'(](/[A-Za-z0-9_.\-/]+)["\')]', text):
        if ASSET_EXT.search(m) and not m.startswith("/tools/") and not m.startswith("/_next/"):
            add(m, queue, "asset")
    # WASM, whatever the form
    for m in re.findall(r'[A-Za-z0-9_.\-/]+\.wasm', text):
        if m.startswith("/"):
            add(m, queue, "asset")


def worker(url_path: str, queue: set[str]) -> None:
    ok, data = fetch(url_path)
    if not ok:
        with lock:
            counts["failed"] += 1
        log(f"FAILED {url_path}")
        return
    if url_path.startswith("/_next/") or ASSET_EXT.search(url_path):
        with lock:
            counts["assets"] += 1
        discover(data, url_path, queue)
    else:
        with lock:
            counts["pages"] += 1
        discover(data, url_path, queue)
    log(f"OK {url_path} ({len(data)} bytes)")


def main() -> int:
    os.makedirs(ROOT, exist_ok=True)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    open(LOG, "w").close()

    # 1. Sitemap and page list
    ok, sitemap = fetch("/sitemap.xml")
    if not ok:
        print("FATAL: sitemap download failed", file=sys.stderr)
        return 1
    discover(sitemap, "/sitemap.xml", set())
    pages = set(re.findall(r"<loc>" + re.escape(BASE) + r"(/[^<]*)</loc>", sitemap.decode("utf-8", "ignore")))
    pages = {p for p in pages if not p.startswith(SKIP_PREFIXES)}
    print(f"Pages from sitemap: {len(pages)}")

    queue: set[str] = set()
    for p in ["/", "/manifest.webmanifest", "/icon.svg", "/og.png", "/logo.png",
              "/sponsors/doomers-ai.png", "/sponsors/context-dev.png", "/robots.txt",
              "/sitemap.xml"]:
        add(p, queue, "asset")
    for p in pages:
        add(p, queue, "page")
    # Registry chunk: discover all lazy tool chunks up front.
    add("/_next/static/chunks/18-rgmwnusoo7.js", queue, "asset")

    round_no = 0
    while queue:
        round_no += 1
        batch = sorted(queue)
        queue.clear()
        print(f"Round {round_no}: processing {len(batch)} items (total seen={len(seen)})")
        with cf.ThreadPoolExecutor(max_workers=WORKERS) as ex:
            futures = [ex.submit(worker, p, queue) for p in batch]
            for f in cf.as_completed(futures):
                try:
                    f.result()
                except Exception as e:
                    log(f"WORKER EXC {e}")
        print(f"  => pages={counts['pages']} assets={counts['assets']} failed={counts['failed']} queued={len(queue)}")

    print(f"DONE pages={counts['pages']} assets={counts['assets']} failed={counts['failed']}")
    with open(os.path.join(ROOT, "_manifest.json"), "w", encoding="utf-8") as f:
        import json
        json.dump({"pages": sorted(p for p in seen if not p.startswith("/_next/")),
                   "assets": sorted(p for p in seen if p.startswith("/_next/")),
                   "counts": counts}, f, indent=2, ensure_ascii=False)
    return 0 if counts["failed"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
