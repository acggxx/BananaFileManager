#!/bin/sh
# 停止 BananaFileManager（优先用 pid 文件，兜底按名字匹配）
# Stop BananaFileManager (pid file first, name match as a fallback).
APP=$(cd "$(dirname "$0")" && pwd)
STATE=${BFM_DIR:-$APP}
export BFM_DIR="$STATE"
PIDF=$STATE/BananaFileManager.pid
killed=0
if [ -f "$PIDF" ]; then
    P=$(cat "$PIDF" 2>/dev/null)
    if [ -n "$P" ] && kill -0 "$P" 2>/dev/null; then
        kill "$P" 2>/dev/null && killed=1
    fi
    rm -f "$PIDF"
fi
[ "$killed" = 0 ] && pkill -f "$APP/BananaFileManager.py" 2>/dev/null && killed=1
# 等端口真正释放（最多 3 秒），否则紧接着 start 会误判「已在运行」
i=0
while [ $i -lt 30 ] && netstat -lnt 2>/dev/null | grep -Eq ':(8080|8443) '; do
    sleep 0.1
    i=$((i+1))
done

# 提示语跟系统语言走：BFM_LANG > settings.conf 的 language= > $LANG；认不出来按中文
try_lang() { sed -n 's/^[[:space:]]*language[[:space:]]*=[[:space:]]*//p' "$1" 2>/dev/null | head -1; }
SYS_LANG=${BFM_LANG:-$(try_lang /data/banana/settings.conf)}
[ -z "$SYS_LANG" ] && SYS_LANG=${LANG:-}
SYS_LANG=$(printf '%s' "$SYS_LANG" | tr -d '"' | tr 'A-Z' 'a-z')
MSG_EN=""
case "$SYS_LANG" in en*) MSG_EN=1 ;; esac
say() { if [ -n "$MSG_EN" ]; then printf '%s\n' "$2"; else printf '%s\n' "$1"; fi; }

if [ "$killed" = 1 ]; then
    say "BananaFileManager 已停止" "BananaFileManager stopped"
else
    say "本来就没运行" "It was not running"
fi
