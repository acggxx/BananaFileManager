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

暗色主题、子目录、手机竖屏的样子在[包内说明](BananaFileManager/README.md)里
（[中文](BananaFileManager/README.md#截图--screenshots) · [English](BananaFileManager/README.md#english)）。
截图是在 RG DS Plus 上跑的真实界面，列表里是卡里真实的文件。

Dark theme, a subfolder and the phone layout are in the
[package README](BananaFileManager/README.md). Captured from the real UI on an
RG DS Plus; the rows are what a card really holds.

## 语言 / Languages

一个包、一份代码，两种语言：`BananaFileManager.py` 里带 `TPL_ZH` / `TPL_EN` 两份页面模板。
界面默认跟系统语言走（`/data/banana/settings.conf` 的 `language=`，其次 `$LANG`）；网页右上角
**🌐** 一键切换，选择记在当前浏览器（cookie `bfm_lang`）；`BFM_LANG=zh|en` 可强制指定。
掌机菜单 `menu.py` 和安装 / 启停脚本也按系统语言出中文或英文。

One package, one codebase, two languages: `BananaFileManager.py` carries both page
templates (`TPL_ZH` / `TPL_EN`). The UI follows the system language (`language=` in
`/data/banana/settings.conf`, then `$LANG`); **🌐** in the page header flips it for
that browser only (cookie `bfm_lang`); `BFM_LANG=zh|en` forces one. The handheld
menu and the shell scripts follow the same setting.

## 安装 / Install

```sh
sh BananaFileManager/install.sh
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
python3 tools/make-local-package.py 2.4
```

解压出来是一个 `BananaFileManager/` 文件夹（含 `libs/`、`fonts/`、证书、Ports 入口），
整个丢到 `/data` 下就是 `/data/BananaFileManager`，`sh start.sh` 就能用，不用装。
和 Store 的包的区别只有一个：Store 那个只有服务器和图标，界面是系统自带的。

That script builds the drop-in folder instead:

```sh
python3 tools/make-local-package.py 2.4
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
下次打开会问要不要接着上次的任务。右上角 🌐 切换中文 / English（默认跟系统语言）。

The page is the file list, no login. Upload in bulk or drag folders onto the page;
one button pauses and resumes, one cancels (two taps). Closing the page keeps the
resume offsets and the next visit offers to continue. 🌐 in the header switches
Chinese / English (system language by default).

## 安全 / Security

默认**没有密码**，只适合局域网使用，不要把 8080 / 8443 暴露到公网。需要认证就在
`BananaFileManager.py` 顶部填 `USER` / `PASSWORD` 再重启。

**No password by default** — LAN use only, never expose these ports to the
internet. Set `USER` / `PASSWORD` at the top of `BananaFileManager.py` to require
a login. The certificate in `cert/` ships here; the Store package makes its own on
the first start instead.

## Store 版 / The Store package

```sh
python3 tools/make-store-package.py 2.4      # -> dist/BananaFileManager-2.4-aarch64.zip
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
BananaFileManager/         中英双语整包（界面、脚本、文档都随系统语言切换）
                           one bilingual package — UI, scripts and docs follow
                           the system language (BFM_LANG=zh|en, settings.conf,
                           LANG); the page also has a 🌐 switch in the top-right
  BananaFileManager.py     服务器（标准库 HTTP + TLS + 文件管理）
                           server (stdlib HTTP + TLS + file manager)
  menu.py                  掌机上的 SDL2 菜单 / on-device SDL2 menu
  install.sh               一键安装 / one-shot installer
  start.sh / stop.sh       启停守护进程 / start and stop the daemon
  ports/                   Ports 入口 → /data/roms/ports/ + 图标 / icon
  images/                  Ports 图标 / 256 px icon
  cert/                    自签证书与私钥 / self-signed cert and key
  fonts/  libs/            字体与随包 PySDL2 / bundled font and PySDL2
  README.md               完整说明（中英）/ full manual (zh + en)
  README-FIRST.txt         首次安装速览 / quick start
store/                     Store 包的启动脚本与说明 / the Store package's scripts
tools/make-local-package.py  打整包 zip / builds the local zip
tools/make-store-package.py  打 Store 包 / builds the Store zip
```

## 授权 / License

MIT, see [LICENSE](LICENSE).
