#!/usr/bin/env python3
"""Localize the mirrored Jellykit site.

- Rewrite absolute origin URLs to http://amo.local
- Remove Umami analytics tags (no tool depends on them)
- Keep all other external links untouched
"""
from __future__ import annotations

import os
import re

ROOT = "/root/opencode/pro3/jellykit-offline"
LOCAL = "http://amo.local"
TEXT_EXT = {".html", ".js", ".css", ".json", ".xml", ".webmanifest", ".txt", ".svg"}

UMAMI_LINK_RE = re.compile(r"<link\b[^>]*href=[\"'][^\"']*umami[^\"']*[\"'][^>]*>", re.I)
UMAMI_SCRIPT_RE = re.compile(r"<script\b[^>]*src=[\"'][^\"']*umami[^\"']*[\"'][^>]*>\s*</script>", re.I)
UMAMI_URL = "https://umami-one-swart-39.vercel.app/script.js"

stats = {"files": 0, "rewrites": 0, "umami_removed": 0}


def should_process(path: str) -> bool:
    base = os.path.basename(path)
    if base in {"_manifest.json", "fetch.log"}:
        return False
    ext = os.path.splitext(base)[1].lower()
    if ext in TEXT_EXT:
        return True
    # extensionless files: only process if they are html-ish
    try:
        with open(path, "rb") as f:
            head = f.read(200).lower()
        return b"<html" in head or b"<!doctype" in head
    except OSError:
        return False


def process(path: str) -> None:
    with open(path, "r", encoding="utf-8", errors="surrogateescape") as f:
        text = f.read()
    orig = text

    text, n_umami = UMAMI_LINK_RE.subn("", text)
    text, n_umami2 = UMAMI_SCRIPT_RE.subn("", text)
    # Next.js stores the analytics <Script> inside escaped RSC flight data,
    # so replace the URL itself (works for both raw and escaped quotes).
    n_umami3 = text.count(UMAMI_URL)
    text = text.replace(UMAMI_URL, "about:blank")
    stats["umami_removed"] += n_umami + n_umami2 + n_umami3

    n_rewrite = text.count("https://jellykit.site") + text.count("http://jellykit.site")
    text = text.replace("https://jellykit.site", LOCAL).replace("http://jellykit.site", LOCAL)
    stats["rewrites"] += n_rewrite

    if text != orig:
        with open(path, "w", encoding="utf-8", errors="surrogateescape") as f:
            f.write(text)


def main() -> None:
    for dirpath, _dirs, files in os.walk(ROOT):
        for name in files:
            p = os.path.join(dirpath, name)
            if should_process(p):
                stats["files"] += 1
                process(p)
    print(f"Processed {stats['files']} text files; "
          f"origin rewrites={stats['rewrites']}, umami removals={stats['umami_removed']}")


if __name__ == "__main__":
    main()
