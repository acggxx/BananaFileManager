#!/bin/sh
# BananaFileManager: 启动 HTTPS 文件管理（守护进程，脱离启动器进程组）
D=${BFM_DIR:-/data/BananaFileManager}
[ -f "$D/BananaFileManager.py" ] || D=$(cd "$(dirname "$0")" && pwd)
export BFM_DIR="$D"
LOG=$D/BananaFileManager.log
running() { netstat -lnt 2>/dev/null | grep -q ':8443 '; }
if running; then
    echo "BananaFileManager 已在运行"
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
    echo "BananaFileManager 已启动: http://${IP:-<掌机IP>}:8080/  (明文更快，无需账号密码)"
else
    echo "启动失败，看日志: $LOG"; tail -10 $LOG
    exit 1
fi
