#!/usr/bin/env python3
"""BananaFileManager 掌机交互菜单（SDL2/KMSDRM，用 PortMaster 同款 sdl2.ext 高层 API）。

由 Ports 入口调用，此时 banana-ui 已让出 DRM master。
显示服务状态 + 所有 IP 地址；A 键开/关服务，B 键退出；30 秒无操作自动退出。

1.6 的改动都是为了"换台机器也能跑"：
  * sdl2（PySDL2）优先用包内自带的 libs/sdl2，没装 PortMaster 的机器也能起菜单；
  * 字体按多个位置找（含包内自带的 Pixelify），找不到中文字体就自动改用英文界面；
  * 任何异常都写进 menu.log（带完整 traceback），并把服务直接拉起来，不至于黑屏什么都没有。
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

# 装在哪就在哪跑：优先 BFM_DIR，其次标准位置，最后脚本自己所在的目录
# （放在第二张卡的 roms/ports 里时，标准位置不存在，就按实际路径走）
_HERE = os.path.dirname(os.path.abspath(__file__))
D = os.environ.get("BFM_DIR") or (
    "/data/BananaFileManager" if os.path.exists("/data/BananaFileManager/menu.py") else _HERE)
LOG = D + "/menu.log"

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

EN = not CJK  # 没中文字体就说英文，别让屏幕上一堆方框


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


def main():
    import sdl2
    import sdl2.ext
    import sdl2.sdlttf as ttf

    if ttf.TTF_Init() != 0:
        log("TTF init failed: %s" % sdl2.SDL_GetError())
        return 1
    sdl2.SDL_Init(sdl2.SDL_INIT_VIDEO | sdl2.SDL_INIT_JOYSTICK)
    # 用 sdl2.ext 高层 API（PortMaster 同款）——底层 SDL_CreateWindow 在这块屏上报 CRTC 错误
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

    # 关键：必须打开手柄设备，否则 SDL 只枚举不收事件，JOYBUTTONDOWN 永远不来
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
        renderer.clear((18, 24, 34))
        y = [14]

        def line(font, text, color=(235, 240, 245), gap=4):
            s = ttf.TTF_RenderUTF8_Blended(font, text.encode("utf-8"),
                                           sdl2.SDL_Color(color[0], color[1], color[2], 255))
            if not s:
                return
            tex = sdl2.SDL_CreateTextureFromSurface(renderer.renderer, s)
            if tex:
                dst = sdl2.SDL_Rect(24, y[0], s.contents.w, s.contents.h)
                sdl2.SDL_RenderCopy(renderer.renderer, tex, None, dst)
                sdl2.SDL_DestroyTexture(tex)
            sdl2.SDL_FreeSurface(s)
            y[0] += s.contents.h + gap

        line(fbig, "BananaFileManager", (120, 190, 255))
        y[0] += 4
        on = running()
        line(fmed, T("状态: ", "Status: ") + (T("运行中", "running") if on else T("未运行", "stopped")),
             (110, 230, 130) if on else (240, 170, 90))
        y[0] += 6
        line(fmed, T("电脑浏览器打开:", "Open in a browser:"), (200, 210, 225))
        addrs = ips()
        if addrs:
            for ip in addrs:
                line(fsmall, "  http://%s:8080/" % ip, (200, 255, 200), 2)
                line(fsmall, "  https://%s:8443/" % ip, (250, 245, 200))
        else:
            line(fsmall, T("  (未检测到网络)", "  (no network)"), (180, 190, 200))
        y[0] += 4
        line(fsmall, T("无需账号密码，打开即用", "No password needed"), (200, 210, 225), 2)
        line(fsmall, T("http 那个更快；https 首次要点高级->继续访问",
                       "http is faster; https needs Advanced > Proceed"), (170, 185, 200))
        y[0] += 10
        line(fmed, "A: " + (T("停止", "stop") if on else T("启动", "start"))
             + T("服务    B: 退出", " service    B: exit"), (255, 205, 110))
        if msg and time.time() < msg_until:
            y[0] += 6
            line(fsmall, msg, (255, 180, 180))
        renderer.present()

    def toggle():
        nonlocal msg, msg_until
        on = running()
        msg = T("正在", "working:") + (T("停止", " stop") if on else T("启动", " start")) + T(" 服务…", " service...")
        msg_until = time.time() + 20
        draw()                       # 先把提示画出来，别让界面像卡住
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
        # 菜单起不来（缺库、屏不对、字体没有、手柄异常……）都走这里：
        # 把真相写进日志，服务照样拉起来，用户至少还能用网页
        log("menu crashed:\n" + traceback.format_exc())
        start_server_direct()
        rc = 0
    sys.exit(rc)
