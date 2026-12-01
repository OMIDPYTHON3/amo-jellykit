#!/usr/bin/env bash
# Deploy the generated offline mirror to /opt/amo/jellykit and enable systemd.
# NOTE: Run only when you are ready to deploy outside the working directory.
set -euo pipefail

SRC="$(cd "$(dirname "$0")" && pwd)"
DST="/opt/amo/jellykit"

echo "Installing Jellykit offline mirror to $DST"
install -d "$DST"
cp -a "$SRC/jellykit-offline" "$DST/"
install -m 0644 "$SRC/nginx-jellykit.conf" "$DST/nginx-jellykit.conf"
install -m 0755 "$SRC/run.sh" "$DST/run.sh"
install -m 0644 "$SRC/README.md" "$DST/README.md"
install -m 0644 "$SRC/jellykit.service" /etc/systemd/system/jellykit.service

# Local hostname (idempotent)
if ! grep -qE '^[[:space:]]*127\.0\.0\.1[[:space:]]+.*\bamo\.local\b' /etc/hosts; then
  echo '127.0.0.1 amo.local' >> /etc/hosts
fi

systemctl daemon-reload
systemctl enable jellykit.service
systemctl restart jellykit.service
systemctl --no-pager status jellykit.service || true
echo "Done: http://amo.local/"
