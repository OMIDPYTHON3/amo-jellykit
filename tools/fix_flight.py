#!/usr/bin/env python3
"""Make each page's HTML flight payload and its RSC index.txt identical.

The first localization pass rewrote URLs inside the embedded React flight
payload but not consistently in the RSC files, causing React error #412.
This script rebuilds both from the same string and replaces the Umami script
URL with a same-length local, empty script (preserving RSC row lengths).
"""
from __future__ import annotations

import glob
import json
import os
import re

ROOT = "/root/opencode/pro3/jellykit-offline"
UMAMI = "https://umami-one-swart-39.vercel.app/script.js"
# Same byte length (47) as UMAMI, relative so it works on any host/port.
LOCAL_UMAMI = "/umami-disabled.js?" + "0" * 28
PUSH_RE = re.compile(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)</script>')

assert len(LOCAL_UMAMI) == len(UMAMI), (len(LOCAL_UMAMI), len(UMAMI))

count = 0
for html_path in glob.glob(os.path.join(ROOT, "**", "index.html"), recursive=True):
    with open(html_path, encoding="utf-8") as f:
        html = f.read()
    matches = list(PUSH_RE.finditer(html))
    if not matches:
        continue
    payload = "".join(json.loads('"' + m.group(1) + '"') for m in matches)
    # Undo first-pass rewrites to restore the original build payload.
    payload = payload.replace("http://amo.local", "https://jellykit.site")
    payload = payload.replace("about:blank", UMAMI)
    # Replace analytics with a local no-op script, same byte length.
    payload = payload.replace(UMAMI, LOCAL_UMAMI)

    rsc_path = os.path.join(os.path.dirname(html_path), "index.txt")
    with open(rsc_path, "w", encoding="utf-8") as f:
        f.write(payload)

    encoded = json.dumps(payload, ensure_ascii=False)[1:-1]
    first, *rest = matches
    parts = []
    pos = 0
    for m in matches:
        parts.append(html[pos:m.start()])
        pos = m.end()
    parts.append(html[pos:])
    rebuilt = (
        parts[0]
        + 'self.__next_f.push([1,"' + encoded + '"])</script>'
        + "".join(parts[1:])
    )
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(rebuilt)
    count += 1

with open(os.path.join(ROOT, "umami-disabled.js"), "w", encoding="utf-8") as f:
    f.write("/* analytics disabled in offline mirror */\n")

print(f"Rebuilt flight payloads for {count} pages")
