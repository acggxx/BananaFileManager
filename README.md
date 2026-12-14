# BananaFileManager

A tiny browser-based file server for retro handhelds (**BananaOS** / Anbernic RG DS
Plus, RK3568): browse, upload and download the files on the device from any
browser on the same Wi-Fi — no USB cable, no SMB mount.

Plain Python 3 standard library, one file, zero dependencies.

`http://IP:8080/` (plain, faster) and `https://IP:8443/` (TLS) · two roots (card 1
`/data`, card 2 `/run/sd2`) · chunked upload with resume · on-device copy / move ·
name search · folder download as ZIP · dark theme · touch layout.

给掌机用的浏览器文件服务器：同一个 Wi-Fi 下的电脑或手机的浏览器里就能浏览、上传、
下载掌机文件，不用数据线、不用 SMB 映射。纯 Python 3 标准库，一个文件，零依赖。

## 截图 / Screenshots

| English | 中文 |
|---|---|
| ![English edition: file list, three rows ticked for one action](docs/screenshots/en-desktop.png) | ![中文版：文件列表，勾选三行做批量操作](docs/screenshots/zh-desktop.png) |

暗色主题、子目录、手机竖屏的样子在各自版本的说明里：
[中文说明](BananaFileManager-zh/README.md#截图) · [English README](BananaFileManager-en/README.md#screenshots)。
截图是在 RG DS Plus 上跑的真实界面，列表里是卡里真实的文件。

Dark theme, a subfolder and the phone layout are in each edition's README:
[中文说明](BananaFileManager-zh/README.md#截图) · [English README](BananaFileManager-en/README.md#screenshots).
Captured from the real UI on an RG DS Plus; the rows are what a card really holds.

## 语言版本 / Editions

| 目录 | 说明 | Docs |
|---|---|---|
| [`BananaFileManager-zh/`](BananaFileManager-zh/) | 中文版 | [中文说明](BananaFileManager-zh/README.md) |
| [`BananaFileManager-en/`](BananaFileManager-en/) | English edition | [English README](BananaFileManager-en/README.md) |

两个版本功能完全一致，只是界面语言不同；装到设备上的路径也相同
（`/data/BananaFileManager`），**装一个就行**。

Both editions have exactly the same features and install to the same path
(`/data/BananaFileManager`), so pick one — installing the other replaces it.

### 普通 Linux / Plain Linux

同一份程序在桌面、服务器、树莓派上也能跑：`python3 BananaFileManager-zh/BananaFileManager.py`
默认服务家目录，`BFM_ROOTS` 指定任意文件夹，`sh linux/install.sh` 装成 systemd 服务。
说明：[linux/README.md](linux/README.md)。

The same file runs on a desktop, a server or a Pi: `python3 BananaFileManager-en/BananaFileManager.py`
serves your home folder by default, `BFM_ROOTS` points it anywhere, and
`sh linux/install.sh` installs it as a systemd service. See [linux/README.md](linux/README.md).

## 安装 / Install

```sh
sh BananaFileManager-zh/install.sh    # 中文版
sh BananaFileManager-en/install.sh    # English edition
```

脚本会装到 `/data/BananaFileManager`、装好 Ports 菜单入口和图标、启动服务并打印访问地址。
没有 Ports 目录的环境会自动跳过菜单部分，网页功能不受影响。

The script installs to `/data/BananaFileManager`, adds the Ports entry and icon,
starts the server and prints the URLs. Without a Ports folder the menu part is
skipped and the web UI still works.

Or manually:

```sh
sh start.sh      # 后台守护启动 / start the daemon
sh stop.sh       # 停止 / stop
```

不想跑安装脚本的话，`tools/make-local-package.py` 打的是「直接放根目录」的整目录包：

```sh
python3 tools/make-local-package.py 2.1.1        # 中文版
python3 tools/make-local-package.py 2.1.1 en     # English edition
```

解压出来是一个 `BananaFileManager/` 文件夹（含 `libs/`、`fonts/`、证书、Ports 入口），
整个丢到 `/data` 下就是 `/data/BananaFileManager`，`sh start.sh` 就能用，不用装。
和 Store 的包的区别只有一个：Store 那个只有服务器和图标，界面是系统自带的。

That script builds the drop-in folder instead:

```sh
python3 tools/make-local-package.py 2.1.1 en
```

Unzip it, put the `BananaFileManager/` folder at the root of `/data`, run `sh start.sh`.
Unlike the Store package — server plus icon only, with the system's own menu — this one
is the complete folder (`libs/`, `fonts/`, certificate, Ports entry), so nothing has
to be installed.

## 使用 / Use

```
http://<掌机IP>:8080/     明文，无证书提示，速度更快   plain HTTP, no prompt, faster
https://<掌机IP>:8443/    自签证书，首次点「高级 → 继续访问」  self-signed: Advanced → Proceed
```

打开就是文件列表，没有登录页。上传可以多选、可以把整个文件夹拖进页面；进度框下面
一个按钮管暂停 / 继续，一个「✕ 取消上传」（点两下确认）。关掉页面也不丢进度，
下次打开会问要不要接着上次的任务。

The page is the file list, no login. Upload in bulk or drag folders onto the page;
one button pauses and resumes, one cancels (two taps). Closing the page keeps the
resume offsets and the next visit offers to continue.

## 安全 / Security

默认**没有密码**，只适合局域网使用，不要把 8080 / 8443 暴露到公网。需要认证就在
`BananaFileManager.py` 顶部填 `USER` / `PASSWORD` 再重启。

**No password by default** — LAN use only, never expose these ports to the
internet. Set `USER` / `PASSWORD` at the top of `BananaFileManager.py` to require
a login. The certificate in `cert/` ships here; the Store package makes its own on
the first start instead.

## Store 版 / The Store package

```sh
python3 tools/make-store-package.py 2.1.1    # -> dist/BananaFileManager-2.1.1-aarch64.zip
```

BananaOS 的 App Store 装的是这个包：服务器 + `launch.sh` / `stop.sh` + `VERSION` +
256 px 图标，别的都不带。包里**没有证书**（首次启动用 openssl 在 `data/cert` 里生成），
也**没有 SDL2 菜单**——Store 的图标就是入口，按一下起、再按一下停。

The package BananaOS's App Store installs: the server, `launch.sh` / `stop.sh`,
`VERSION` and the 256 px icon, nothing else. No certificate inside — the first
start makes one with openssl in `data/cert` — and no SDL2 menu, because the
Store's tile is the way in: one press starts it, another stops it.

## 目录结构 / Layout

```
BananaFileManager-zh/     中文版整包 / Chinese package
BananaFileManager-en/     English edition package
  BananaFileManager.py      服务器（标准库 HTTP + TLS + 文件管理）
  menu.py                   掌机上的 SDL2 菜单 / on-device SDL2 menu
  install.sh                一键安装 / one-shot installer
  start.sh / stop.sh        启停守护进程 / start and stop the daemon
  ports/                    Ports 入口 → /data/roms/ports/
  images/                   Ports 图标 / icon
  cert/                     自签证书与私钥 / self-signed cert and key
  fonts/  libs/             字体与随包 PySDL2 / bundled font and PySDL2
store/                    Store 包的启动脚本与说明 / the Store package's scripts
tools/make-store-package.py  打包脚本 / builds the zip above
```

## 授权 / License

MIT, see [LICENSE](LICENSE).
