#!/usr/bin/env python3
"""Interactive menu for BananaFileManager on the handheld (SDL2/KMSDRM, sdl2.ext like PortMaster).

Called from the Ports entry, after banana-ui has released DRM master.
Shows the server state and all IP addresses; A toggles the server, B exits; 30 s idle auto-exit.

The 1.6 changes are all about running on any machine:
  * sdl2 (PySDL2) prefers the bundled libs/sdl2, so the menu starts without PortMaster;
  * fonts are searched in several places (including the bundled Pixelify); with no CJK font
    the menu switches to English; exceptions land in menu.log with a traceback, and the server
    is started anyway so the screen is never just black.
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

# Run from wherever it is installed: BFM_DIR first, then the standard path, then this folder
# (on a second card under roms/ports the standard path is missing, so the real path wins)
_HERE = os.path.dirname(os.path.abspath(__file__))
D = os.environ.get("BFM_DIR") or (
    "/data/BananaFileManager" if os.path.exists("/data/BananaFileManager/menu.py") else _HERE)
LOG = D + "/menu.log"

# ---- make sdl2 importable: bundled libs first, then PortMaster, then the system ----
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


# ---- fonts: system CJK pixel font first, then the bundled Pixelify (Latin glyphs only) ----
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

EN = True  # the English edition always renders English


def T(zh, en):
    return en if EN else zh


def running():
    try:
        return ":8443 " in subprocess.run(["netstat", "-lnt"], capture_output=True,
                                          text=True, timeout=2).stdout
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
    """Last resort when the menu cannot start: run the server directly (it daemonises itself)."""
    try:
        subprocess.run(["sh", D + "/start.sh"], capture_output=True, timeout=20)
        log("fallback: start.sh ran, running=%s" % running())
    except Exception:
        log("fallback start.sh failed:\n" + traceback.format_exc())


# retrogame_joypad button numbers come from PortMaster/gamecontrollerdb.txt:
#   190000004b4800000111000000010000,retrogame_joypad,a:b1,b:b0,...
# note: A is 1 and B is 0 (the opposite of the usual Xbox order)
BTN_A = 1
BTN_B = 0


def main():
    import sdl2
    import sdl2.ext
    import sdl2.sdlttf as ttf

    if ttf.TTF_Init() != 0:
        log("TTF init failed: %s" % sdl2.SDL_GetError())
        return 1
    sdl2.SDL_Init(sdl2.SDL_INIT_VIDEO | sdl2.SDL_INIT_JOYSTICK)
    # high-level sdl2.ext API (same as PortMaster); raw SDL_CreateWindow hits CRTC errors here
    win = sdl2.ext.Window("BananaFileManager", size=(640, 480), flags=sdl2.SDL_WINDOW_FULLSCREEN)
    win.show()
    renderer = sdl2.ext.Renderer(win)

    cjk = CJK or LATIN
    latin = LATIN or CJK
    fbig = ttf.TTF_OpenFont(latin.encode(), 34)
    fmed = ttf.TTF_OpenFont(cjk.encode(), 22)
    fsmall = ttf.TTF_OpenFont(cjk.encode(), 18)
    if not fbig or not fmed or not fsmall:
        log("font open failed: cjk=%r latin=%r err=%s" % (CJK, LATIN, sdl2.SDL_GetError()))
        return 1

    # important: the pad must be opened, otherwise SDL only enumerates and never delivers events
    joy = sdl2.SDL_JoystickOpen(0)
    if joy:
        sdl2.SDL_JoystickEventState(sdl2.SDL_ENABLE)
        log("joystick opened: %s buttons=%d" % (
            sdl2.SDL_JoystickName(joy), sdl2.SDL_JoystickNumButtons(joy)))
    else:
        log("joystick open failed: %s" % sdl2.SDL_GetError())
    log("menu started (cjk=%r en=%s driver=%s/%s)" % (
        CJK, EN, os.environ.get("SDL_VIDEODRIVER"), os.environ.get("SDL_KMSDRM_FIRST")))

    event = sdl2.SDL_Event()
    start_ts = time.time()
    last_draw = 0
    msg = ""
    msg_until = 0
    done = False

    def draw():
        sdl2.SDL_RenderSetLogicalSize(renderer.renderer, 640, 480)
        r = renderer.renderer

        def rect(x, y, w, h, col):
            sdl2.SDL_SetRenderDrawColor(r, col[0], col[1], col[2], 255)
            sdl2.SDL_RenderFillRect(r, sdl2.SDL_Rect(x, y, w, h))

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
                dx = x - w // 2 if center else (x - w if right else x)
                sdl2.SDL_RenderCopy(r, tex, None, sdl2.SDL_Rect(dx, y, w, h))
                sdl2.SDL_DestroyTexture(tex)
            sdl2.SDL_FreeSurface(surf)
            return h

        # BananaOS pixel-card palette (consistent with Syncthing / LinkSave / NetBoost)
        BG = (30, 34, 51)
        GRID = (37, 42, 64)
        CARD = (36, 40, 59)
        PANEL = (26, 30, 46)
        EDGE = (59, 66, 97)
        BORDER = (86, 95, 137)
        GOLD = (245, 197, 66)
        GREEN = (115, 218, 202)
        GREEN2 = (158, 206, 106)
        BLUE = (122, 162, 247)
        BODY = (192, 202, 245)
        GRAY = (154, 165, 206)
        DIM = (120, 124, 153)
        INK = (26, 27, 38)

        # Background + 16px pixel grid
        rect(0, 0, 640, 480, BG)
        for gy in range(0, 480, 16):
            rect(0, gy, 640, 1, GRID)
        for gx in range(0, 640, 16):
            rect(gx, 0, 1, 480, GRID)

        # Main outer card
        box(24, 20, 592, 440, CARD, BORDER, 2)

        # Header panel
        box(44, 40, 552, 58, PANEL, EDGE, 2)
        text(fbig, "BananaFileManager", 64, 48, GOLD)
        text(fsmall, T("无线文件传输", "Wi-Fi File Server"), 576, 60, GRAY, right=True)

        # Status panel + badge
        on = running()
        box(44, 110, 552, 56, PANEL, (65, 166, 181) if on else EDGE, 2)
        if on:
            box(60, 123, 132, 30, (31, 77, 58), (79, 214, 190), 2)
            text(fsmall, T("● 运行中", "● Running"), 126, 128, GREEN, center=True)
        else:
            box(60, 123, 132, 30, (51, 56, 77), BORDER, 2)
            text(fsmall, T("○ 未运行", "○ Stopped"), 126, 128, (169, 177, 214), center=True)
        text(fsmall, T("端口 8080 (HTTP) / 8443 (HTTPS)", "Ports 8080 (HTTP) / 8443 (HTTPS)"), 208, 129, BODY)

        # Address & tips panel
        box(44, 178, 552, 188, PANEL, EDGE, 1)
        text(fsmall, T("电脑或手机浏览器打开：", "Open in browser:"), 64, 192, GRAY)
        addrs = ips()
        ay = 222
        if addrs:
            for ip in addrs[:2]:
                text(fmed, "http://%s:8080/" % ip, 76, ay, GREEN2)
                ay += 28
                text(fsmall, "https://%s:8443/" % ip, 76, ay, (250, 245, 200))
                ay += 26
        else:
            text(fmed, T("未检测到局域网连接", "No network detected"), 76, ay, (247, 118, 142))
        text(fsmall, T("无需账号密码 · HTTP 更快，HTTPS 首次点高级继续",
                       "No password · HTTP is faster; HTTPS needs Advanced > Proceed"), 64, 336, DIM)

        # Toast message if active
        if msg and time.time() < msg_until:
            box(44, 344, 552, 28, (47, 53, 73), BLUE, 1)
            text(fsmall, msg, 320, 348, (255, 205, 110), center=True)

        # Bottom action buttons
        box(44, 386, 264, 52, GOLD, GOLD, 2)
        text(fmed, "[A] " + (T("停止服务", "Stop Server") if on else T("启动服务", "Start Server")),
             176, 399, INK, center=True)
        box(332, 386, 264, 52, (47, 53, 73), BLUE, 2)
        text(fmed, T("[B] 返回主菜单", "[B] Exit"), 464, 399, (224, 230, 255), center=True)

        renderer.present()

    def toggle():
        nonlocal msg, msg_until
        on = running()
        msg = T("正在", "working:") + (T("停止", " stop") if on else T("启动", " start")) + T(" 服务…", " service...")
        msg_until = time.time() + 20
        draw()                       # show the message first so the UI does not look frozen
        control(not on)
        now_on = running()
        if now_on == on:
            msg = T("操作没生效，请查看 menu.log", "did nothing, see menu.log")
        else:
            msg = T("服务已", "service ") + (T("启动", "started") if now_on else T("停止", "stopped"))
        msg_until = time.time() + 4
        log("toggle: running %s -> %s" % (on, now_on))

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
                    elif b == BTN_B:
                        done = True
                    start_ts = time.time()
                elif event.type == sdl2.SDL_KEYDOWN:
                    k = event.key.keysym.sym
                    if k in (sdl2.SDLK_RETURN, sdl2.SDLK_SPACE):
                        toggle()
                    elif k == sdl2.SDLK_ESCAPE:
                        done = True
                    start_ts = time.time()
            now = time.time()
            if now - last_draw > 0.5:
                draw(); last_draw = now
            sdl2.SDL_Delay(40)
    finally:
        if joy:
            sdl2.SDL_JoystickClose(joy)
        ttf.TTF_CloseFont(fbig); ttf.TTF_CloseFont(fmed); ttf.TTF_CloseFont(fsmall)
        ttf.TTF_Quit(); sdl2.SDL_Quit()
        log("menu exited")
    return 0


if __name__ == "__main__":
    try:
        rc = main()
    except SystemExit:
        raise
    except BaseException:
        # every way the menu can fail (missing libs, wrong screen, no font, pad trouble) ends here:
        # write the truth to the log, start the server anyway, the user still has the web UI
        log("menu crashed:\n" + traceback.format_exc())
        start_server_direct()
        rc = 0
    sys.exit(rc)
