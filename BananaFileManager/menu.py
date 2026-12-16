#!/usr/bin/env python3
"""BananaFileManager 掌机交互菜单（SDL2/KMSDRM）。

由 Ports/商店入口调用，此时 banana-ui 已让出 DRM master。
单屏掌机：640×480 逻辑画布，显示状态、IP 与二维码；A 开/关服务，Y 开/关防休眠，
B 退出，30 秒无操作自动退出。
RG DS / RG DS Plus（双屏）：自动从 KMS 读面板分辨率（640×480 或 1024×768），
同一份 640×480 逻辑布局缩放到两块屏——上屏为状态/地址/操作卡片，下屏为大幅
二维码与连接提示，两屏同步刷新；上屏三个按钮也支持触摸。BFM_SINGLE_SCREEN=1
可强制单屏，BFM_FORCE_DUAL=1 可在双屏机器上强制双屏（用于调试）。

中英文同一份代码：T(中文, English) 按系统语言取文案——先看 BFM_LANG，再看
/data/banana/settings.conf 的 language=，都没有就中文；系统里找不到中文字体时
说英文，不至于屏幕上一堆方框。

Interactive menu for BananaFileManager on the handheld. Single-screen devices
get the original 640×480 card; RG DS Plus gets a native dual-screen layout:
top screen shows status/addresses/controls, bottom screen shows a large QR
code and connection hints, refreshed together. A toggles the server, Y toggles
the sleep guard, B exits; 30 s idle auto-exits. BFM_SINGLE_SCREEN=1 forces the
single-screen layout, BFM_FORCE_DUAL=1 forces dual-screen for debugging.

Other portability notes: bundled PySDL2 first, fonts searched in several places
(with English fallback when no CJK font exists), and any crash is recorded in
menu.log with a full traceback before the server is started directly.
"""
import os
import sys
import re
import glob
import time
import warnings
import traceback
import subprocess

warnings.filterwarnings("ignore", category=DeprecationWarning)

# 装在哪就在哪跑：脚本/库/字体跟着 menu.py 所在的目录；可变状态（日志、证书、pid）
# 在 BFM_DIR（Store 包指向自己的 data/，Ports/本地包默认就是这一目录）。
# Scripts, libs and fonts live beside menu.py; mutable state (log, cert, pid)
# stays in BFM_DIR (the Store package points it at data/, kept across updates).
_HERE = os.path.dirname(os.path.abspath(__file__))
D = _HERE
LOG = (os.environ.get("BFM_DIR") or _HERE) + "/menu.log"

# ---- 让 sdl2 找得到：包内优先，其次 PortMaster，最后系统 ----
for _p in (
    os.path.join(_HERE, "libs"),
    "/data/roms/ports/PortMaster/exlibs",
    "/data/portmaster-fix",
    "/usr/share/banana/portmaster-fix",
    "/usr/share/banana/portmaster",
):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

os.environ.setdefault("SDL_VIDEODRIVER", "kmsdrm")
os.environ.setdefault("SDL_KMSDRM_REQUIRE_DRM_MASTER", "0")
os.environ.setdefault("PYSDL2_DLL_PATH", "/usr/lib")


def log(m):
    try:
        with open(LOG, "a") as f:
            f.write(time.strftime("%F %T ") + str(m) + "\n")
    except Exception:
        pass


# ---- 字体：优先系统中文像素字体，退到包内 Pixelify（只有拉丁字形） ----
def _first_existing(paths):
    for p in paths:
        if p and os.path.exists(p):
            return p
    return ""


CJK = _first_existing([
    "/usr/share/banana/rnds/fonts/fusion-pixel-12px-proportional-zh_hans.ttf",
    "/usr/share/banana/rnds/fonts/fusion-pixel-12px-proportional-zh_hans.otf",
] + sorted(glob.glob("/usr/share/banana/**/fonts/*zh*.*", recursive=True))
  + sorted(glob.glob("/usr/share/banana/**/fonts/*CJK*.*", recursive=True))
  + sorted(glob.glob("/usr/share/banana/**/fonts/*Noto*.*", recursive=True)))

LATIN = _first_existing([
    "/usr/share/banana/rnds/fonts/PixelifySans-Medium.ttf",
    os.path.join(_HERE, "fonts", "PixelifySans-Medium.ttf"),
] + sorted(glob.glob("/usr/share/banana/**/fonts/*.ttf", recursive=True))
  + sorted(glob.glob("/usr/share/banana/**/fonts/*.otf", recursive=True)))

# 语言：BFM_LANG 强制 > BananaOS 的 /data/banana/settings.conf（language=zh-cn / en-us）
# Language: BFM_LANG first, then BananaOS settings.conf (language=zh-cn / en-us)
_sys_lang = (os.environ.get("BFM_LANG") or "").strip().lower()
if not _sys_lang:
    try:
        for _l in open("/data/banana/settings.conf", encoding="utf-8"):
            if _l.strip().startswith("language") and "=" in _l:
                _sys_lang = _l.split("=", 1)[1].strip().strip('"').lower()
    except OSError:
        pass
# 没中文字体就说英文，别让屏幕上一堆方框；系统语言不是中文也说英文
EN = bool((not CJK) or (_sys_lang and not _sys_lang.startswith("zh")))


def T(zh, en):
    return en if EN else zh



# ---- Pure-Python QR Code (Version 2, 25x25, ECC-L, byte mode, up to 32 bytes) ----
def _qr_matrix(text):
    data = text.encode("utf-8")[:32]
    # Build bit stream: mode 0100 (4b) + len (8b) + data + terminator + pad to 34 bytes
    bits = [0, 1, 0, 0]
    n = len(data)
    for i in range(7, -1, -1):
        bits.append((n >> i) & 1)
    for b in data:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    bits.extend([0] * min(4, 34 * 8 - len(bits)))
    while len(bits) % 8:
        bits.append(0)
    cw = []
    for i in range(0, len(bits), 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[i + j]
        cw.append(v)
    pad = [0xEC, 0x11]
    pi = 0
    while len(cw) < 34:
        cw.append(pad[pi & 1])
        pi += 1

    # Reed-Solomon ECC (10 error correction codewords for V2-L)
    def gf_mul(a, b):
        res = 0
        for _ in range(8):
            if b & 1:
                res ^= a
            hi = a & 0x80
            a = (a << 1) & 0xFF
            if hi:
                a ^= 0x1D
            b >>= 1
        return res

    gen = [1]
    p = 1
    for _ in range(10):
        ng = [0] * (len(gen) + 1)
        for i, c in enumerate(gen):
            ng[i] ^= c
            ng[i + 1] ^= gf_mul(c, p)
        gen = ng
        p = gf_mul(p, 2)
    ecc = list(cw) + [0] * 10
    for i in range(34):
        coef = ecc[i]
        if coef:
            for j in range(1, 11):
                ecc[i + j] ^= gf_mul(gen[j], coef)
    all_cw = cw + ecc[34:]

    sz = 25
    m = [[-1] * sz for _ in range(sz)]
    fn = [[False] * sz for _ in range(sz)]

    def put_finder(r0, c0):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = r0 + dr, c0 + dc
                if 0 <= r < sz and 0 <= c < sz:
                    in7 = 0 <= dr <= 6 and 0 <= dc <= 6
                    on = in7 and (dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4))
                    m[r][c] = 1 if on else 0
                    fn[r][c] = True

    put_finder(0, 0)
    put_finder(0, sz - 7)
    put_finder(sz - 7, 0)

    # Alignment pattern at (18, 18) for Version 2
    for dr in range(-2, 3):
        for dc in range(-2, 3):
            r, c = 18 + dr, 18 + dc
            m[r][c] = 1 if (abs(dr) == 2 or abs(dc) == 2 or (dr == 0 and dc == 0)) else 0
            fn[r][c] = True

    # Timing patterns & dark module
    for i in range(8, sz - 8):
        m[6][i] = m[i][6] = 1 if (i % 2 == 0) else 0
        fn[6][i] = fn[i][6] = True
    m[sz - 8][8] = 1
    fn[sz - 8][8] = True

    # Reserve format info cells
    for i in range(9):
        if i != 6:
            fn[8][i] = fn[i][8] = True
    for i in range(8):
        fn[8][sz - 1 - i] = fn[sz - 1 - i][8] = True

    # Place data bits with mask 0 ((r + c) % 2 == 0)
    stream = []
    for b in all_cw:
        for i in range(7, -1, -1):
            stream.append((b >> i) & 1)
    bi = 0
    col = sz - 1
    up = True
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(sz - 1, -1, -1) if up else range(sz)
        for row in rows:
            for dc in (0, -1):
                c = col + dc
                if not fn[row][c]:
                    bit = stream[bi] if bi < len(stream) else 0
                    bi += 1
                    if (row + c) % 2 == 0:
                        bit ^= 1
                    m[row][c] = bit
        col -= 2
        up = not up

    # Format info for ECC-L (01) + Mask 0 (000) -> 0x77C4 (MSB first)
    fmt = 0x77C4
    coords1 = [(8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 7), (8, 8),
               (7, 8), (5, 8), (4, 8), (3, 8), (2, 8), (1, 8), (0, 8)]
    coords2 = [(sz - 1, 8), (sz - 2, 8), (sz - 3, 8), (sz - 4, 8), (sz - 5, 8),
               (sz - 6, 8), (sz - 7, 8), (8, sz - 8), (8, sz - 7), (8, sz - 6),
               (8, sz - 5), (8, sz - 4), (8, sz - 3), (8, sz - 2), (8, sz - 1)]
    for i in range(15):
        bit = (fmt >> (14 - i)) & 1
        r1, c1 = coords1[i]
        r2, c2 = coords2[i]
        m[r1][c1] = bit
        m[r2][c2] = bit
    return m


NOSLEEP_FILE = "/run/banana/transfer.pid"


def _server_pid():
    try:
        out = subprocess.run(["pgrep", "-f", "BananaFileManager.py"],
                             capture_output=True, text=True, timeout=2).stdout.strip()
        if out:
            return int(out.splitlines()[0])
    except Exception:
        pass
    return os.getpid()


def _proc_start(pid):
    try:
        s = open("/proc/%d/stat" % pid, encoding="utf-8").read()
        fields = s[s.rfind(")") + 2:].split()
        return fields[19]
    except Exception:
        return ""


def nosleep_on():
    try:
        raw = open(NOSLEEP_FILE, encoding="utf-8").read().strip().split()
        if not raw:
            return False
        pid = int(raw[0])
        return os.path.exists("/proc/%d" % pid)
    except Exception:
        return False


def toggle_nosleep():
    try:
        if nosleep_on():
            os.unlink(NOSLEEP_FILE)
            return False
        pid = _server_pid()
        st = _proc_start(pid)
        os.makedirs(os.path.dirname(NOSLEEP_FILE), exist_ok=True)
        with open(NOSLEEP_FILE, "w", encoding="utf-8") as f:
            f.write(("%d %s\n" % (pid, st)) if st else ("%d\n" % pid))
        return True
    except OSError:
        return nosleep_on()

def running():
    try:
        out = subprocess.run(["netstat", "-lnt"], capture_output=True, text=True, timeout=2).stdout
        return bool(re.search(r":(?:8080|8443)\s", out))
    except Exception:
        return False


def ips():
    out = []
    try:
        txt = subprocess.run(["ip", "-4", "addr"], capture_output=True, text=True, timeout=2).stdout
        for line in txt.splitlines():
            m = re.search(r"inet\s+([0-9.]+)/", line)
            if m and not m.group(1).startswith("127."):
                out.append(m.group(1))
    except Exception:
        pass
    return sorted(set(out))


def control(start):
    subprocess.run(["sh", D + ("/start.sh" if start else "/stop.sh")],
                   capture_output=True, timeout=20)


def start_server_direct():
    """菜单起不来的兜底：把服务直接拉起来（daemon 自己脱离，Ports 退出也不影响）。"""
    try:
        subprocess.run(["sh", D + "/start.sh"], capture_output=True, timeout=20)
        log("fallback: start.sh 已执行, running=%s" % running())
    except Exception:
        log("fallback start.sh failed:\n" + traceback.format_exc())


# retrogame_joypad 的按钮编号来自 PortMaster/gamecontrollerdb.txt：
#   190000004b4800000111000000010000,retrogame_joypad,a:b1,b:b0,...
# 注意 A 是 1、B 是 0（和常见的 Xbox 顺序相反）
BTN_A = 1
BTN_B = 0
BTN_Y = 3


def main():
    import sdl2
    import sdl2.ext
    import sdl2.sdlttf as ttf

    if ttf.TTF_Init() != 0:
        log("TTF init failed: %s" % sdl2.SDL_GetError())
        return 1
    sdl2.SDL_Init(sdl2.SDL_INIT_VIDEO | sdl2.SDL_INIT_JOYSTICK)

    # RG DS / RG DS Plus 都有两块面板：从 KMS 读真实分辨率（RG DS 640×480，
    # RG DS Plus 1024×768），按 4:3 缩放到同一份 640×480 逻辑布局。
    # 其它掌机只有一块屏，继续走原来的 sdl2.ext 单窗口路径。
    wins, renderers = [], []
    win, renderer = None, None
    dual = False
    panel_w, panel_h = 640, 480
    ndisp = sdl2.SDL_GetNumVideoDisplays()
    if ndisp:
        mode = sdl2.SDL_DisplayMode()
        if sdl2.SDL_GetDesktopDisplayMode(0, mode) == 0 and mode.w > 0 and mode.h > 0:
            panel_w, panel_h = mode.w, mode.h
    log("panel mode: %dx%d, displays=%d" % (panel_w, panel_h, ndisp))
    if (ndisp >= 2
            and not os.environ.get("BFM_SINGLE_SCREEN")
            and os.environ.get("BFM_FORCE_DUAL") != "0"):
        try:
            for x in (0, panel_w):
                w = sdl2.SDL_CreateWindow(b"BananaFileManager", x, 0, panel_w, panel_h,
                                          sdl2.SDL_WINDOW_FULLSCREEN | sdl2.SDL_WINDOW_SHOWN)
                if not w:
                    raise RuntimeError("SDL_CreateWindow(x=%d): %s" % (x, sdl2.SDL_GetError()))
                r = sdl2.SDL_CreateRenderer(
                    w, -1, sdl2.SDL_RENDERER_ACCELERATED | sdl2.SDL_RENDERER_PRESENTVSYNC)
                if not r:
                    r = sdl2.SDL_CreateRenderer(w, -1, sdl2.SDL_RENDERER_SOFTWARE)
                if not r:
                    raise RuntimeError("SDL_CreateRenderer(x=%d): %s" % (x, sdl2.SDL_GetError()))
                log("window x=%d -> display %d (%dx%d)" % (
                    x, sdl2.SDL_GetWindowDisplayIndex(w), panel_w, panel_h))
                wins.append(w)
                renderers.append(r)
            dual = True
        except Exception:
            log("dual screen init failed, fallback to single:\n" + traceback.format_exc())
            for r in renderers:
                sdl2.SDL_DestroyRenderer(r)
            for w in wins:
                sdl2.SDL_DestroyWindow(w)
            wins, renderers = [], []
    if not dual:
        # 用 sdl2.ext 高层 API（PortMaster 同款）——底层窗口在部分屏上报 CRTC 错误
        win = sdl2.ext.Window("BananaFileManager", size=(640, 480),
                              flags=sdl2.SDL_WINDOW_FULLSCREEN)
        win.show()
        renderer = sdl2.ext.Renderer(win)

    cjk = CJK or LATIN
    latin = LATIN or CJK
    fs = (panel_w / 640.0) if dual else 1.0
    fbig = ttf.TTF_OpenFont(latin.encode(), int(34 * fs))
    fmed = ttf.TTF_OpenFont(cjk.encode(), int(22 * fs))
    fsmall = ttf.TTF_OpenFont(cjk.encode(), int(18 * fs))
    if not fbig or not fmed or not fsmall:
        log("font open failed: cjk=%r latin=%r err=%s" % (CJK, LATIN, sdl2.SDL_GetError()))
        return 1

    # 关键：必须打开手柄设备，否则 SDL 只枚举不收事件，JOYBUTTONDOWN 永远不来
    joy = sdl2.SDL_JoystickOpen(0)
    if joy:
        sdl2.SDL_JoystickEventState(sdl2.SDL_ENABLE)
        log("joystick opened: %s buttons=%d" % (
            sdl2.SDL_JoystickName(joy), sdl2.SDL_JoystickNumButtons(joy)))
    else:
        log("joystick open failed: %s" % sdl2.SDL_GetError())
    log("menu started (cjk=%r en=%s driver=%s/%s dual=%s displays=%d panel=%dx%d scale=%.2f)" % (
        CJK, EN, os.environ.get("SDL_VIDEODRIVER"), os.environ.get("SDL_KMSDRM_FIRST"),
        dual, ndisp, panel_w, panel_h, fs))

    event = sdl2.SDL_Event()
    view_w, view_h = (panel_w, panel_h) if dual else (640, 480)
    top_wid = sdl2.SDL_GetWindowID(wins[0]) if dual else sdl2.SDL_GetWindowID(win.window)
    start_ts = time.time()
    last_draw = 0
    msg = ""
    msg_until = 0
    done = False

    PAL = dict(
        BG=(30, 34, 51), GRID=(37, 42, 64), CARD=(36, 40, 59), PANEL=(26, 30, 46),
        EDGE=(59, 66, 97), BORDER=(86, 95, 137), GOLD=(245, 197, 66),
        GREEN=(115, 218, 202), GREEN2=(158, 206, 106), BLUE=(122, 162, 247),
        BODY=(192, 202, 245), GRAY=(154, 165, 206), DIM=(120, 124, 153), INK=(26, 27, 38),
    )

    def _tools(r, logical, k=1.0):
        sdl2.SDL_RenderSetLogicalSize(r, logical[0], logical[1])

        def px(v):
            return int(round(v * k))

        def rect(x, y, w, h, col):
            sdl2.SDL_SetRenderDrawColor(r, col[0], col[1], col[2], 255)
            sdl2.SDL_RenderFillRect(r, sdl2.SDL_Rect(px(x), px(y), px(w), px(h)))

        def box(x, y, w, h, fill, border, bw=2):
            rect(x, y, w, h, border)
            rect(x + bw, y + bw, w - 2 * bw, h - 2 * bw, fill)

        def text(font, s_txt, x, y, col, center=False, right=False):
            surf = ttf.TTF_RenderUTF8_Blended(font, s_txt.encode("utf-8"),
                                              sdl2.SDL_Color(col[0], col[1], col[2], 255))
            if not surf:
                return 0
            tex = sdl2.SDL_CreateTextureFromSurface(r, surf)
            w, h = surf.contents.w, surf.contents.h
            if tex:
                dx = px(x) - w // 2 if center else (px(x) - w if right else px(x))
                sdl2.SDL_RenderCopy(r, tex, None, sdl2.SDL_Rect(dx, px(y), w, h))
                sdl2.SDL_DestroyTexture(tex)
            sdl2.SDL_FreeSurface(surf)
            return h

        return rect, box, text

    def _state():
        return running(), nosleep_on(), ips()

    def _card(rect, box, text, on, ns, addrs):
        """原来的 640×480 卡片；上屏传 k=1.6 即可原生铺满 1024×768。"""
        P = PAL
        rect(0, 0, 640, 480, P["BG"])
        for gy in range(0, 480, 16):
            rect(0, gy, 640, 1, P["GRID"])
        for gx in range(0, 640, 16):
            rect(gx, 0, 1, 480, P["GRID"])

        box(24, 20, 592, 440, P["CARD"], P["BORDER"], 2)
        box(44, 40, 552, 58, P["PANEL"], P["EDGE"], 2)
        text(fbig, "BananaFileManager", 64, 48, P["GOLD"])
        text(fsmall, T("无线文件传输", "Wi-Fi File Server"), 576, 60, P["GRAY"], right=True)

        box(44, 110, 552, 56, P["PANEL"], (65, 166, 181) if on else P["EDGE"], 2)
        if on:
            box(60, 123, 124, 30, (31, 77, 58), (79, 214, 190), 2)
            text(fsmall, T("● 运行中", "● Running"), 122, 128, P["GREEN"], center=True)
        else:
            box(60, 123, 124, 30, (51, 56, 77), P["BORDER"], 2)
            text(fsmall, T("○ 未运行", "○ Stopped"), 122, 128, (169, 177, 214), center=True)
        text(fsmall, T("HTTP 8080 / HTTPS 8443", "HTTP 8080 / HTTPS 8443"), 198, 129, P["BODY"])
        if ns:
            box(446, 123, 134, 30, (58, 46, 22), P["GOLD"], 2)
            text(fsmall, T("防休眠: 开", "Awake: ON"), 513, 128, P["GOLD"], center=True)
        else:
            box(446, 123, 134, 30, (40, 44, 62), P["EDGE"], 1)
            text(fsmall, T("防休眠: 关", "Awake: OFF"), 513, 128, P["DIM"], center=True)

        box(44, 178, 552, 188, P["PANEL"], P["EDGE"], 1)
        text(fsmall, T("电脑或手机浏览器打开（右侧可扫码）：", "Open in browser (or scan QR):"),
             64, 192, P["GRAY"])
        ay = 224
        if addrs:
            for ip in addrs[:2]:
                text(fmed, "http://%s:8080/" % ip, 68, ay, P["GREEN2"])
                ay += 28
                text(fsmall, "https://%s:8443/" % ip, 68, ay, (250, 245, 200))
                ay += 26
            qm = _qr_matrix("http://%s:8080/" % addrs[0])
            qsz = len(qm)
            cell = 5
            qx, qy = 446, 200
            rect(qx - 6, qy - 6, qsz * cell + 12, qsz * cell + 12, (255, 255, 255))
            for rr in range(qsz):
                for cc in range(qsz):
                    if qm[rr][cc]:
                        rect(qx + cc * cell, qy + rr * cell, cell, cell, P["INK"])
            text(fsmall, T("手机扫码直达", "Scan to open"),
                 qx + (qsz * cell) // 2, qy + qsz * cell + 10, P["DIM"], center=True)
        else:
            text(fmed, T("未检测到局域网连接", "No network detected"), 68, ay, (247, 118, 142))
        if dual:
            text(fsmall, T("下屏有大二维码 · 传大文件按 Y 防休眠",
                           "Big QR on lower screen · Press Y for Awake"), 64, 338, P["DIM"])
        else:
            text(fsmall, T("无需账号密码 · 传大文件建议按 Y 开启防休眠",
                           "No password · Press Y for Awake on large files"), 64, 338, P["DIM"])

        if msg and time.time() < msg_until:
            box(44, 344, 552, 28, (47, 53, 73), P["BLUE"], 1)
            text(fsmall, msg, 320, 348, (255, 205, 110), center=True)

        box(44, 386, 176, 52, P["GOLD"], P["GOLD"], 2)
        text(fsmall, "[A] " + (T("停止服务", "Stop") if on else T("启动服务", "Start")),
             132, 401, P["INK"], center=True)
        box(232, 386, 176, 52, (47, 53, 73), P["GOLD"] if ns else P["GREEN"], 2)
        text(fsmall, "[Y] " + (T("关防休眠", "Awake OFF") if ns else T("开防休眠", "Awake ON")),
             320, 401, P["GOLD"] if ns else P["GREEN"], center=True)
        box(420, 386, 176, 52, (47, 53, 73), P["BLUE"], 2)
        text(fsmall, T("[B] 返回主菜单", "[B] Exit"), 508, 401, (224, 230, 255), center=True)

    def draw_single(on, ns, addrs):
        rect, box, text = _tools(renderer.renderer, (640, 480))
        _card(rect, box, text, on, ns, addrs)
        renderer.present()

    def draw_top(on, ns, addrs):
        rect, box, text = _tools(renderers[0], (panel_w, panel_h), fs)
        _card(rect, box, text, on, ns, addrs)
        sdl2.SDL_RenderPresent(renderers[0])

    def draw_bottom(on, ns, addrs):
        # 下屏也按 640×480 逻辑坐标画，再按面板分辨率缩放：RG DS 原生 1:1，
        # RG DS Plus 放大到 1024×768；同一份布局覆盖两块屏。
        rect, box, text = _tools(renderers[1], (panel_w, panel_h), fs)
        P = PAL
        rect(0, 0, 640, 480, P["BG"])
        for gy in range(0, 480, 16):
            rect(0, gy, 640, 1, P["GRID"])
        for gx in range(0, 640, 16):
            rect(gx, 0, 1, 480, P["GRID"])
        box(24, 20, 592, 440, P["CARD"], P["BORDER"], 2)

        text(fbig, T("扫码连接", "Scan to connect"), 320, 28, P["GOLD"], center=True)
        text(fsmall, T("手机 / 电脑与掌机连接同一 Wi-Fi",
                       "Phone / PC must join the same Wi-Fi"), 320, 68, P["GRAY"], center=True)

        if addrs:
            url = "http://%s:8080/" % addrs[0]
            qm = _qr_matrix(url)
            cell = 9
            qsz = len(qm)
            qx = (640 - qsz * cell) // 2
            qy = 92
            rect(qx - 7, qy - 7, qsz * cell + 14, qsz * cell + 14, (255, 255, 255))
            for rr in range(qsz):
                for cc in range(qsz):
                    if qm[rr][cc]:
                        rect(qx + cc * cell, qy + rr * cell, cell, cell, P["INK"])
            text(fmed, url, 320, qy + qsz * cell + 14, P["GREEN2"], center=True)
            text(fsmall, "https://%s:8443/" % addrs[0], 320,
                 qy + qsz * cell + 40, (250, 245, 200), center=True)
        else:
            box(60, 110, 520, 220, (51, 56, 77), (247, 118, 142), 2)
            text(fmed, T("未检测到局域网连接", "No network detected"),
                 320, 200, (247, 118, 142), center=True)
            text(fsmall, T("连上 Wi-Fi 后再按 B 重进", "Connect Wi-Fi, then press B and re-open"),
                 320, 250, P["GRAY"], center=True)

        box(40, 374, 260, 36, (31, 77, 58) if on else (51, 56, 77),
            (79, 214, 190) if on else P["BORDER"], 2)
        text(fsmall, ("● " + T("服务运行中", "Server running")) if on
             else ("○ " + T("服务未启动", "Server stopped")),
             170, 382, P["GREEN"] if on else (169, 177, 214), center=True)
        box(340, 374, 260, 36, (58, 46, 22) if ns else (40, 44, 62),
            P["GOLD"] if ns else P["EDGE"], 2)
        text(fsmall, T("防休眠 开", "Awake ON") if ns else T("防休眠 关", "Awake OFF"),
             470, 382, P["GOLD"] if ns else P["DIM"], center=True)

        text(fsmall, T("A 启动/停止   Y 防休眠   B 返回主菜单",
                       "A Start/Stop   Y Awake   B Exit"), 320, 424, P["DIM"], center=True)
        if msg and time.time() < msg_until:
            box(60, 448, 520, 24, (47, 53, 73), P["BLUE"], 1)
            text(fsmall, msg, 320, 452, (255, 205, 110), center=True)
        sdl2.SDL_RenderPresent(renderers[1])

    def draw_all():
        on, ns, addrs = _state()
        if dual:
            draw_top(on, ns, addrs)
            draw_bottom(on, ns, addrs)
        else:
            draw_single(on, ns, addrs)

    def toggle():
        nonlocal msg, msg_until
        on = running()
        msg = T("正在", "working:") + (T("停止", " stop") if on else T("启动", " start")) + T(" 服务…", " service...")
        msg_until = time.time() + 20
        draw_all()                       # 先把提示画出来，别让界面像卡住
        control(not on)
        now_on = running()
        if now_on == on:
            msg = T("操作没生效，请查看 menu.log", "did nothing, see menu.log")
        else:
            msg = T("服务已", "service ") + (T("启动", "started") if now_on else T("停止", "stopped"))
        msg_until = time.time() + 4
        log("toggle: running %s -> %s" % (on, now_on))

    def toggle_awake():
        nonlocal msg, msg_until
        st_ns = toggle_nosleep()
        msg = T("防休眠已开启（合盖不断连）", "Awake ON (lid-safe)") if st_ns else T("防休眠已关闭", "Awake OFF")
        msg_until = time.time() + 3
        draw_all()

    try:
        while not done:
            if time.time() - start_ts > 30:
                log("timeout, auto exit")
                break
            while sdl2.SDL_PollEvent(event):
                if event.type == sdl2.SDL_QUIT:
                    done = True
                elif event.type == sdl2.SDL_JOYBUTTONDOWN:
                    b = event.jbutton.button
                    log("joy button %d" % b)
                    if b == BTN_A:
                        toggle()
                    elif b == BTN_Y:
                        toggle_awake()
                    elif b == BTN_B:
                        done = True
                    start_ts = time.time()
                elif event.type == sdl2.SDL_KEYDOWN:
                    k = event.key.keysym.sym
                    if k in (sdl2.SDLK_RETURN, sdl2.SDLK_SPACE):
                        toggle()
                    elif k == sdl2.SDLK_y:
                        toggle_awake()
                    elif k == sdl2.SDLK_ESCAPE:
                        done = True
                    start_ts = time.time()
                elif event.type == sdl2.SDL_MOUSEBUTTONDOWN:
                    # RG DS 是触摸屏；上屏三个按钮的命中区和画出来的卡片一致。
                    if event.button.windowID == top_wid:
                        lx = int(event.button.x * 640.0 / view_w)
                        ly = int(event.button.y * 480.0 / view_h)
                        if 386 <= ly <= 438:
                            if 44 <= lx <= 220:
                                toggle()
                            elif 232 <= lx <= 408:
                                toggle_awake()
                            elif 420 <= lx <= 596:
                                done = True
                    start_ts = time.time()
            now = time.time()
            if now - last_draw > 0.5:
                draw_all(); last_draw = now
            sdl2.SDL_Delay(40)
    finally:
        if joy:
            sdl2.SDL_JoystickClose(joy)
        for r in renderers:
            sdl2.SDL_DestroyRenderer(r)
        for w in wins:
            sdl2.SDL_DestroyWindow(w)
        if renderer is not None:
            sdl2.SDL_DestroyRenderer(renderer.renderer)
        if win is not None:
            sdl2.SDL_DestroyWindow(win.window)
        ttf.TTF_CloseFont(fbig); ttf.TTF_CloseFont(fmed); ttf.TTF_CloseFont(fsmall)
        ttf.TTF_Quit(); sdl2.SDL_Quit()
        log("menu exited (dual=%s)" % dual)
    return 0


if __name__ == "__main__":
    try:
        rc = main()
    except SystemExit:
        raise
    except BaseException:
        # 菜单起不来（缺库、屏不对、字体没有、手柄异常……）都走这里：
        # 把真相写进日志，服务照样拉起来，用户至少还能用网页
        log("menu crashed:\n" + traceback.format_exc())
        start_server_direct()
        rc = 0
    sys.exit(rc)
