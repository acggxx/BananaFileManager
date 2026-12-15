#!/bin/sh
# BananaFileManager: 启动文件管理服务（守护进程，脱离启动器进程组）
# Start the file server as a daemon that leaves the launcher's process group.
D=${BFM_DIR:-/data/BananaFileManager}
[ -f "$D/BananaFileManager.py" ] || D=$(cd "$(dirname "$0")" && pwd)
export BFM_DIR="$D"
LOG=$D/BananaFileManager.log
running() { netstat -lnt 2>/dev/null | grep -q ':8443 '; }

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
mkdir -p $D
cd $D
# --daemon 让 Python 双 fork 脱离终端/会话/进程组，Ports 启动器清理进程组时不会杀掉它
python3 $D/BananaFileManager.py --daemon
# 快速轮询最多 0.6 秒（daemon 双 fork 后端口通常立刻就绪，缩短 Ports 黑屏时间）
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
    say "启动失败，看日志: $LOG" "Failed to start, see the log: $LOG"; tail -10 $LOG
    exit 1
fi
