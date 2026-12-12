#!/bin/sh
# BananaFileManager: start the file server as a daemon that leaves the
# launcher process group, so killing Ports does not kill the server.
D=${BFM_DIR:-/data/BananaFileManager}
[ -f "$D/BananaFileManager.py" ] || D=$(cd "$(dirname "$0")" && pwd)
export BFM_DIR="$D"
LOG=$D/BananaFileManager.log
running() { netstat -lnt 2>/dev/null | grep -q ':8443 '; }
if running; then
    echo "BananaFileManager is already running"
    exit 0
fi
mkdir -p $D
cd $D
# --daemon makes Python double fork away from the terminal, session and process
# group, so the Ports launcher cannot reap it.
python3 $D/BananaFileManager.py --daemon
# Poll for at most 0.6 s: after the double fork the port is usually ready right
# away, which keeps the Ports black screen short.
i=0
while [ $i -lt 12 ]; do
    running && break
    sleep 0.05
    i=$((i+1))
done
if running; then
    IP=$(ip -4 addr 2>/dev/null | sed -n 's/.*inet \([0-9.]*\)\/.*/\1/p' | grep -v '^127\.' | head -1)
    echo "BananaFileManager is up: http://${IP:-<handheld-ip>}:8080/  (plain HTTP is faster, no login)"
else
    echo "Failed to start, see the log: $LOG"; tail -10 $LOG
    exit 1
fi
