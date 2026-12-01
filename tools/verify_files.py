#!/usr/bin/env python3
"""Verify the mirror is complete and fully localized (no network needed)."""
from __future__ import annotations

import json
import os
import re
import sys

ROOT = "/root/opencode/pro3/jellykit-offline"
MANIFEST = os.path.join(ROOT, "_manifest.json")
TEXT_EXT = {".html", ".js", ".css", ".json", ".xml", ".webmanifest", ".txt", ".svg"}
BAD_PATTERNS = {
    "umami.script.url": re.compile(r"umami-one-swart-39\.vercel\.app", re.I),
}


def main() -> int:
    with open(MANIFEST, encoding="utf-8") as f:
        data = json.load(f)
    missing = []
    for rel in data["pages"] + data["assets"] + data.get("rsc", []):
        p = os.path.join(ROOT, rel.lstrip("/"))
        if rel.endswith("/"):
            p = os.path.join(p, "index.html")
        elif not os.path.basename(rel).endswith((".html", ".js", ".css", ".json", ".xml", ".webmanifest", ".txt", ".svg", ".png", ".woff2", ".woff", ".map", ".wasm", ".ico", ".gif", ".webp")):
            p = os.path.join(p, "index.html")
        if not os.path.exists(p):
            missing.append(rel)
    print(f"Manifest: pages={len(data['pages'])} assets={len(data['assets'])}")
    print(f"Missing files: {len(missing)}")
    for m in missing[:20]:
        print("  MISSING", m)

    hits = {k: [] for k in BAD_PATTERNS}
    files_scanned = 0
    for dirpath, _dirs, files in os.walk(ROOT):
        for name in files:
            p = os.path.join(dirpath, name)
            if name == "_manifest.json" or os.path.splitext(name)[1].lower() not in TEXT_EXT:
                continue
            files_scanned += 1
            try:
                text = open(p, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            for key, pat in BAD_PATTERNS.items():
                if pat.search(text):
                    hits[key].append(os.path.relpath(p, ROOT))
    print(f"Text files scanned: {files_scanned}")
    for key, paths in hits.items():
        print(f"Remaining '{key}' occurrences: {len(paths)} files")
        for p in paths[:10]:
            print("   ", p)

    ok = not missing and not any(hits.values())
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
