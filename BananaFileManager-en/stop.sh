#!/bin/sh
# Stop BananaFileManager (pid file first, name match as a fallback)
D=${BFM_DIR:-/data/BananaFileManager}
[ -f "$D/BananaFileManager.py" ] || D=$(cd "$(dirname "$0")" && pwd)
PIDF=$D/BananaFileManager.pid
killed=0
if [ -f "$PIDF" ]; then
    P=$(cat "$PIDF" 2>/dev/null)
    if [ -n "$P" ] && kill -0 "$P" 2>/dev/null; then
        kill "$P" 2>/dev/null && killed=1
    fi
    rm -f "$PIDF"
fi
[ "$killed" = 0 ] && pkill -f "$D/BananaFileManager.py" 2>/dev/null && killed=1
# Wait for the port to be free (3 s max), otherwise the next start wrongly
# reports "already running".
i=0
while [ $i -lt 30 ] && netstat -lnt 2>/dev/null | grep -q ':8443 '; do
    sleep 0.1
    i=$((i+1))
done
[ "$killed" = 1 ] && echo "BananaFileManager stopped" || echo "It was not running"
