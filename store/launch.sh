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

# A live process is not enough: it can be looping on "address already in use",
# which is what a second copy, or another program on 8080, makes it do.
listening() {
    python3 -c 'import socket, sys
s = socket.socket(); s.settimeout(0.4)
sys.exit(0 if s.connect_ex(("127.0.0.1", int(sys.argv[1]))) == 0 else 1)' 8080 2>/dev/null
}

if running && listening; then
    sh "$D/stop.sh"
    exit 0
fi

# a pid file left by a crash says nothing about a server that is gone
[ -f "$PIDF" ] && sh "$D/stop.sh" >/dev/null 2>&1
rm -f "$PIDF"
cd "$D" || exit 1
# --daemon double-forks out of the tile's process group, so the menu going away
# does not take the server with it
python3 "$D/BananaFileManager.py" --daemon

i=0
while [ $i -lt 40 ]; do
    listening && break
    sleep 0.05
    i=$((i+1))
done
if listening; then
    echo "BananaFileManager is up: http://<this handheld's address>:8080/"
    echo "(the address is in Settings > Network; the log is $LOG)"
else
    echo "BananaFileManager did not come up: is 8080 taken? See $LOG"
    tail -12 "$LOG" 2>/dev/null
    exit 1
fi
