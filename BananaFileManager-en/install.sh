#!/bin/sh
# BananaFileManager one-shot installer (run as root on the handheld)
#   tar xzf BananaFileManager-2.1.tar.gz -C /data
#   sh /data/BananaFileManager/install.sh
# Installs to /data/BananaFileManager, adds the Ports entry and icon, then starts the server.
set -e

SRC=$(cd "$(dirname "$0")" && pwd)
DST=/data/BananaFileManager
PORTS=/data/roms/ports

echo "== BananaFileManager install =="
echo "source: $SRC"

# When installing from somewhere else (DST != SRC), copy the whole folder over
# first, including the bundled sdl2 in libs/, fonts/ and cert/.
if [ "$SRC" != "$DST" ]; then
    mkdir -p "$DST"
    cp -rf "$SRC/." "$DST/" 2>/dev/null || true
fi

# Certificate: keep an existing one (never overwrite what the user generated),
# otherwise take the pair shipped in the package.
if [ ! -f "$DST/cert/cert.pem" ]; then
    mkdir -p "$DST/cert"
    cp -f "$SRC/cert/cert.pem" "$SRC/cert/key.pem" "$DST/cert/"
    echo "Installed the self-signed certificate (valid for 10 years)"
else
    echo "Keeping the existing certificate"
fi

# Ports entry and icon: either next to the package (../roms/ports), or inside
# the package itself (ports/, images/).
find_file() {
    for f in "$@"; do
        [ -f "$f" ] && { echo "$f"; return 0; }
    done
    return 1
}

if [ -d "$PORTS" ]; then
    mkdir -p "$PORTS/images"
    S=$(find_file "$SRC/../roms/ports/BananaFileManager.sh" "$SRC/ports/BananaFileManager.sh" "$PORTS/BananaFileManager.sh")
    if [ -n "$S" ] && [ "$S" != "$PORTS/BananaFileManager.sh" ]; then
        cp -f "$S" "$PORTS/BananaFileManager.sh"
    fi
    chmod +x "$PORTS/BananaFileManager.sh" 2>/dev/null || true
    P=$(find_file "$SRC/../roms/ports/images/BananaFileManager.png" "$SRC/images/BananaFileManager.png" "$PORTS/images/BananaFileManager.png")
    [ -n "$P" ] && [ "$P" != "$PORTS/images/BananaFileManager.png" ] && cp -f "$P" "$PORTS/images/"
    echo "Ports entry installed: Ports -> BananaFileManager"
else
    echo "No $PORTS here, skipping the menu entry (the web UI still works)"
fi

chmod +x "$DST/start.sh" "$DST/stop.sh" "$PORTS/BananaFileManager.sh" 2>/dev/null || true

sh "$DST/stop.sh" >/dev/null 2>&1 || true
sh "$DST/start.sh"

IP=$(ip -4 addr 2>/dev/null | sed -n 's/.*inet \([0-9.]*\)\/.*/\1/p' | grep -v '^127\.' | head -1)
echo
echo "Done. Open this in a browser on your PC (the first one is faster: plain HTTP, no certificate prompt):"
echo "  http://${IP:-<handheld-ip>}:8080/"
echo "  https://${IP:-<handheld-ip>}:8443/   (first visit: Advanced -> Proceed)"
