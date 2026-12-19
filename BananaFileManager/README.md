# BananaFileManager（文件管理服务）

给掌机用的浏览器文件服务器：同一个 Wi-Fi 下的电脑或手机浏览器里就能浏览、上传、下载掌机
文件，不用数据线、不用 SMB 映射。纯 Python 3 标准库，一个文件，零依赖。跑在 BananaOS 上
（Anbernic RG DS Plus / RK3568），任何带 `python3` 的 Linux 也都能跑。

A tiny browser-based file server for retro handhelds (**BananaOS** / Anbernic RG DS
Plus, RK3568): browse, upload and download the files on the device from any
browser on the same Wi-Fi — no USB cable, no SMB mount. Plain Python 3 standard
library, one file, zero dependencies.

- **一个包两种语言 / one package, both languages**：界面默认跟系统语言（BananaOS 设置里的语言，
  `/data/banana/settings.conf` 的 `language=`），网页右上角 **🌐** 一键切换，选择记在当前
  浏览器（cookie `bfm_lang`）；`BFM_LANG=zh|en` 可临时指定。掌机菜单同样跟系统语言。
  The UI follows the system language (`language=` in `/data/banana/settings.conf`,
  then `$LANG`); **🌐** in the page header flips it per browser (cookie `bfm_lang`);
  `BFM_LANG=zh|en` forces one. The handheld menu follows the same setting.
- **双端口 / two ports**：`http://IP:8080/`（明文，更快、无证书提示）和 `https://IP:8443/`（自签 TLS）
- **两个根 / two roots**：卡1 `/data` 和 卡2 `/run/sd2`（插着才显示）
- 分片上传断点续传 · 机内复制 / 移动 · 文件名搜索 · 整目录流式 ZIP64 · 深色主题 · 触屏卡片界面

---

## 截图 / Screenshots

| 中文 / Chinese | |
|---|---|
| ![文件列表，勾选三行后的批量操作条](docs/screenshots/zh-desktop.png) | ![同一列表的深色主题](docs/screenshots/zh-dark.png) |
| 文件列表，勾了三行，上面那条是批量操作 | 深色主题 |
| ![roms/neogeo 目录，面包屑是 根目录 / roms / neogeo](docs/screenshots/zh-folders.png) | ![窄窗口下的卡片式列表，批量条固定在底部](docs/screenshots/zh-mobile.png) |
| 子目录（带面包屑） | 手机竖屏 |

| English | |
|---|---|
| ![File list with three rows ticked, the batch bar above the table](docs/screenshots/en-desktop.png) | ![The same list in the dark theme](docs/screenshots/en-dark.png) |
| File list — three rows ticked for one action | Dark theme |
| ![NEOGEO roms folder, breadcrumb Root / roms / neogeo](docs/screenshots/en-folders.png) | ![Card layout on a narrow window, batch bar at the bottom](docs/screenshots/en-mobile.png) |
| A subfolder, with the breadcrumb | Phone layout |

都是这版在 RG DS Plus 上跑出来的真实界面；排序、明暗主题和语言都记在浏览器里。
Captured from this build on an RG DS Plus; the sort order, theme and language are
remembered per browser.

---

## 中文说明

### 功能

- 浏览器里**浏览目录 / 下载 / 上传**（可多选）/ 删除 / 重命名 / 新建文件夹
- **上传文件夹**：点「📁 上传文件夹」选一个目录，整棵树按原结构传到当前目录（浏览器支持 `webkitdirectory` 即可）
- **拖拽上传**：把文件或整个文件夹直接拖进页面，松手就传
- **智能传游戏**：点「🎮 智能传游戏」一次选中一堆 ROM，按后缀自动归类到 `roms/<机种>/`（gba / nds / gbc / gb / nes / snes / psx / psp / n64 / megadrive / c64 …，不认识的放 `roms/`；目录不存在会自己建）
- **多任务上传队列**：边传边加，进度框下面列出排队 / 暂停的任务，一个传完自动接下一个；整队一个「⏸ 暂停 / ▶ 继续」键和一个「✕ 取消上传」（点两下确认）
- **断点续传**：4 MB 分片写到 `xxx.part`；暂停、断网、关掉页面都不丢进度，下次打开会把没传完的任务列出来（已传多少 / 还差多少 / 传到哪），重选一次同名文件从断点接着传；选「不要了」就把 `.part` 缓存删掉
- **重名冲突提示**：替换 / 并存（自动改名 `xxx (1).nds`）/ 跳过这个，可勾选「对后续所有冲突都用这个选择」；目标目录和文件名按需读取，选完文件夹马上弹出，大文件夹也不用等；仅英文大小写不同视为同名（`GBA` 与 `gba` 视为同一个文件夹 / 文件：上传时复用已有目录不新建，复制 / 移动时先按重名询问，选「替换」合并进已有文件夹并覆盖同名文件，不会悄悄生成 `(1)`）
- **机内复制 / 移动 + 粘贴**：每行「复制」「移动」在「⬇ 下载」左边，到目标文件夹按「📋 粘贴」。同一张卡上是改名（秒完成），跨卡退化成复制 + 删源；右下角浮窗显示进度（第几项 / 当前正在传输的文件名（文件夹内显示 文件夹/文件）/ 已用时间 / 已处理大小 / 速度 / 剩余时间 / 文件夹内文件计数），目标已有同名项时先询问：跳过已存在的 / 自动改名并存 / 替换（文件夹合并，覆盖同名文件）；传输中可以自由切换目录浏览，浮窗保留、任务不中断，刷新页面后自动接上进度；浮窗与掌机下屏 HUD 都能暂停 / 继续 / 取消（取消会清理半成品并保留源文件）；复制完可连续粘贴，移动完剪贴板自动清空
- **搜索文件名**：工具栏「🔍 搜索文件名…」，在当前目录及子目录里递归找（勾「整张卡」从最外层找）；命中的字高亮，按「完全同名 → 开头匹配 → 包含」排序，每行写着所在目录，可直接「打开 / 📂 所在文件夹 / ⬇ 下载 / 复制 / 移动」。只比文件名、不读内容，最多 400 条、8 秒 / 20 万项预算；`.part` 不会出现
- **排序**：点表头「名称 / 大小 / 修改时间」或搜索框右边的下拉框；文件夹始终排最前，选择记在本机
- **多选批量**：勾上几行（或表头总开关），一次 ZIP 打包下载 / 复制 / 移动 / 删除；手机上勾选时底部条自动换成批量操作
- **整目录打包下载**：文件夹点「⬇ 下载」直接流式打成 ZIP64 传过来，不占掌机临时空间，支持 >4 GB
- **上传进度弹窗**：整体百分比、当前文件、已传 / 总大小、上传速度和剩余时间，实时刷新；弹窗宽 360px 且不超出窗口，当前文件名单独一行显示（长名最多两行，悬停 title 看完整路径），所在子目录在下方小字显示；各信息行固定预留高度（文件名两行、目录一行、剩余时间行即使暂时为空也占位，完成态按钮隐藏但保留高度），传输过程中弹窗大小不跳动；上传文件夹 / 多文件时掌机下屏 HUD 只在整批全部成功传完后才弹「传输完成」
- **防休眠（网页端按钮）**：右上角「☕ 防休眠」，`https://` 下用 `navigator.wakeLock` 阻止电脑 / 手机空闲休眠锁屏；`http://` 页面浏览器不给这个 API，会如实显示「开（受限）」；10 分钟无操作自动关。掌机菜单里 **Y 键**是主机端防休眠（写 `/run/banana/transfer.pid`，合盖也不断连）
- **手机 / 触屏界面**：窗口窄于 760 px 时文件列表变成卡片（一条一个文件，按钮 40px+），底部固定「⬆ 上传文件 / 📁 文件夹 / 📋 粘贴」，搜索结果同样是卡片
- **深色主题**：右上角「🌙 深色 / ☀️ 浅色」一键切换，记在本地，刷新、换目录都保持
- **双端口**：`http://IP:8080/`（明文，更快、无证书提示）和 `https://IP:8443/`（加密）同时可用
- **大文件不卡**：流式落盘，内存占用恒定
- **崩了会自己回来**：服务进程异常退出后 2 秒自动重启（supervisor）
- **中英文合一**：同一个文件里两套页面模板（`TPL_ZH` / `TPL_EN`），默认跟系统语言，页面 🌐 可切
- 两个根随意切：**卡1 `/data`** 和 **卡2 `/run/sd2`**（第二张 TF 卡，插着才显示）
- **无需账号密码**（打开即用；想加认证就在 `BananaFileManager.py` 顶部填 `USER` / `PASSWORD`）

### 安装

**方式一：一键脚本（推荐）**

```sh
tar xzf BananaFileManager-2.5.tar.gz -C /data
sh /data/BananaFileManager/install.sh
```

脚本会装到 `/data/BananaFileManager`、装好 Ports 入口和图标、启动服务并打印访问地址。
没有 Ports 目录的环境会自动跳过菜单部分，网页功能不受影响。

**方式二：手动**（证书已生成好放在 `cert/`，10 年有效）

```sh
sh start.sh          # 后台守护进程，脱离启动器进程组
sh stop.sh
python3 BananaFileManager.py    # 或者前台直接跑
```

**方式三：直接放根目录版**：`tools/make-local-package.py` 打的整目录包，解压出来是一个
`BananaFileManager/` 文件夹（含 `libs/`、`fonts/`、证书、Ports 入口），整个丢到 `/data` 下
就能 `sh start.sh`，不用装。

### 使用

```
http://<掌机IP>:8080/     ← 明文，没有证书警告，速度更快（推荐）
https://<掌机IP>:8443/    ← 加密；首次会报「证书不安全」→ 高级 → 继续访问
```

也可以试 `banana.local`（取决于电脑的 mDNS 支持）。打开就是文件列表，没有登录页。

- **上传**：点「⬆ 上传文件」可多选、「📁 上传文件夹」或直接把文件 / 文件夹拖进页面；
  进度弹窗显示百分比、当前文件、速度、剩余时间，可暂停 / 继续 / 取消
- **断点续传**：下次打开会列没传完的任务，选继续就重选一次同名文件从断点接着传
- **重名**：同名时立刻弹窗询问：替换 / 并存（`xxx (1).nds`）/ 跳过（按需读取目标目录，大文件夹也不用等）
- **下载**：点文件名，或每行「⬇ 下载」（文件夹自动打包成 zip）
- **复制 / 移动**：每行「复制」或「移动」→ 进目标文件夹 →「📋 粘贴」；右下角浮窗显示进度，可切目录浏览、刷新后自动重连，可暂停 / 继续 / 取消（掌机下屏也能控制），目标里已有同名项会先问：跳过 / 自动改名并存 / 替换；一键导入配置同样按分组 / 条目勾选后再恢复（选完 zip 先在本机浏览器解析目录、列表马上出现，点「开始导入」才上传并显示进度）
- **语言**：右上角 🌐 切换中文 / English，立即生效并记在浏览器里；默认跟系统语言
- **停止**：`sh /data/BananaFileManager/stop.sh`

### Ports 菜单与二维码

装好 Ports 入口后，**Ports → BananaFileManager** 打开全屏菜单：显示服务状态、所有 IP 地址和
**扫码直达二维码**（手机扫一下就能打开网页）。

- 每次打开菜单都会**自动开启服务**（服务没在跑就先拉起来），A 键仍可手动启停
- **A 键**：启动 / 停止服务　**Y 键**：开 / 关主机端防休眠　**B 键**：退出
- 防休眠跟网页版一致：开启时弹窗提醒，10 分钟无操作或传输自动关闭（传输中会续期），
  服务停止 / 退出菜单时自动释放；菜单不再自动退出
- **RG DS / RG DS Plus 双屏**：上屏显示状态、地址、二维码、右上角电量（百分比 + 电池图标 + 状态标签：充电中显示金色 ⚡ 与「充电中」并整块变绿，充满显示「已充满」，≤15% 红色并标「低电」；胶囊宽度按文字自适应靠右）与操作按钮；下屏是触摸 **HUD**——
  空闲显示时钟，浏览器上传时实时显示文件名、百分比、进度条、已传 / 总大小、速度与剩余时间，
  触摸「暂停传输 / 继续传输 / 取消传输（点两下确认）」直接控制浏览器里的上传
- 菜单语言跟系统语言（找不到中文字体时自动英文）

### 安全说明

- 只在局域网用，别把 8080 / 8443 暴露到公网（默认没有密码，任何能连上的人都能改文件）
- 想开认证：在 `BananaFileManager.py` 顶部填 `USER` / `PASSWORD` 再重启（Cookie 和 Basic Auth 都接受）
- `cert/` 里的自签私钥是公开随仓库发布的，只防顺手嗅探；在意就自己重新生成一对

### 速度说明（实测）

掌机的 WiFi 芯片（rtl8821cs）挂在 SDIO 总线上，瓶颈在链路而不在软件：

| 项目 | 实测 |
|---|---|
| TF 卡写入 | 33 MB/s（不是瓶颈） |
| 2.4 GHz WiFi 上传 / 下载 | 4.7 / 4.8 MB/s |
| 5 GHz WiFi 上传 | 5.6–6.0 MB/s |
| 纯 TCP（无 HTTP / TLS / 写盘） | 4.7 MB/s（说明链路已跑满） |
| 3 条并发连接 | 4.9 MB/s（加并发无收益） |

能做的提速只有**连 5 GHz**（约 +25–80%）：Settings → Network 里选带 `-5G` 后缀的 SSID，
或往 `/data/banana/wifi.conf` 追加 `network={ssid="你的5G" psk="密码" priority=7}`。

### 更新记录

- **2.5** — 掌机菜单上屏右上角显示掌机电量（百分比 + 电池图标 + 状态标签：充电中显示金色 ⚡ 与「充电中」并整块变绿，充满显示「已充满」，≤15% 红色并标「低电」，胶囊宽度按文字自适应靠右；读不到电池时退回原来的标题说明）；机内复制 / 移动实机修复：进度浮窗自适应宽度、长文件名和目标路径换行不截断，新增已处理大小 / 速度 / 剩余时间，完成浮窗不再被刷新截断；掌机下屏 HUD 实时显示机内复制 / 移动进度（操作类型、文件名、百分比、大小、速度、剩余时间、第几项）；卡1 / 卡2 切换保留当前相对目录，目标卡没有该目录时回到上次在这张卡停留的目录（浏览器本地按卡记住，提示语注明原路径与落点；目标卡有同名目录仍直接进入）；机内复制 / 移动支持暂停 / 继续 / 取消（网页浮窗与掌机下屏 HUD），切目录时浮窗保留，刷新后自动重新挂上，取消清理半成品且源文件不动；速度显示带平均速度兜底并显示文件夹内文件计数与当前正在传输的文件名（文件夹内显示为 文件夹/文件，随进度实时刷新，掌机下屏 HUD 同步显示）；新增「一键备份配置 / 一键导入配置」：按卡选择并打包 roms（可按机种勾选）、金手指、着色器、store 与存档相关目录（saves、states、nds-saves、save-backups、save-vault 等，自动列出卡上已有存档目录）为 zip 下载，导入时先解析 zip 并按分组 / 条目勾选要恢复的内容，再解压覆盖回所选卡根目录；上传进度弹窗加宽并自适应视口，当前文件名单独一行显示、所在子目录小字显示（悬停看完整路径），底部提示精简为一行；一键导入选完 zip 先在本机浏览器解析 zip 目录（不再先把整包传上掌机），点「开始导入」才上传并显示上传百分比进度；上传文件夹 / 多文件时单个文件传完不再提前触发掌机下屏 HUD「传输完成」，整批全部成功传完才闪一次（有失败或取消不弹）；传输间隙（建目录、重名确认、准备下一文件等）下屏 HUD 保持传输状态不闪回时钟，取消后立即回到空闲；整批完成提示显示总文件夹名（多文件夹为「文件夹 等 N 项」）和整批总容量；网页与掌机 HUD 双向响应提速（网页上传心跳 200ms，HUD 暂停 / 继续 / 取消即时同步，网页浮窗 250ms 轮询）；一键导入新增「选择导入 / 全部导入」两种模式：选择导入仍在本机解析 zip 后按分组 / 条目勾选恢复，全部导入不读取压缩包、直接上传整包并解压恢复全部内容；掌机 HUD 与上屏提示的上传百分比按整个文件夹 / 整批总大小计算，下屏进度条仍按当前文件进度显示；掌机端每次打开菜单都默认自动开启服务（未运行则自动拉起），A 键仍可手动启停
- **2.4** — 机内复制 / 移动：右下角进度浮窗（第几项 / 当前文件 / 已用时间 / 完成与失败状态）；目标已有同名项时先询问：跳过已存在的 / 自动改名并存 / 替换（文件夹合并，覆盖同名文件，写临时文件后原子替换）；/cp、/mv 新增 mode=keep|replace|skip
- **2.3** — RG DS / RG DS Plus 双屏：上屏状态 / 地址 / 二维码 / 按键，下屏触摸 **HUD**（空闲时钟、实时上传进度 / 速度 / 剩余时间、传输完成卡片；触摸暂停 / 继续断点续传 / 取消两下确认）；防休眠对齐网页版（30 秒退出取消，10 分钟无操作或传输自动关，开启时上屏弹窗）；弹窗 / toast 不再上下屏重复；旧安装证书自动迁移，没有证书时只显示实际监听的 8080
- **2.2** — 中英文合并成一个包：界面默认跟系统语言（`settings.conf` 的 `language=`），网页右上角 🌐 随时切（cookie `bfm_lang`），`BFM_LANG=zh|en` 可强制；掌机菜单显示二维码 + **Y 键防休眠**；网页加「🎮 智能传游戏」，ROM 按后缀自动归进 `roms/<机种>/`
- **2.1.1** — 排序（名称 / 大小 / 修改时间，记在本机）、多选批量（一次 ZIP / 复制 / 移动 / 删除）
- **2.1** — 触屏界面：窄于 760 px 换卡片列表、底部固定操作条、搜索结果也是卡片
- **2.0** — 文件名搜索（递归、8 秒 / 20 万项预算、最多 400 条、不列 `.part`）
- **1.9** — 暂停 / 继续合成一个键，加「✕ 取消上传」（两下确认），去掉队列每行的小按钮
- **1.8** — 续传一步到位；深色主题
- **1.7** — 多任务上传队列；机内复制 / 移动 / 粘贴；网页端防休眠
- **1.6** — 断点续传（4 MB 分片 + `.part`）；包内自带 PySDL2 与字体，任何机器都能起菜单
- **1.3** — 分片上传；**1.0** — 第一版（浏览 / 下载 / 上传 / 重命名 / 删除）

---

## English

### Features

| | |
|---|---|
| **Browse / download / upload** | multi-select upload, delete, rename, create folder |
| **Upload a folder** | pick a directory and the whole tree is recreated here (`webkitdirectory`) |
| **Smart ROM** | pick a pile of ROM files; each one lands in `roms/<system>/` by extension (gba / nds / gbc / nes / snes / psx / psp / n64 / megadrive / c64 …, unknown → `roms/`; folders are created on demand) |
| **Drag and drop** | drop files *or* folders straight onto the page |
| **Upload queue** | keep adding files while one is uploading; batches run one after another behind a single Pause / Resume button and one Cancel upload button |
| **Resume after a drop** | 4 MB chunks written to `xxx.part`; pause, lose Wi-Fi or close the page and the unfinished tasks are listed next time, continuing from the exact byte |
| **Name conflicts** | Replace / Keep both (`name (1).nds`) / Skip, with "apply to all remaining" |
| **Copy / move on the device** + paste | data never crosses the browser, so a 1 GB folder moves instantly on the same card; cross-card falls back to copy + delete; a bottom-right popup shows progress, and same-name targets ask Skip / Keep both (auto-rename) / Replace (folders merge, same-name files overwritten) |
| **Search by name** | recursive, under the current folder or the whole card; hits highlighted, sorted exact → prefix → contains, with a location column |
| **Sort** | click Name / Size / Modified, or pick the order from the box next to the search field; folders stay on top and the choice is remembered |
| **Multi-select** | tick rows (or the header box) and download them as one ZIP, copy them, move them or delete them in one go |
| **Folder download** | streams a ZIP64 archive on the fly, no temp file, works past 4 GB |
| **Live progress** | percentage, current file, speed, ETA; the UI refreshes on a 400 ms timer so the main thread stays free |
| **Touch UI** | below 760 px the list turns into cards with 40 px targets and a fixed bottom action bar |
| **Dark theme** | one-click toggle, remembered in `localStorage` |
| **Sleep guard** | web button keeps the PC / phone awake during long uploads (Wake Lock, HTTPS only, auto-off after 10 min idle); in the handheld menu **Y** toggles the host-side guard (`/run/banana/transfer.pid`) |
| **Languages** | Chinese and English in one package: follows the system language (`language=` in `/data/banana/settings.conf`, then `$LANG`), 🌐 in the page header flips per browser (cookie `bfm_lang`), `BFM_LANG=zh\|en` forces one |
| **Self-healing** | the supervisor restarts the server 2 s after a crash |
| **Optional login** | fill `USER` / `PASSWORD` at the top of the script; empty means no login page |

### Install

**One-shot script** (recommended). Copy the folder to the device and run:

```sh
tar xzf BananaFileManager-2.5.tar.gz -C /data
sh /data/BananaFileManager/install.sh
```

It installs to `/data/BananaFileManager`, adds the Ports entry and icon, starts
the server and prints the URLs. Machines without a Ports folder skip the menu
part and keep the web UI.

**Manual** — just run it, the certificate ships in `cert/`:

```sh
sh start.sh                      # background daemon, leaves the launcher's process group
sh stop.sh
python3 BananaFileManager.py     # or run it in the foreground
```

**Drop-in folder** — `python3 tools/make-local-package.py 2.5` builds a zip whose
`BananaFileManager/` folder (with `libs/`, `fonts/`, the certificate and the
Ports entry) just goes under `/data`; then `sh start.sh`. Nothing to install.

### Use

Open either address in a browser on the same network (the first one is faster):

```
http://<handheld-ip>:8080/     plain HTTP, no certificate warning
https://<handheld-ip>:8443/    TLS with a self-signed certificate
```

The HTTPS certificate is self-signed: the browser warns once, click
**Advanced → Proceed**. Data is neither uploaded anywhere nor sent to any third
party — the script only talks to the browser that opened it.

- **Upload** — "⬆ Upload files" (multi-select), "📁 Upload folder", "🎮 Smart ROM", or drag things onto the page
- **Pause / resume** — one button that turns into `▶ Resume`; the offsets stay on the device, and a page reload offers to continue where it stopped
- **Conflicts** — you are asked per file, with a "use this for all" checkbox
- **Copy / move** — click Copy or Move on a row, open the target folder, click 📋 Paste (paste as often as you like; Move clears the clipboard); a bottom-right popup shows progress, and you are asked Skip / Keep both (auto-rename) / Replace when the target already has the same name
- **Download** — the file name, or "⬇ Download" on the row; folders are zipped on the fly
- **Search** — type part of a name, press Enter; tick "Whole card" to start from the top of the card
- **Language** — 🌐 in the header switches 中文 / English; the choice is kept in a cookie for this browser
- **Roots** — "Card 1 /data" and "Card 2 /run/sd2" at the top

### Ports menu

With the installer's Ports entry, **Ports → BananaFileManager** shows a small
full-screen menu: the server state, every IP address and a **QR code** for the
main HTTP URL. A toggles the server, Y toggles the host-side sleep guard, B
exits; the menu no longer auto-exits. The sleep guard follows the web version:
a popup when enabled, auto-off after 10 minutes without activity or transfers
(transfers keep it alive), released when the server stops or the menu exits.
The server keeps running after the menu exits, so you are back in the launcher
immediately. The menu follows the system language as well.

On dual-screen handhelds (RG DS / RG DS Plus) the top screen shows status,
addresses, QR code, the battery level in the top-right corner (percent + battery
icon, green with a bolt while charging/full, red at 15% or less) and buttons,
while the bottom touch screen is a **HUD**: a
clock while idle, live upload progress (name, percent, bar, transferred/total,
speed, ETA) while a browser uploads, with touch buttons to pause, resume from
the breakpoint or cancel the transfer (tap twice to confirm).

### Security

- **LAN use only.** There is no password by default: anyone who can reach port
  8080 or 8443 can delete your files. Never expose it to the internet.
- To require a login, set `USER` and `PASSWORD` at the top of
  `BananaFileManager.py` and restart. Cookie and Basic Auth are both accepted.
- The self-signed key pair in `cert/` is public (it ships with this repository).
  It only protects the local hop against casual sniffing — regenerate it if you
  care: `openssl req -x509 -newkey rsa:2048 -nodes -keyout cert/key.pem \
  -out cert/cert.pem -days 3650 -subj "/CN=banana"` and restart.

### Files

```
BananaFileManager.py   the server (stdlib HTTP + TLS + file manager; TPL_ZH + TPL_EN inside)
menu.py                on-device menu (SDL2, full screen, QR code, Y = sleep guard)
install.sh             one-shot installer
start.sh / stop.sh     start / stop the daemon
ports/                 Ports launcher (installed to /data/roms/ports/)
images/                Ports icon
cert/                  self-signed certificate and key
fonts/                 bundled pixel font (Pixelify Sans)
libs/sdl2/             bundled PySDL2, so the menu works without PortMaster
```

### Measured throughput

The Wi-Fi chip (rtl8821cs) sits on the SDIO bus, so the ceiling is the link, not
the software:

| | measured |
|---|---|
| TF card write | 33 MB/s (not the bottleneck) |
| 2.4 GHz upload / download | 4.7 / 4.8 MB/s |
| 5 GHz upload | 5.6–6.0 MB/s |
| raw TCP, no HTTP/TLS/disk | 4.7 MB/s (so the link is saturated) |
| 3 parallel connections | 4.9 MB/s (no gain) |

Joining the 5 GHz SSID is the only real speed-up (~+25–80%).

### Changelog

- **2.5** — the handheld menu's top screen shows the battery level in the top-right corner (percent + battery icon, green with a bolt while charging/full, red at 15% or less; falls back to the old caption when no battery is present); on-device copy / move fixes from real-device testing: the progress popup adapts to narrow screens and wraps long file names and target paths instead of cutting them off, adds processed bytes / total size, speed and ETA, and the done popup is no longer wiped by the refresh; the handheld lower-screen HUD now shows live internal copy / move progress (operation, file name, percent, size, speed, ETA, item N of M); switching Card 1 / Card 2 keeps the current relative folder, and when the target card lacks it you go back to the folder you last had open on that card (remembered per card in the browser; the notice names both the missing path and where you landed; if the target card does have the same folder it still opens it directly); adds one-click backup / restore: pick a card and pack roms (per system), cheats, shaders, store and every save-related folder found on the card (saves, states, nds-saves, save-backups, save-vault, …) into a zip, then restore extracts such a zip back onto a chosen card root, overwriting same-name files; upload gaps (creating folders, duplicate-name prompts, preparing the next file) keep the handheld lower-screen HUD in the transfer state instead of flashing back to the clock, and cancelling returns it to idle right away; the completion popup shows the total folder name (「Folder 等 N 项」 for multiple folders) and the whole batch's total size; web ↔ handheld HUD controls respond much faster (200ms upload heartbeats, immediate pause / resume / cancel sync, 250ms web popup polling); one-click restore now offers two modes — 「选择导入」 reads the zip in the browser and lets you tick groups / items, while 「全部导入」 does not read the zip at all and uploads the whole backup to restore everything directly; the handheld HUD and top-screen hint show upload percentage based on the whole folder / batch total size, while the lower-screen progress bar keeps showing the current file's progress
- **2.4** — on-device copy / move: bottom-right progress popup (item N of M, current file, elapsed, done / failure state); when the target already has the same name it asks Skip existing / Keep both (auto-rename) / Replace (folders merge, same-name files are overwritten atomically through a temp file); /cp and /mv accept mode=keep|replace|skip
- **2.3** — RG DS / RG DS Plus dual screens: top shows status / addresses / QR / buttons; the lower touch screen is a **HUD** (idle clock, live upload progress / speed / ETA, done card; tap to pause, resume from the breakpoint or cancel with a two-tap confirm). Sleep guard now matches the web page: no 30 s auto-exit, 10 min idle / no-transfer auto-off, popup notice on the top screen only; toasts show on the bottom screen only. Certificates are migrated from the old install; without a certificate only the actually listening 8080 is shown
- **2.2** — one package for both languages (system language by default, 🌐 switch per browser, `BFM_LANG` override); QR code + Y sleep guard in the handheld menu; Smart ROM upload in the page
- **2.1.1** — sort by name / size / modified (folders on top, remembered), and tick rows for one ZIP, one copy, one move or one delete
- **2.1** — touch UI: card list below 760 px, fixed bottom bars, horizontal crumbs; search results also become cards
- **2.0** — search by file name (recursive, budgeted at 8 s / 200k entries, 400 hits max, `.part` files excluded)
- **1.9** — pause and resume merged into one button, added "✕ Cancel upload" (two taps), removed the per-row buttons in the queue
- **1.8** — resume in one step, dark theme
- **1.7** — upload queue, copy / move / paste on the device, sleep guard
- **1.6** — resume after a drop (4 MB chunks); bundled PySDL2 and fonts so the menu runs anywhere
- **1.3** — chunked upload; **1.0** — first version: browse / download / upload / rename / delete

## License

MIT — see [LICENSE](../LICENSE).
