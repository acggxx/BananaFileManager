#!/bin/sh
# BananaFileManager, as the Store's tile runs it: one press starts the server,
# another stops it, and the menu comes back at once either way.
#
# Nothing here writes outside the app's own folder: the certificate (when there is
# one), the log and the pid file live in data/, which an update leaves alone.
D=$(cd "$(dirname "$0")" && pwd)
export BFM_DIR="$D/data"
PIDF="$BFM_DIR/BananaFileManager.pid"
LOG="$BFM_DIR/BananaFileManager.log"
mkdir -p "$BFM_DIR"

running() {
    [ -f "$PIDF" ] || return 1
    P=$(cat "$PIDF" 2>/dev/null)
    [ -n "$P" ] && kill -0 "$P" 2>/dev/null
}

if running; then
    sh "$D/stop.sh"
    echo "BananaFileManager stopped"
    exit 0
fi

# a pid file left by a crash says nothing about a server that is gone
rm -f "$PIDF"
cd "$D" || exit 1
# --daemon double-forks out of the tile's process group, so the menu going away
# does not take the server with it
python3 "$D/BananaFileManager.py" --daemon

i=0
while [ $i -lt 20 ]; do
    running && break
    sleep 0.05
    i=$((i+1))
done
if running; then
    echo "BananaFileManager is up: http://<this handheld's address>:8080/"
    echo "(the address is in Settings > Network; the log is $LOG)"
else
    echo "BananaFileManager did not start, see $LOG"
    tail -10 "$LOG" 2>/dev/null
    exit 1
fi
