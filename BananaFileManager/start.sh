#!/bin/sh
# BananaFileManager: 启动文件管理服务（守护进程，脱离启动器进程组）
# Start the file server as a daemon that leaves the launcher's process group.
# 脚本随包目录走；可变状态（证书/日志/pid）在 BFM_DIR（Store 包为 data/，其余默认包目录）
# Scripts stay with the package; state (cert/log/pid) lives in BFM_DIR (data/ in the Store).
APP=$(cd "$(dirname "$0")" && pwd)
STATE=${BFM_DIR:-$APP}
export BFM_DIR="$STATE"
LOG=$STATE/BananaFileManager.log
running() { netstat -lnt 2>/dev/null | grep -Eq ':(8080|8443) '; }

# 提示语跟系统语言走：BFM_LANG > settings.conf 的 language= > $LANG；认不出来按中文
try_lang() { sed -n 's/^[[:space:]]*language[[:space:]]*=[[:space:]]*//p' "$1" 2>/dev/null | head -1; }
SYS_LANG=${BFM_LANG:-$(try_lang /data/banana/settings.conf)}
[ -z "$SYS_LANG" ] && SYS_LANG=${LANG:-}
SYS_LANG=$(printf '%s' "$SYS_LANG" | tr -d '"' | tr 'A-Z' 'a-z')
MSG_EN=""
case "$SYS_LANG" in en*) MSG_EN=1 ;; esac
say() { if [ -n "$MSG_EN" ]; then printf '%s\n' "$2"; else printf '%s\n' "$1"; fi; }

if running; then
    say "BananaFileManager 已在运行" "BananaFileManager is already running"
    exit 0
fi
mkdir -p "$STATE"
cd "$STATE"
# --daemon 让 Python 双 fork 脱离终端/会话/进程组，启动器清理进程组时不会杀掉它
python3 "$APP/BananaFileManager.py" --daemon
# 快速轮询最多 0.6 秒（daemon 双 fork 后端口通常立刻就绪）
i=0
while [ $i -lt 12 ]; do
    running && break
    sleep 0.05
    i=$((i+1))
done
if running; then
    IP=$(ip -4 addr 2>/dev/null | sed -n 's/.*inet \([0-9.]*\)\/.*/\1/p' | grep -v '^127\.' | head -1)
    say "BananaFileManager 已启动: http://${IP:-<掌机IP>}:8080/  (明文更快，无需账号密码)" \
        "BananaFileManager is up: http://${IP:-<handheld-ip>}:8080/  (plain HTTP is faster, no login)"
else
    say "启动失败，看日志: $LOG" "Failed to start, see the log: $LOG"; tail -10 "$LOG"
    exit 1
fi
