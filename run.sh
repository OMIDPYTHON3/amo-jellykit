#!/usr/bin/env bash
# Start/stop the offline Jellykit mirror with nginx.
# Override BASE_DIR to run from a different location (e.g. /root/opencode/pro3).
set -euo pipefail

BASE_DIR="${BASE_DIR:-/opt/amo/jellykit}"
SITE_ROOT="$BASE_DIR/jellykit-offline"
CONF="$BASE_DIR/nginx-jellykit.conf"

usage() { echo "Usage: $0 {start|stop|restart|status|configtest}"; }

require() {
  [[ -f "$CONF" ]] || { echo "Missing config: $CONF" >&2; exit 1; }
  [[ -d "$SITE_ROOT" ]] || { echo "Missing site root: $SITE_ROOT" >&2; exit 1; }
  command -v nginx >/dev/null || { echo "nginx is not installed" >&2; exit 1; }
}

case "${1:-start}" in
  start)
    require
    nginx -t -p "$SITE_ROOT" -c "$CONF"
    nginx -p "$SITE_ROOT" -c "$CONF"
    echo "Jellykit offline running at http://amo.local/"
    ;;
  stop)
    require
    nginx -s quit -p "$SITE_ROOT" -c "$CONF" || true
    ;;
  restart)
    require
    nginx -t -p "$SITE_ROOT" -c "$CONF"
    nginx -s reload -p "$SITE_ROOT" -c "$CONF" || "$0" start
    ;;
  status)
    if [[ -f /run/jellykit-nginx.pid ]] && kill -0 "$(cat /run/jellykit-nginx.pid)" 2>/dev/null; then
      echo "running (pid $(cat /run/jellykit-nginx.pid))"
    else
      echo "stopped"
    fi
    ;;
  configtest)
    require
    nginx -t -p "$SITE_ROOT" -c "$CONF"
    ;;
  *)
    usage
    exit 2
    ;;
esac
