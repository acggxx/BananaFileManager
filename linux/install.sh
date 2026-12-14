#!/bin/sh
# 在普通 Linux 上把 BananaFileManager 装成当前用户的 systemd 服务。
#
#   sh linux/install.sh              # 装到 ~/.local/share/bananafilemanager
#   sh linux/install.sh --uninstall  # 卸掉（连服务和配置一起）
#
# 想让它在没登录时也开机自启：loginctl enable-linger "$USER"
set -e

SRC=$(cd "$(dirname "$0")/.." && pwd)
APP=BananaFileManager-zh/BananaFileManager.py
DST=${BFM_PREFIX:-$HOME/.local/share/bananafilemanager}
UNIT_DIR=${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user
ENV_FILE=${XDG_CONFIG_HOME:-$HOME/.config}/bananafilemanager.env
UNIT=$UNIT_DIR/bananafilemanager.service

if [ "$1" = "--uninstall" ]; then
    systemctl --user disable --now bananafilemanager.service 2>/dev/null || true
    rm -f "$UNIT"
    systemctl --user daemon-reload 2>/dev/null || true
    echo "已停止并移除服务。程序还在 $DST（配置 $ENV_FILE），要一起删："
    echo "  rm -rf \"$DST\" \"$ENV_FILE\""
    exit 0
fi

[ -f "$SRC/$APP" ] || { echo "找不到 $SRC/$APP，请在仓库里的 linux/ 目录下运行" >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "需要 python3（3.8 以上）" >&2; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' || {
    echo "python3 版本太旧（需要 3.8 以上）：$(python3 -V 2>&1)" >&2; exit 1; }

echo "== 1/3 复制程序到 $DST"
mkdir -p "$DST"
cp -f "$SRC/$APP" "$DST/BananaFileManager.py"

echo "== 2/3 生成服务单元 $UNIT"
mkdir -p "$UNIT_DIR"
sed "s|@APP@|$DST|g" "$SRC/linux/bananafilemanager.service" > "$UNIT"

# 配置：只在第一次生成，之后不动（里面有密码，权限 600）
if [ ! -f "$ENV_FILE" ]; then
    mkdir -p "$(dirname "$ENV_FILE")"
    {
        echo "# BananaFileManager 的启动环境。改完：systemctl --user restart bananafilemanager"
        echo "# 不给 BFM_ROOTS 时服务家目录："
        echo "BFM_ROOTS=home=$HOME"
        echo "BFM_PORT=8080"
        echo "# 在局域网里裸奔不放心就把这两行填上："
        echo "#BFM_USER=me"
        echo "#BFM_PASSWORD=secret"
        echo "# 不想要 https 端口（不需要证书提示）就打开这行："
        echo "#BFM_HTTPS_PORT=0"
    } > "$ENV_FILE"
    chmod 600 "$ENV_FILE"
    echo "   写了配置 $ENV_FILE（权限 600）"
else
    echo "   保留已有配置 $ENV_FILE"
fi

echo "== 3/3 启动服务"
systemctl --user daemon-reload
systemctl --user enable --now bananafilemanager.service

IP=$(ip -4 addr 2>/dev/null | sed -n 's/.*inet \([0-9.]*\)\/.*/\1/p' | grep -v '^127\.' | head -1)
sleep 1
echo
echo "装好了。浏览器打开（同一个 Wi-Fi / 局域网）："
echo "  http://${IP:-<本机IP>}:8080/"
echo "  https://${IP:-<本机IP>}:8443/   （首次要过证书提示：高级 -> 继续访问）"
echo
echo "看状态：systemctl --user status bananafilemanager"
echo "看日志：journalctl --user -u bananafilemanager -f"
echo "改配置：$ENV_FILE 然后 systemctl --user restart bananafilemanager"
echo "别忘了放行防火墙，例如：sudo ufw allow 8080/tcp"
