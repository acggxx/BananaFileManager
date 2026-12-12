#!/bin/sh
# Ports entry: BananaFileManager file server with the SDL2 menu.
# A starts/stops the server, B exits; the menu auto-exits after 30 s of no input.
# 1.8: sdl2 comes from the bundled libs first (works without PortMaster); if the
# menu cannot start, the server is started directly and everything is logged.

D=${BFM_DIR:-/data/BananaFileManager}
LOG=$D/launcher.log

# Not in the standard location (a package on the second card, say)? Work it out
# from where this script actually lives:
#   <root>/roms/ports/BananaFileManager.sh  ->  <root>/BananaFileManager
if [ ! -f "$D/menu.py" ]; then
    R=$(cd "$(dirname "$0")/../.." 2>/dev/null && pwd)
    [ -n "$R" ] && [ -f "$R/BananaFileManager/menu.py" ] && D="$R/BananaFileManager"
    LOG=$D/launcher.log
fi
export BFM_DIR="$D"

note() {
    echo "$(date '+%F %T') $*" >>"$LOG" 2>/dev/null
}

if [ ! -f "$D/menu.py" ]; then
    echo "BananaFileManager: $D/menu.py is missing, put the BananaFileManager folder under /data" >&2
    exit 1
fi
mkdir -p "$D" 2>/dev/null

# ---- where PySDL2 comes from: bundled libs first, then PortMaster / system ----
PP="$D/libs"
for p in /data/roms/ports/PortMaster/exlibs /data/portmaster-fix \
         /usr/share/banana/portmaster-fix /usr/share/banana/portmaster; do
    [ -d "$p" ] && PP="$PP:$p"
done
export PYTHONPATH="$PP${PYTHONPATH:+:$PYTHONPATH}"
export PYSDL2_DLL_PATH=/usr/lib
export SDL_VIDEODRIVER=${SDL_VIDEODRIVER:-kmsdrm}
export SDL_KMSDRM_REQUIRE_DRM_MASTER=0
export SDL_KMSDRM_FIRST=${BANANA_TOP:-DSI-2}
# Keep shader caches on the writable data partition: /root is read-only and
# floods the log with "Failed to create /root/.cache".
export XDG_CACHE_HOME="$D/cache"
mkdir -p "$XDG_CACHE_HOME" 2>/dev/null

# Fresh log every launch, the previous one kept as menu.log.prev (the crash you
# want to debug is the one from last time).
[ -s "$D/menu.log" ] && mv -f "$D/menu.log" "$D/menu.log.prev" 2>/dev/null
: >"$D/menu.log" 2>/dev/null

note "=== launch: $(command -v python3) | PYTHONPATH=$PYTHONPATH"
note "    SDL_KMSDRM_FIRST=$SDL_KMSDRM_FIRST BANANA_TOP=$BANANA_TOP"
python3 -c "import sdl2, sdl2.ext, sdl2.sdlttf" 2>>"$LOG" \
    || note "!! sdl2 import failed (the raw error is above)"

python3 "$D/menu.py" >>"$D/menu.log" 2>&1
S=$?
note "menu exit=$S"

# Retry without a fixed panel name: some machines only have DSI-1 / HDMI, and a
# hard-coded DSI-2 makes SDL exit with a black screen.
if [ "$S" -ne 0 ]; then
    ( unset SDL_KMSDRM_FIRST; python3 "$D/menu.py" >>"$D/menu.log" 2>&1 ); S=$?
    note "retry without SDL_KMSDRM_FIRST: exit=$S"
fi

# Still no menu: do not leave the user staring at a black screen, start the
# server so the web UI is reachable.
if [ "$S" -ne 0 ]; then
    note "!! menu unavailable, starting the server directly"
    sh "$D/start.sh" >>"$LOG" 2>&1
    note "start.sh done, listening=$(netstat -lnt 2>/dev/null | grep -c ':8443 ')"
fi

note "If the menu crashes, send $LOG and $D/menu.log to the author"
exit 0
