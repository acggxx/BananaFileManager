#!/bin/sh
# 停止 BananaFileManager（优先用 pid 文件，兜底按名字匹配）
D=${BFM_DIR:-/data/BananaFileManager}
[ -f "$D/BananaFileManager.py" ] || D=$(cd "$(dirname "$0")" && pwd)
PIDF=$D/BananaFileManager.pid
killed=0
if [ -f "$PIDF" ]; then
    P=$(cat "$PIDF" 2>/dev/null)
    if [ -n "$P" ] && kill -0 "$P" 2>/dev/null; then
        kill "$P" 2>/dev/null && killed=1
    fi
    rm -f "$PIDF"
fi
[ "$killed" = 0 ] && pkill -f "$D/BananaFileManager.py" 2>/dev/null && killed=1
# 等端口真正释放（最多 3 秒），否则紧接着 start 会误判「已在运行」
i=0
while [ $i -lt 30 ] && netstat -lnt 2>/dev/null | grep -q ':8443 '; do
    sleep 0.1
    i=$((i+1))
done
[ "$killed" = 1 ] && echo "BananaFileManager 已停止" || echo "本来就没运行"
