#!/usr/bin/env bash
# Offline smoke test: HTTP checks + real Firefox rendering with all external
# network routed to a dead proxy (only localhost/amo.local are exempt).
set -uo pipefail

PROFILE="${PROFILE:-/root/opencode/pro3/_testprofile}"
BASE="${BASE:-http://localhost:8080}"
DUMP_DIR="/root/opencode/pro3/_testdumps"
mkdir -p "$PROFILE" "$DUMP_DIR"

cat > "$PROFILE/user.js" <<'EOF'
user_pref("network.proxy.type", 1);
user_pref("network.proxy.http", "127.0.0.1");
user_pref("network.proxy.http_port", 9);
user_pref("network.proxy.ssl", "127.0.0.1");
user_pref("network.proxy.ssl_port", 9);
user_pref("network.proxy.no_proxies_on", "localhost,127.0.0.1,amo.local");
user_pref("browser.startup.homepage", "about:blank");
user_pref("datareporting.telemetry.enabled", false);
EOF

fail=0
check_http() {
  local path="$1" expected="${2:-200}"
  local code
  code=$(curl -s -o /dev/null --http1.1 --max-time 15 -w '%{http_code}' "$BASE$path")
  if [[ "$code" == "$expected" ]]; then
    echo "HTTP OK   $path ($code)"
  else
    echo "HTTP FAIL $path ($code, expected $expected)"
    fail=$((fail+1))
  fi
}

render_check() {
  local path="$1" needle="$2" anti="${3:-Loading tool…}"
  local out="$DUMP_DIR/$(echo "$path" | tr '/_' '__').html"
  timeout 60 firefox --headless --no-sandbox --disable-gpu \
    --profile "$PROFILE" --virtual-time-budget=9000 \
    --dump-dom "$BASE$path" > "$out" 2>"$out.err"
  local size
  size=$(wc -c < "$out")
  if [[ "$size" -lt 1000 ]]; then
    echo "RENDER FAIL $path (empty DOM, $size bytes)"
    head -5 "$out.err"
    fail=$((fail+1))
    return
  fi
  if grep -qF "$needle" "$out"; then
    echo "RENDER OK  $path (found '$needle', $size bytes)"
  else
    echo "RENDER FAIL $path (missing '$needle', $size bytes)"
    fail=$((fail+1))
  fi
  if [[ -n "$anti" ]] && grep -qF "$anti" "$out"; then
    echo "RENDER FAIL $path (still shows '$anti')"
    fail=$((fail+1))
  fi
}

echo "=== HTTP checks ==="
for p in / /images/ /pdf/ /contact/ /privacy/ /manifest.webmanifest /icon.svg \
         /og.png /logo.png /robots.txt /sitemap.xml \
         /tools/base64/ /tools/image-compress/ /tools/pdf-compress/ \
         /_next/static/chunks/18-rgmwnusoo7.js; do
  check_http "$p"
done

echo "=== Firefox offline rendering checks ==="
render_check "/" "Everything"
render_check "/images/" "Image tools"
render_check "/tools/base64/" "Base64 output" "Loading tool…"
render_check "/tools/json-formatter/" "Beautify" "Loading tool…"
render_check "/tools/image-compress/" "Drop an image to compress" "Loading tool…"
render_check "/tools/pdf-compress/" "Drop a PDF to compress" "Loading tool…"

echo "=== 404 scan (nginx test access log) ==="
if [[ -r /var/log/nginx/jellykit-test-access.log ]]; then
  notfound=$(grep -c ' 404 ' /var/log/nginx/jellykit-test-access.log || true)
  echo "404 responses: $notfound"
  if [[ "$notfound" -gt 0 ]]; then
    grep ' 404 ' /var/log/nginx/jellykit-test-access.log | tail -10
    fail=$((fail+notfound))
  fi
else
  echo "access log not readable (skipped)"
fi

echo "=== RESULT ==="
if [[ $fail -eq 0 ]]; then echo "PASS"; else echo "FAIL ($fail checks)"; fi
exit $fail
