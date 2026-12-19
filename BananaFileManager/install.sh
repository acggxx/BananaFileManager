#!/bin/sh
# BananaFileManager 一键安装（在掌机上以 root 运行）
#   tar xzf BananaFileManager-2.5.tar.gz -C /data
#   sh /data/BananaFileManager/install.sh
# 会自动安装到 /data/BananaFileManager、装好 Ports 入口和图标、然后启动服务。
#
# One-shot installer (run as root on the handheld):
#   tar xzf BananaFileManager-2.5.tar.gz -C /data
#   sh /data/BananaFileManager/install.sh
# Installs to /data/BananaFileManager, adds the Ports entry and icon, starts the server.
set -e

SRC=$(cd "$(dirname "$0")" && pwd)
DST=/data/BananaFileManager
PORTS=/data/roms/ports

# 提示语跟系统语言走：BFM_LANG > settings.conf 的 language= > $LANG；认不出来按中文
# Messages follow the system language; anything but an explicit en* prints Chinese.
try_lang() { sed -n 's/^[[:space:]]*language[[:space:]]*=[[:space:]]*//p' "$1" 2>/dev/null | head -1; }
SYS_LANG=${BFM_LANG:-$(try_lang /data/banana/settings.conf)}
[ -z "$SYS_LANG" ] && SYS_LANG=${LANG:-}
SYS_LANG=$(printf '%s' "$SYS_LANG" | tr -d '"' | tr 'A-Z' 'a-z')
MSG_EN=""
case "$SYS_LANG" in en*) MSG_EN=1 ;; esac
say() { if [ -n "$MSG_EN" ]; then printf '%s\n' "$2"; else printf '%s\n' "$1"; fi; }

say "== BananaFileManager 安装 ==" "== BananaFileManager install =="
say "源目录: $SRC" "source: $SRC"

# 装到别处时（DST 与 SRC 不同）先把自己整个拷过去（含 libs/ 里的 sdl2、fonts/、cert/）
if [ "$SRC" != "$DST" ]; then
    mkdir -p "$DST"
    cp -rf "$SRC/." "$DST/" 2>/dev/null || true
fi

# 证书：已有就保留（避免覆盖自己生成过的），没有就用包里的
if [ ! -f "$DST/cert/cert.pem" ]; then
    mkdir -p "$DST/cert"
    cp -f "$SRC/cert/cert.pem" "$SRC/cert/key.pem" "$DST/cert/"
    say "已安装自签证书（10 年有效）" "Installed the self-signed certificate (valid for 10 years)"
else
    say "保留已有证书" "Keeping the existing certificate"
fi

# Ports 入口 + 图标：压缩包解到 /data 时在 ../roms/ports；单独装时在 $SRC/ports、$SRC/images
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
    say "已装 Ports 入口：Ports -> BananaFileManager" "Ports entry installed: Ports -> BananaFileManager"
else
    say "没找到 $PORTS，跳过菜单入口（网页功能不受影响）" \
        "No $PORTS here, skipping the menu entry (the web UI still works)"
fi

chmod +x "$DST/start.sh" "$DST/stop.sh" "$PORTS/BananaFileManager.sh" 2>/dev/null || true

sh "$DST/stop.sh" >/dev/null 2>&1 || true
sh "$DST/start.sh"

IP=$(ip -4 addr 2>/dev/null | sed -n 's/.*inet \([0-9.]*\)\/.*/\1/p' | grep -v '^127\.' | head -1)
echo
say "安装完成。电脑浏览器打开（推荐第一个，明文更快、无证书提示）：" \
    "Done. Open this in a browser on your PC (the first one is faster: plain HTTP, no certificate prompt):"
say "  http://${IP:-<掌机IP>}:8080/" "  http://${IP:-<handheld-ip>}:8080/"
say "  https://${IP:-<掌机IP>}:8443/   (首次要过证书提示：高级 -> 继续访问)" \
    "  https://${IP:-<handheld-ip>}:8443/   (first visit: Advanced -> Proceed)"
