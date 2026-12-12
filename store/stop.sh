#!/bin/sh
# Stop BananaFileManager: the pid file first, a name match as the fallback for a
# pid file a crash left behind. Safe to run when it is not running.
D=$(cd "$(dirname "$0")" && pwd)
export BFM_DIR="${BFM_DIR:-$D/data}"
PIDF="$BFM_DIR/BananaFileManager.pid"
killed=0
if [ -f "$PIDF" ]; then
    P=$(cat "$PIDF" 2>/dev/null)
    if [ -n "$P" ] && kill -0 "$P" 2>/dev/null; then
        kill "$P" 2>/dev/null && killed=1
    fi
    rm -f "$PIDF"
fi
[ "$killed" = 0 ] && pkill -f "$D/BananaFileManager.py" 2>/dev/null && killed=1
if [ "$killed" = 1 ]; then
    echo "BananaFileManager stopped"
else
    echo "BananaFileManager was not running"
fi
