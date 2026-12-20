# BananaFileManager

A tiny browser-based file server for retro handhelds (**BananaOS** / Anbernic RG DS
Plus, RK3568): browse, upload and download the files on the device from any
browser on the same Wi-Fi — no USB cable, no SMB mount.

Plain Python 3 standard library, one file, zero dependencies.

`http://IP:8080/` (plain, faster) and `https://IP:8443/` (TLS) · two roots (card 1
`/data`, card 2 `/run/sd2`) · chunked upload with resume · on-device copy / move ·
name search · folder download as ZIP · dark theme · touch layout · QR-code handheld
menu with dual-screen HUD.

给掌机用的浏览器文件服务器：同一个 Wi-Fi 下的电脑或手机的浏览器里就能浏览、上传、
下载掌机文件，不用数据线、不用 SMB 映射。纯 Python 3 标准库，一个文件，零依赖。

## 2.5.1 新增功能 / What's New in 2.5.1

- **新像素图标**：按 BananaOS I1 规范重做图标——蓝色文件夹 + 金黄 `BFM` 点阵字，透明背景、1px 描边、左上受光；提供 32×32（Store）、精确 2× 放大的 64×64，以及 8× 放大的 256×256（Ports / Store 包），取代旧的蓝色圆角渲染图
- **掌机上屏版本号**：掌机菜单上屏标题栏右侧显示当前版本号（如 `v2.5.1`），网页服务端标识同步更新
- **New pixel icon**: rebuilt to the BananaOS I1 spec — blue folder with gold `BFM` pixel lettering, transparent background, 1px outline, top-left lighting; ships 32×32 (Store), an exact 2× 64×64, and an 8× 256×256 (Ports / Store package), replacing the old rounded render
- **Version on the handheld top screen**: the current version (e.g. `v2.5.1`) is shown on the right of the top-screen title bar; the web server version string is updated to match

## 2.5 新增功能 / What's New in 2.5

- **掌机电量显示**：掌机菜单上屏右上角显示掌机电量（百分比 + 电池图标），充电时电池图标内叠金色闪电并整块变绿，充满绿色，≤15% 低电红色；读不到电池节点时退回原来的副标题
- **打开即自动开服务**：掌机端每次打开菜单都默认开启服务（未运行会先自动拉起），A 键仍可手动启停
- **机内复制 / 移动增强**：右下角浮窗显示进度、大小 / 速度（平均速度兜底）/ 剩余时间、文件夹内文件计数与当前正在传输的文件名（文件夹内显示「文件夹/文件」）；浮窗自适应宽度，长文件名和目标路径换行不截断；支持暂停 / 继续 / 取消（网页浮窗与掌机下屏 HUD 均可控制），取消会清理半成品并保留源文件；传输中可自由切换目录、浮窗不消失，刷新页面后自动接上进度
- **掌机下屏 HUD 实时显示机内复制 / 移动进度**：操作类型、文件名、百分比、大小、速度、剩余时间、第几项
- **卡1 / 卡2 切换保留当前相对目录**：目标卡缺少该目录时回到上次在这张卡停留的目录（浏览器本地按卡记住，提示语注明原路径与落点）
- **一键备份配置 / 一键导入配置**：按卡打包 roms（可按机种勾选）、金手指、着色器、store 与存档相关目录为 zip；导入提供两种模式——**选择导入**（浏览器本机解析 zip，按分组 / 条目勾选后再上传恢复，列表瞬间出现）与**全部导入**（不读取压缩包，直接上传整包解压恢复全部内容），上传时显示百分比
- **上传体验优化**：文件夹 / 多文件上传期间（建目录、重名确认、准备下一文件等间隙）掌机下屏 HUD 保持传输状态不闪回时钟；整批全部成功传完才提示完成，完成弹窗显示总文件夹名（多文件夹为「文件夹 等 N 项」）与整批总容量；上传进度弹窗加宽到 360px 并限制在视口内
- **网页与掌机 HUD 双向响应提速**：网页上传心跳 200ms、网页进度浮窗 250ms 轮询，暂停 / 继续 / 取消即时同步
- **整批百分比**：掌机 HUD 与上屏提示的上传百分比按整个文件夹 / 整批总大小计算，下屏进度条仍按当前文件进度显示

## 2.4 新增功能 / What's New in 2.4

- **机内复制 / 移动**：右下角进度浮窗（第几项 / 当前文件 / 已用时间 / 完成与失败状态）
- **重名处理**：目标已有同名项时先询问——**跳过已存在的 / 自动改名并存 / 替换**（文件夹合并并覆盖同名文件）；`/cp`、`/mv` 新增 `mode=keep|replace|skip`

- **Battery pill**: the handheld menu's top screen shows the battery level in the top-right corner (percent + battery icon); while charging a gold bolt is drawn inside the icon and the pill turns green, full is green, ≤15% is red, and it falls back to the old caption when no battery node exists
- **Server auto-start on open**: the server is turned on automatically every time the handheld menu opens (started first if it was off); A still toggles it manually
- **On-device copy / move upgrades**: the bottom-right popup shows progress, size / speed (with an average-speed fallback) / ETA, file count inside folders and the file currently being transferred (shown as folder/file); the popup adapts its width and wraps long names and target paths; pause / resume / cancel work from both the web popup and the handheld lower-screen HUD, cancelling cleans up partial output while keeping the source; you can browse other folders while it runs and the task reattaches after a page refresh
- **Handheld lower-screen HUD** shows live internal copy / move progress: operation, file name, percent, size, speed, ETA and item N of M
- **Card 1 / Card 2 switch keeps the current relative folder**: if the target card lacks that folder it falls back to the folder last used on that card (remembered per card in the browser, with the notice naming both path and landing spot)
- **One-click config backup / restore**: pack roms (per system), cheats, shaders, store and save-related folders of a chosen card into a zip; restore comes in two modes — **Selective** (the browser reads the zip locally first, lets you tick groups / items, then uploads and restores; the list appears instantly) and **All** (does not read the zip at all, uploads the whole package and extracts everything), with upload percentage shown
- **Upload experience**: during folder / multi-file uploads (creating folders, duplicate-name prompts, preparing the next file) the handheld lower-screen HUD stays in the transfer state instead of flashing back to the clock; the completion popup appears only when the whole batch succeeds and shows the total folder name (「Folder 等 N 项」 for several folders) and the batch total size; the upload progress dialog is widened to 360px and clamped to the viewport
- **Faster two-way web ↔ handheld HUD control**: 200ms upload heartbeats, 250ms web popup polling, immediate pause / resume / cancel sync
- **Batch percentage**: the handheld HUD and top-screen hint compute upload percentage from the whole folder / batch total, while the lower-screen progress bar keeps showing the current file's progress

- **On-device copy / move**: bottom-right progress popup (item N of M, current file, elapsed time, done / failure state)
- **Name conflicts**: when the target already has the same name it asks — **Skip existing / Keep both (auto-rename) / Replace** (folders merge and same-name files are overwritten); `/cp` and `/mv` accept `mode=keep|replace|skip`

## 2.3 新增功能 / What's New in 2.3

- **掌机双屏菜单**：RG DS / RG DS Plus 上屏显示服务状态、所有 IP 地址、扫码直达二维码、
  右上角掌机电量（充电时电池图标内有金色闪电并变绿，充满绿色，低电红色）与按键提示；下屏是触摸 **HUD** —— 空闲显示时钟，浏览器上传时实时显示文件名、百分比、
  进度条、已传 / 总大小、速度与剩余时间，触摸即可暂停传输 / 从断点继续 / 取消（点两下确认）
- **防休眠与网页版一致**：开启时弹窗提醒，10 分钟无操作或无传输自动关闭（传输中会续期）；
  网页端 ☕ 按钮用 Wake Lock（仅 HTTPS），掌机菜单 **Y 键**写主机端
  `/run/banana/transfer.pid`（合盖也不断连）
- **网页「🎮 智能传游戏」**：一次选中一堆 ROM，按后缀自动归进 `roms/<机种>/`
  （gba / nds / gbc / nes / snes / psx / psp / n64 / megadrive / c64 …）
- **多任务上传队列 + 断点续传**：边传边加，暂停 / 继续一个键、取消两下确认，
  关掉页面也不丢进度；重名可选替换 / 并存 / 跳过
- **完整的网页文件管理**：多选批量（ZIP / 复制 / 移动 / 删除）、按名称 / 大小 / 修改时间
  排序、递归文件名搜索、整目录流式 ZIP64 下载、机内复制 / 移动 / 粘贴
- **Store 版附带掌机菜单**：磁贴打开同一套 SDL2 菜单（内置 PySDL2 与字体）；无证书时
  （只有 8080 端口）菜单和启停脚本也能正确识别服务状态，首次启动会在 `data/cert` 生成证书

- **Dual-screen handheld menu**: on RG DS / RG DS Plus the top screen shows server
  state, every address, a scannable QR code, the handheld battery in the top-right
  corner (green + bolt while charging/full, red when low) and key hints; the bottom touch screen
  is a HUD — a clock while idle, live upload name / percent / progress bar /
  transferred / total / speed / ETA while a browser uploads, with touch controls to
  pause, resume from the breakpoint or cancel (tap twice to confirm)
- **Sleep guard aligned with the web page**: popup when enabled, auto-off after
  10 minutes without activity or transfers (transfers keep it alive); ☕ on the page
  uses Wake Lock (HTTPS only), **Y** in the handheld menu writes the host-side
  `/run/banana/transfer.pid` (stays awake even with the lid closed)
- **Web "🎮 Smart ROM"**: pick a pile of ROMs and they land in `roms/<system>/`
  by extension (gba / nds / gbc / nes / snes / psx / psp / n64 / megadrive / c64 …)
- **Upload queue + resume**: add files while one is uploading, pause / resume with
  one button, cancel with a two-tap confirm, progress survives a page close;
  name conflicts offer Replace / Keep both / Skip
- **Full web file management**: multi-select batch actions (ZIP / copy / move /
  delete), sort by name / size / modified, recursive name search, streamed ZIP64
  folder download, on-device copy / move / paste
- **Store package ships the handheld menu**: the Store tile opens the same SDL2
  menu (bundled PySDL2 + font); without a certificate (port 8080 only) the menu and
  start/stop scripts still detect the server state, and the first start makes a
  certificate in `data/cert`

## 截图 / Screenshots

每组截图**左为中文、右为英文**，展示同一界面，左右一一对应：

| 中文 / Chinese | English |
|:---:|:---:|
| ![文件列表，勾选三行后顶部出现批量操作条](docs/screenshots/zh-desktop.png) | ![File list — three rows ticked, batch bar above the table](docs/screenshots/en-desktop.png) |
| ![同一列表的深色主题](docs/screenshots/zh-dark.png) | ![The same list in the dark theme](docs/screenshots/en-dark.png) |
| ![roms/neogeo 目录，面包屑为 根目录 / roms / neogeo](docs/screenshots/zh-folders.png) | ![NEOGEO roms folder — breadcrumb Root / roms / neogeo](docs/screenshots/en-folders.png) |
| ![窄窗口下的卡片式列表，批量条固定在底部](docs/screenshots/zh-mobile.png) | ![Card layout on a narrow window — batch bar at the bottom](docs/screenshots/en-mobile.png) |

Captured from the real UI on an RG DS Plus; the rows are what a card really holds.
Sort order, theme and language are remembered per browser. 截图都是在 RG DS Plus 上
跑出来的真实界面；排序、明暗主题和语言都记在浏览器里。完整说明与更多细节见
[包内说明](BananaFileManager/README.md)（[中文](BananaFileManager/README.md#截图--screenshots) · [English](BananaFileManager/README.md#english)）。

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
python3 tools/make-local-package.py 2.5.1
```

解压出来是一个 `BananaFileManager/` 文件夹（含 `libs/`、`fonts/`、证书、Ports 入口），
整个丢到 `/data` 下就是 `/data/BananaFileManager`，`sh start.sh` 就能用，不用装。
和 Store 版相比只差两点：Store 版不带证书和 Ports 入口，但同样带掌机菜单。

That script builds the drop-in folder instead:

```sh
python3 tools/make-local-package.py 2.5.1
```

Unzip it, put the `BananaFileManager/` folder at the root of `/data`, run `sh start.sh`.
Compared with the Store package it adds the shipped certificate and the Ports entry;
both ship the same on-device menu.

## 使用 / Use

```
http://<掌机IP>:8080/     明文，无证书提示，速度更快   plain HTTP, no prompt, faster
https://<掌机IP>:8443/    自签证书，首次点「高级 → 继续访问」  self-signed: Advanced → Proceed
```

也可以试 `banana.local`（取决于电脑的 mDNS 支持）。打开就是文件列表，没有登录页。

- **上传**：点「⬆ 上传文件」可多选、「📁 上传文件夹」或直接把文件 / 文件夹拖进页面；
  进度弹窗显示百分比、当前文件、速度、剩余时间，可暂停 / 继续 / 取消
- **智能传游戏**：点「🎮 智能传游戏」一次选中一堆 ROM，按后缀自动归类到 `roms/<机种>/`
- **断点续传**：下次打开会列没传完的任务，重选一次同名文件从断点接着传
- **重名**：同名时立刻弹窗询问：替换 / 并存（`xxx (1).nds`）/ 跳过（目标目录名与文件名按需即时读取，大文件夹也不用等）；仅英文大小写不同视为同名（`GBA` 和 `gba` 是同一个文件夹 / 文件，上传合并进已有目录、复制选替换时合并进已有文件夹，不会悄悄新建 `(1)`）
- **下载 / 搜索 / 排序**：点文件名下载（文件夹自动打包成 ZIP64）；「🔍 搜索文件名…」
  递归查找，勾「整张卡」从最外层找；点表头按名称 / 大小 / 修改时间排序
- **复制 / 移动**：每行「复制」或「移动」→ 进目标文件夹 →「📋 粘贴」
- **多选批量**：勾上几行（或表头总开关），一次 ZIP 打包下载 / 复制 / 移动 / 删除
- **深色主题 / 防休眠**：右上角「🌙 深色 / ☀️ 浅色」切换；「☕ 防休眠」开启时阻止
  手机 / 电脑空闲熄屏（HTTPS 下有效），10 分钟无操作自动关闭
- **语言**：右上角 🌐 切换中文 / English，立即生效并记在浏览器里；默认跟系统语言
- **停止**：`sh /data/BananaFileManager/stop.sh`

The page is the file list, no login. Upload in bulk (or drag folders onto the page);
one button pauses and resumes, one cancels (two taps). Closing the page keeps the
resume offsets and the next visit offers to continue. Use 🎮 Smart ROM to sort a
pile of ROMs into `roms/<system>/` by extension, sort by clicking the column
headers, search names recursively (or across the whole card), tick rows for batch
ZIP / copy / move / delete. 🌙 / ☀️ switches the dark theme, ☕ keeps the browser
awake while a transfer runs (HTTPS only), and 🌐 in the header switches Chinese /
English (system language by default).

## 掌机菜单 / On-device menu

装好 Ports 入口（或从 Store 安装）后，**Ports → BananaFileManager**（Store 版则是磁贴）
会打开全屏 SDL2 菜单：服务状态、所有 IP 地址、**扫码直达二维码**与按键提示。

- 每次打开菜单都会**自动开启服务**（服务没在跑就先拉起来，不用先按 A）
- **A 键**：启动 / 停止服务　**Y 键**：开 / 关防休眠　**B 键**：退出（菜单不再自动退出）
- **RG DS / RG DS Plus 双屏**：上屏显示状态、地址、二维码、右上角电量（充电时电池里带闪电，低电变红）与操作按钮；下屏是触摸 **HUD**——
  空闲显示时钟，浏览器上传时实时显示文件名、百分比、进度条、速度与剩余时间，
  触摸即可暂停 / 继续 / 取消传输（取消要点两下确认）
- 防休眠与网页版一致：开启时弹窗提醒，10 分钟无操作或无传输自动关闭（传输中会续期）；
  服务停止 / 退出菜单时释放
- 菜单语言跟系统语言（找不到中文字体时自动英文）

With the installer's Ports entry (or the Store tile), **Ports → BananaFileManager**
opens the full-screen SDL2 menu: the server state, every IP address, a **QR code**
to scan with a phone, and key hints. **A** toggles the server, **Y** toggles the
sleep guard, **B** exits (the menu no longer auto-exits). On dual-screen handhelds
the top screen shows status, addresses, QR code, the battery level in the top-right
corner and buttons, while the bottom touch
screen is a **HUD**: a clock while idle, live upload progress (name, percent, bar,
transferred / total, speed, ETA) while a browser uploads, with touch buttons to
pause, resume from the breakpoint or cancel (tap twice to confirm). The menu follows
the system language and falls back to English when no CJK font is found.

## 安全 / Security

默认**没有密码**，只适合局域网使用，不要把 8080 / 8443 暴露到公网。需要认证就在
`BananaFileManager.py` 顶部填 `USER` / `PASSWORD` 再重启。

**No password by default** — LAN use only, never expose these ports to the
internet. Set `USER` / `PASSWORD` at the top of `BananaFileManager.py` to require
a login. The certificate in `cert/` ships here; the Store package makes its own on
the first start instead.

## Store 版 / The Store package

```sh
python3 tools/make-store-package.py 2.5.1  # -> dist/BananaFileManager-2.5.1-aarch64.zip
```

BananaOS 的 App Store 装的是这个包：服务器 + `menu.py`（内置 PySDL2 与字体）+
`launch.sh` / `start.sh` / `stop.sh` + `VERSION` + 256 px 图标与说明。包里**没有证书**——
首次启动会自动生成到 `data/cert`；没有证书（只有 8080 端口）时菜单和启停脚本也能正确
识别服务状态。Store 的磁贴打开掌机菜单：上屏显示服务状态、地址、二维码、电量与按键，下屏是
触摸 HUD；打开时自动开启服务，**A** 启动 / 停止服务，**Y** 开关防休眠，**B** 退出。菜单起不来时会自动直接
启动服务，网页照常可用。

The package BananaOS's App Store installs: the server, `menu.py` (bundled PySDL2
and font), `launch.sh` / `start.sh` / `stop.sh`, `VERSION`, the 256 px icon and
README. No certificate inside — the first start makes one in `data/cert`; without a
certificate (port 8080 only) the menu and start/stop scripts still detect the server
state. The Store's tile opens the on-device menu: status, addresses, QR code, battery
level and key hints on the top screen, the touch HUD on the bottom one; **A** starts / stops the
server, **Y** toggles the sleep guard, **B** exits. If the menu cannot start, it
falls back to starting the server directly so the web page still works.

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

## 更新记录 / Changelog

- **2.5** — 掌机菜单上屏右上角显示掌机电量（百分比 + 电池图标，充电时电池图标内叠金色闪电并变绿，充满绿色，≤15% 红色）；机内复制 / 移动：进度浮窗自适应宽度、长文件名和目标路径换行不截断，显示大小 / 速度（带平均速度兜底）/ 剩余时间 / 文件夹内文件计数 / 当前正在传输的文件名（文件夹内显示为 文件夹/文件，并随进度刷新）；传输中可自由切换目录、弹窗不消失且任务不中断，刷新页面后自动重新挂上进度；网页浮窗与掌机下屏 HUD 均可暂停 / 继续 / 取消，取消会清理本次写出的半成品且保留源文件；掌机下屏 HUD 实时显示机内复制 / 移动进度；卡1 / 卡2 切换保留当前相对目录，目标卡缺该目录时回到上次在这张卡停留的目录（浏览器本地按卡记住，提示语注明原路径与落点）；新增「一键备份配置 / 一键导入配置」：按卡打包 roms（可按机种选）、金手指、着色器、store、存档相关目录（saves、states、nds-saves、save-backups、save-vault 等）为 zip，导入时选择 zip 后可按分组 / 条目勾选要恢复的内容再解压回所选卡；上传进度弹窗加宽到 360px 并限制在视口内，当前文件名单独一行显示（长名最多两行、悬停看完整路径），所在子目录在下方小字显示，底部提示精简为一行，不再被截断或挤出；文件名 / 目录 / 大小速度 / 剩余时间各行的位置与高度固定预留，切文件或刷新进度时弹窗大小不变；一键导入选择 zip 后先在本机浏览器解析 zip 目录，勾选列表瞬间出现（大备份不再先整包上传到掌机），点「开始导入」才上传并显示上传百分比进度；上传文件夹 / 多文件时单个文件传完不再提前在掌机下屏 HUD 弹「传输完成」，整个上传队列全部成功传完才闪一次（有失败或取消不弹）；文件夹 / 多文件上传的间隙（建目录、重名确认、准备下一文件等）掌机下屏 HUD 保持传输状态不闪回时钟，取消后立即回到空闲；整批传输完成的前景提示显示总文件夹名（多文件夹为「文件夹 等 N 项」）与整批总容量；网页与掌机 HUD 双向响应提速（网页上传心跳加密到 200ms，HUD 暂停 / 继续 / 取消即时同步，网页浮窗 250ms 轮询）；一键导入提供「选择导入 / 全部导入」两种模式：选择导入保持本机解析 zip 后按分组勾选恢复，全部导入不读取压缩包、直接上传整包并解压恢复全部内容；掌机 HUD 与上屏提示的上传百分比按整个文件夹 / 整批总大小计算，下屏进度条仍按当前文件进度显示；掌机端每次打开菜单都默认自动开启服务（未运行则自动拉起），A 键仍可手动启停
- **2.4** — 机内复制 / 移动：右下角进度浮窗（第几项 / 当前文件 / 已用时间 / 完成与失败）；目标已有同名项时先询问
  **跳过已存在的 / 自动改名并存 / 替换**（文件夹合并，覆盖同名文件）；`/cp`、`/mv` 新增 `mode=keep|replace|skip`
- **2.3** — RG DS / RG DS Plus 双屏：上屏状态 / 地址 / 二维码 / 按键，下屏触摸 **HUD**
  （空闲时钟、实时上传进度 / 速度 / 剩余时间；触摸暂停 / 继续 / 取消两下确认）；
  防休眠对齐网页版（10 分钟无操作自动关，传输中续期）；Store 版附带掌机菜单
- **2.2** — 中英文合并成一个包，界面默认跟系统语言、网页 🌐 随时切；掌机菜单加二维码与
  **Y 键防休眠**；网页加「🎮 智能传游戏」
- **2.1.1** — 排序（名称 / 大小 / 修改时间）与多选批量（ZIP / 复制 / 移动 / 删除）
- 更早版本见[包内说明的更新记录](BananaFileManager/README.md#更新记录)

## 授权 / License

MIT, see [LICENSE](LICENSE).
