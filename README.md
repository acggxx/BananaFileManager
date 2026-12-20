**感谢香香猛男提供的ROM管理器源码！**

---

# BananaFileManager · 香蕉全能管理器

<a id="zh"></a>

**简体中文** ｜ [English](#english)

给掌机用的浏览器文件服务器与游戏管理台。同一个 Wi-Fi 下，电脑或手机的浏览器打开就能浏览、上传、下载、整理掌机里的文件；内置「游戏管理」，可识别 22 个平台的 ROM 并按名称匹配封面，把本地素材（天马 / ES-DE / SaveDeck）里缺的封面补进掌机。纯 Python 3 标准库，一个文件，零依赖，跑在 BananaOS（Anbernic RG DS / RG DS Plus，RK3568）上，任何带 `python3` 的 Linux 也都能跑。

```
http://<掌机IP>:8080/     明文 HTTP，无证书提示，速度更快（推荐）
https://<掌机IP>:8443/    自签 TLS，首次点「高级 → 继续访问」
```

## 特性一览

- **双存储卡**：卡1 `/data`、卡2 `/run/sd2`（插卡才显示），顶层随意切换并保留当前目录
- **文件管理**：浏览 / 下载 / 多选上传 / 上传文件夹 / 拖拽上传 / 新建 / 重命名 / 删除 / 递归搜索 / 排序 / 多选批量（ZIP、复制、移动、删除）/ 整目录流式 ZIP64 下载 / 机内复制移动粘贴
- **游戏管理**：22 平台 ROM 识别与封面刮削、本地 ROM 对比与「掌机已有 ROM」两种模式、多文件夹选择、子文件夹勾选弹窗、拖入多文件夹、手动封面、列表 / 封面墙、封面大小切换
- **传输**：多任务上传队列、4 MB 分片断点续传、暂停 / 继续 / 取消（网页与掌机下屏都能控制）、重名询问、传输中离页二次确认
- **备份还原**：「一键备份配置 / 一键导入配置」，按卡打包 roms、金手指、着色器、存档等目录；导入支持「选择导入 / 全部导入」
- **掌机菜单**：SDL2 全屏菜单，双屏显示、二维码、电量、自动开服务、下屏实时传输 HUD、主机端防休眠
- **界面**：中英双语（跟系统语言，网页 🌐 可随时切换）、深色主题、窄屏卡片布局

## 游戏管理（2.6）

页头「📁 文件管理 / 🎮 游戏管理」两个标签切换。游戏管理在电脑浏览器里完成平台识别、封面匹配与上传，掌机下屏照常显示进度，可暂停 / 继续 / 取消。

### 平台识别与封面匹配

- **22 个平台**：NES、SNES、GB、GBC、GBA、NDS、N64、**Nintendo 3DS**（`.3ds/.cci/.cxi/.app/.cia/.3dsx`）、Mega Drive、PS1、**PlayStation 2**（`.iso/.chd/.cso/.bin/.cue/.m3u`）、PSP、PICO-8、Commodore 64、ZX Spectrum、Arcade（FBNEO）、Neo Geo、CPS-1 / CPS-2 / CPS-3、Game & Watch、Ports
- **平台目录别名**：`GBA hack` / `GBA vib` → gba，`famicom`、`FC官方` / `FC非官方` / `FC hack` → nes，`sfc` / `SFC hack` → snes，`MD` / `MD hack` → megadrive，`pico8` → pico-8，`PS1` / `PCSX2` / `3DS` / `N3DS` 等都能识别；`NGC` / `WII` / `DC` 等不支持的目录自动跳过，不会按扩展名误归到别的平台
- **三种素材来源**：
  - 天马：`media/<游戏>/` 下的 `boxfront`（封面）、`logo`（字标）、`cover`
  - ES-DE：`downloaded_media/` 下的 `covers` / `marquees`，支持嵌套目录
  - SaveDeck：`<平台>/savedeck.toml` + `<平台>/media/<游戏>/cover.png|jpg`，解析其中的 `name` / `file` / `cover`；缺失 `cover` 字段时回退 `x_pegasus_assets_box_front` / `x_pegasus_assets_logo`
- **匹配规则**：PNG > JPG > WEBP 优先级；`cover.png` / `cover.jpg` / `cover.webp` 均识别；5 级名称匹配（精确 → 去括号 → 前缀变体 → 模糊 ≥ 0.80 → 不匹配）；多版本共用封面目录、`name` 与文件名不同、`大标题 · 分卷` 多碟条目、带 `(Disc N)` 的 ROM 都能对上；WebP 封面在浏览器里转成 PNG 再上传
- **只传缺的**：已有封面的游戏自动跳过；手动指定的封面优先；上传目标为掌机 `media/box`、`media/label` 对应位置

### 两种工作模式

- **本地 ROM 对比**：选择电脑上的 ROM 文件夹和封面素材文件夹，页面在本地识别平台、按名称匹配掌机 `/roms` 里的 ROM，列出每个游戏缺什么封面，只把缺失的素材经现有上传队列写进掌机；支持搜索、平台筛选、列表 / 封面墙、多选 / 反选 / 勾选当前筛选，最多显示 300 项（可搜索或筛选缩小范围）
- **掌机已有 ROM**：不选本地目录也能列出卡上 `roms/` 的全部 ROM（含子目录、真实文件名与大小），支持搜索、有封面 / 缺封面筛选、列表 / 封面墙、封面缩略图、多选 / 反选；点「🖼 匹配封面」若尚未选本地素材会直接弹出素材文件夹选择框，只上传封面 / 字标、不动 ROM

### 选择本地文件夹

浏览器系统目录框一次只能点选一个目录，因此提供三种方式：

1. **多次选择累加**：重复点「选择 ROM 文件夹」可累加多个文件夹，已选文件夹以标签展示，可单独 ✕ 移除
2. **子文件夹勾选弹窗**：选到含多个平台子文件夹的上级目录（例如整个 `Roms`）时自动弹窗，列出每个子文件夹及其 ROM 数量，可勾选 / 全选 / 全不选 / 反选，只扫描勾选的部分
3. **直接拖入**：在资源管理器里框选或按住 Ctrl 多选多个文件夹，拖到卡片上即可一次加入（递归读取子目录）

选 ROM 文件夹时会自动扫描其中的封面素材（天马 `media/`、ES-DE `downloaded_media/`、SaveDeck `savedeck.toml`），立即匹配；也可直接选 `media` 素材文件夹（即使没有 `savedeck.toml` 也会按 `<游戏>/cover.png|jpg` 识别）；手动另选的素材文件夹优先。

### 封面浏览与整理

- **列表 / 封面墙**：一键切换，记住上次偏好
- **封面大小**：下拉可选「默认封面形状」（随封面原图比例）、「正方形」、「长方形」（3:4 竖版）
- **平台筛选**：搜索栏下方列出全部平台及各自数量，点一下筛选、再点取消
- **汇总徽章可点**：共 N / 待传输 / 缺 ROM / 缺封面 / 已完整 / 未匹配封面，点一下按对应条件筛选，再点取消
- **手动封面**：每行 / 每张卡片的 🖼 可手动指定封面（PNG / JPG / WebP，WebP 自动转 PNG），标记为「手动封面」，可 ✕ 取消
- **失败重试**：传输失败的条目会保留，点「🔁 重试失败」只重传失败的文件，不重复已成功的
- **同名冲突**：汇总栏显示可点击的「同名冲突」徽章（列出完整来源路径），传输前再次弹窗确认，同名目标自动去重只上传一份、不会互相覆盖
- **删除所选**：勾选后点「🗑 删除所选」，弹窗显示可删数量，可选「仅删封面」或「删 ROM 与封面」，只操作 `roms/` 下的真实文件并自动刷新
- **清除列表**：本地模式的「🗑 清除 ROM 传输列表」只清空已选文件夹与本地列表，不动电脑上的文件

## 文件管理

- **上传**：「⬆ 上传文件」可多选、「📁 上传文件夹」整棵目录树按原结构上传，也可把文件 / 文件夹直接拖进页面
- **智能传游戏**：「🎮 智能传游戏」一次选中一堆 ROM，按后缀自动归类到 `roms/<机种>/`（gba / nds / gbc / gb / nes / snes / psx / psp / n64 / megadrive / c64 …，不认识的放 `roms/`，目录不存在自动创建）
- **多任务上传队列**：边传边加，一个传完自动接下一个；整队一个「暂停 / 继续」键和一个「取消上传」（点两下确认）
- **断点续传**：4 MB 分片写入 `xxx.part`；暂停、断网、关闭页面都不丢进度，下次打开会列出未完成任务，重选同名文件从断点接着传
- **重名处理**：同名时弹窗询问「替换 / 并存（`xxx (1).nds`）/ 跳过」，可勾选「对后续所有冲突都用这个选择」；仅英文大小写不同视为同名（`GBA` 与 `gba` 是同一个文件夹 / 文件）；目标目录与文件名按需读取，大文件夹也不等待
- **机内复制 / 移动 / 粘贴**：每行「复制」「移动」后进目标文件夹点「📋 粘贴」；同一张卡内即时完成，跨卡退化为复制 + 删源；目标已有同名项时询问「跳过已存在的 / 自动改名并存 / 替换（文件夹合并）」；复制完可连续粘贴，移动完剪贴板自动清空
- **进度浮窗**：显示第几项、当前文件名（文件夹内显示「文件夹/文件」）、已处理大小、速度、剩余时间、文件夹内文件计数；宽度自适应、长文件名与目标路径换行不截断；传输中可自由切换目录，浮窗保留、刷新页面后自动接上进度；可暂停 / 继续 / 取消（取消清理半成品、保留源文件）
- **搜索**：「🔍 搜索文件名…」在当前目录及子目录递归查找，可勾「整张卡」从最外层找；命中高亮，按「完全同名 → 开头匹配 → 包含」排序，每行显示所在目录，可直接打开 / 所在文件夹 / 下载 / 复制 / 移动；只比文件名，最多 400 条，不含 `.part`
- **排序**：点表头「名称 / 大小 / 修改时间」或搜索框右侧下拉；文件夹始终排最前，选择记在本机
- **多选批量**：勾选多行（或表头总开关）后一次 ZIP 打包下载 / 复制 / 移动 / 删除
- **整目录打包下载**：文件夹点「⬇ 下载」流式打成 ZIP64 传回，不占掌机临时空间，支持大于 4 GB
- **一键备份 / 导入配置**：按卡打包 roms（可按机种勾选）、金手指、着色器、store 与存档相关目录（saves、states、nds-saves、save-backups、save-vault 等）为 zip；导入时「选择导入」先在本机浏览器解析 zip 目录，按分组 / 条目勾选后上传恢复，「全部导入」不读取压缩包、直接上传整包解压恢复全部内容
- **防休眠**：右上角「☕ 防休眠」同时保活掌机主机（服务端写 `/run/banana/transfer.pid`，合盖也不断连），并在 `https://` 下用 Wake Lock 阻止这台设备空闲熄屏 / 锁屏，10 分钟无操作或传输自动关闭；掌机菜单 **Y 键**为主机端防休眠
- **深色主题**：「🌙 深色 / ☀️ 浅色」一键切换并记住
- **手机 / 触屏界面**：窗口窄于 760 px 时列表变为卡片，按钮加大，底部固定操作条
- **语言**：右上角 🌐 切换中文 / English，记在当前浏览器；默认跟随系统语言（`/data/banana/settings.conf` 的 `language=`，其次 `$LANG`），`BFM_LANG=zh|en` 可强制指定

## 传输保护

- 传输进行中点击页头「📁 文件管理 / 🎮 游戏管理」、换卡、切语言或进入游戏管理时，先弹出确认（留在本页继续传输 / 中断并离开），不再一点就悄悄中断
- 确认离开会中止当前请求并清理 `.part` 断点；刷新 / 关闭页面也会提醒
- 传输进度弹窗实时显示整体百分比、当前文件、已传 / 总大小、速度与剩余时间；弹窗宽度 360px 且限制在视口内，切文件时不跳动
- 上传文件夹 / 多文件时，掌机下屏 HUD 只在整批全部成功传完后才弹出「传输完成」

## 掌机菜单

装好 Ports 入口（或从 Store 安装）后，**Ports → BananaFileManager**（Store 版为磁贴）打开全屏 SDL2 菜单：

- 每次打开菜单都会**自动开启服务**（未运行先自动拉起），**A 键**启动 / 停止服务，**Y 键**开关主机端防休眠，**B 键**退出
- **双屏（RG DS / RG DS Plus）**：上屏显示服务状态、全部 IP 地址、扫码直达二维码、按键提示，右上角显示掌机电量（百分比 + 电池图标，充电时电池内叠金色闪电并变绿，充满变绿，≤15% 变红）；下屏是触摸 **HUD** —— 空闲显示时钟，上传或机内复制 / 移动时实时显示操作类型、文件名、百分比、进度条、大小、速度、剩余时间、第几项，触摸即可暂停 / 继续 / 取消（取消点两下确认）
- 防休眠与网页版一致：开启时弹窗提醒，10 分钟无操作或无传输自动关闭（传输中续期），服务停止 / 退出菜单时释放；开启期间由 `awake.py` 暂存 `game.pid` 并把 `/run/banana/transfer.pid` 指向服务进程，合盖也不再断连
- 中文界面品牌为「香蕉全能管理器」，下屏署名为「Power by acggxx」；界面语言跟随系统语言（找不到中文字体时自动英文）

## 截图

| 文件列表（多选后出现批量操作条） | 深色主题 |
|---|---|
| ![文件列表](docs/screenshots/zh-desktop.png) | ![深色主题](docs/screenshots/zh-dark.png) |
| **目录浏览（面包屑）** | **窄窗口卡片布局** |
| ![目录浏览](docs/screenshots/zh-folders.png) | ![卡片布局](docs/screenshots/zh-mobile.png) |

截图均来自 RG DS Plus 上的真实界面，排序、主题与语言记在浏览器里。英文界面截图见下方 English 部分。

## 安装

**方式一：一键脚本（推荐）**

```sh
tar xzf BananaFileManager-<版本>.tar.gz -C /data
sh /data/BananaFileManager/install.sh
```

脚本会装到 `/data/BananaFileManager`，装好 Ports 入口和图标，启动服务并打印访问地址；没有 Ports 目录的环境会自动跳过菜单部分，网页功能不受影响。

**方式二：手动运行**

```sh
sh start.sh       # 后台守护启动（脱离启动器进程组）
sh stop.sh        # 停止
python3 BananaFileManager.py   # 或前台直接运行
```

**方式三：直接放根目录包**

```sh
python3 tools/make-local-package.py 2.8
```

解压出来是一个 `BananaFileManager/` 文件夹（含 `libs/`、`fonts/`、证书、Ports 入口），整个丢到 `/data` 下即可 `sh start.sh`，无需安装。

**方式四：Store 包**

```sh
python3 tools/make-store-package.py 2.8
```

输出 `dist/BananaFileManager-2.8-aarch64.zip`：服务器 + `library.py` + `awake.py` + `menu.py`（内置 PySDL2 与字体）+ `launch.sh` / `start.sh` / `stop.sh` + `VERSION` + 256 px 图标，并随包附带自签证书（`cert/`）。首次启动会把证书复制到 `data/cert`，掌机没有 `openssl` 也能直接使用 HTTPS（8443）；读不到证书时只监听 8080，菜单与启停脚本仍能正确识别服务状态。

## 使用

打开页面就是文件列表，没有登录页。可以试 `banana.local`（取决于电脑的 mDNS 支持）。

- **上传 / 下载**：⬆ 上传文件 / 📁 上传文件夹 / 拖拽；点文件名或「⬇ 下载」，文件夹自动打包成 ZIP64
- **断点续传**：下次打开会列出未完成任务，重选同名文件从断点继续
- **重名**：弹窗选择替换 / 并存 / 跳过
- **复制 / 移动**：每行「复制」「移动」→ 打开目标文件夹 →「📋 粘贴」
- **语言**：右上角 🌐 切换中文 / English，立即生效并记在浏览器里
- **停止**：`sh /data/BananaFileManager/stop.sh`
- **服务版本**：HTTP 响应头 `Server: BananaFileManager/2.8`

## 安全

- 默认**没有密码**，只适合局域网使用，不要把 8080 / 8443 暴露到公网
- 需要认证：在 `BananaFileManager.py` 顶部填写 `USER` / `PASSWORD` 后重启（Cookie 与 Basic Auth 均支持）
- `cert/` 内的自签私钥随仓库与安装包公开，只用于避免顺手嗅探；介意可自行重新生成一对证书
- `https://` 首次会提示「证书不安全」，点「高级 → 继续访问」即可；浏览器不会上传数据到任何第三方，服务只与本机浏览器通信

## 速度与性能实测

掌机的 Wi-Fi 芯片（rtl8821cs）挂在 SDIO 总线上，瓶颈在链路而不在软件：

| 项目 | 实测 |
|---|---|
| TF 卡写入 | 33 MB/s（不是瓶颈） |
| 2.4 GHz Wi-Fi 上传 / 下载 | 4.7 / 4.8 MB/s |
| 5 GHz Wi-Fi 上传 | 5.6–6.0 MB/s |
| 纯 TCP（无 HTTP / TLS / 写盘） | 4.7 MB/s（说明链路已跑满） |
| 3 条并发连接 | 4.9 MB/s（加并发无收益） |

能做的提速只有**连 5 GHz**（约 +25–80%）：在 Settings → Network 里选带 `-5G` 后缀的 SSID，或往 `/data/banana/wifi.conf` 追加 `network={ssid="你的5G" psk="密码" priority=7}`。

## 目录结构

```
BananaFileManager/          中英双语整包（界面、脚本、文档随系统语言切换）
  BananaFileManager.py      服务器（标准库 HTTP + TLS + 文件管理）
  library.py                游戏管理（平台识别、封面匹配、封面墙页面）
  menu.py                   掌机 SDL2 菜单
  install.sh                一键安装
  start.sh / stop.sh        启停守护进程
  ports/                    Ports 入口与图标
  images/                   Ports 图标 / 256 px 图标
  cert/                     自签证书与私钥
  fonts/  libs/             字体与随包 PySDL2
  README.md                 包内完整手册（中英分区）
  README-FIRST.txt          首次安装速览
store/                      Store 包的启动脚本与说明
tools/make-local-package.py  打「直接放根目录」整包 zip
tools/make-store-package.py  打 Store 包 zip
docs/screenshots/           中英文界面截图
```

## 更新记录

- **2.8** — 修复防休眠按钮只在文件管理页显示：游戏管理页头也加上「☕ 防休眠」按钮（中英文界面同步），与文件管理页共享开关状态、主机端防休眠（合盖不断连）与 10 分钟无操作自动关

- **2.7** — 修复开启防休眠后合盖仍断连：新增主机端防休眠模块 `awake.py`，开启防休眠时暂存本应用的 `/run/banana/game.pid` 并把 `/run/banana/transfer.pid` 指向运行中的服务进程，bananad 不再在合盖时休眠 / 暂停服务；关闭、到期或退出时自动还原；网页防休眠同时通知服务端保活（`/api/awake`，10 分钟无操作 / 传输自动关），`https://` 下仍叠加浏览器 Wake Lock，掌机 Y 键与网页开关共用同一套保护
- **2.6** — 新增「游戏管理」：页头「📁 文件管理 / 🎮 游戏管理」两个标签；22 平台识别（新增 Nintendo 3DS 与 PlayStation 2）及天马 / ES-DE / SaveDeck 封面匹配与刮削；「本地 ROM 对比 / 掌机已有 ROM」两种模式；选 ROM 文件夹自动扫描封面、多文件夹累加、子文件夹勾选弹窗、拖入多个文件夹；平台筛选、可点击的汇总徽章、列表 / 封面墙、封面大小（默认封面形状 / 正方形 / 长方形）、手动封面、失败重试、同名冲突提示、仅删封面或删 ROM 与封面、清除 ROM 传输列表；传输中切换标签 / 换卡 / 切语言二次确认并清理断点；中文品牌改名「香蕉全能管理器」，掌机下屏署名「Power by acggxx」；修复 HTTPS 证书丢失问题，证书随商店包附带并在首次启动时自动恢复
- **2.5.1** — 按 BananaOS I1 规范重做像素图标（蓝色文件夹 + 金黄 `BFM` 点阵字，透明背景）；掌机上屏标题栏右侧显示版本号
- **2.5** — 掌机上屏右上角显示电量（百分比 + 电池图标，充电变绿、低电变红）；打开菜单自动开启服务；机内复制 / 移动支持暂停 / 继续 / 取消、切目录保留浮窗、刷新自动接续、速度与剩余时间；掌机下屏 HUD 实时显示机内复制 / 移动进度；卡1 / 卡2 切换保留当前相对目录；一键备份配置 / 一键导入配置（选择导入 / 全部导入）；上传进度弹窗加宽并固定高度，上传文件夹 / 多文件整批成功才提示完成；网页与掌机 HUD 双向响应提速（心跳 200ms、浮窗 250ms）；整批百分比按总大小计算
- **2.4** — 机内复制 / 移动与右下角进度浮窗；重名处理支持跳过 / 并存 / 替换，`/cp`、`/mv` 新增 `mode=keep|replace|skip`
- **2.3** — RG DS / RG DS Plus 双屏菜单：上屏状态 / 地址 / 二维码 / 按键，下屏触摸 HUD（空闲时钟、上传进度、暂停 / 继续 / 取消）；防休眠对齐网页版；Store 版附带掌机菜单
- **2.2** — 中英文合并成一个包，界面默认跟随系统语言、网页 🌐 随时切换；掌机菜单加入二维码与 Y 键防休眠；网页新增「🎮 智能传游戏」
- **2.1.1** — 排序（名称 / 大小 / 修改时间）与多选批量（ZIP / 复制 / 移动 / 删除）
- **2.1** — 触屏界面：窄于 760 px 切换卡片列表、底部固定操作条
- **2.0** — 文件名递归搜索（8 秒 / 20 万项预算、最多 400 条、不含 `.part`）
- **1.9** — 暂停 / 继续合并为一个键，新增「取消上传」（点两下确认）
- **1.8** — 一步续传；深色主题
- **1.7** — 多任务上传队列；机内复制 / 移动 / 粘贴；网页端防休眠
- **1.6** — 4 MB 分片断点续传；随包附带 PySDL2 与字体
- **1.3** — 分片上传
- **1.0** — 第一版：浏览 / 下载 / 上传 / 重命名 / 删除

更早的细节与包内使用说明见 [BananaFileManager/README.md](BananaFileManager/README.md)。

## 授权

MIT，见 [LICENSE](LICENSE)。

---

**Thanks to Xiangxiang Mengnan for providing the ROM manager source code!**

---

# BananaFileManager

<a id="english"></a>

**English** | [简体中文](#zh)

A browser-based file server and game manager for retro handhelds. On the same Wi-Fi, any phone or computer browser can browse, upload, download and organize the files on the device. The built-in **Game Manager** recognizes ROMs for 22 platforms, matches covers by name and fills the missing art on the card from local media libraries (Tianma / ES-DE / SaveDeck). Plain Python 3 standard library, one file, zero dependencies. Runs on BananaOS (Anbernic RG DS / RG DS Plus, RK3568) and any Linux with `python3`.

```
http://<handheld-ip>:8080/     plain HTTP, no certificate prompt, faster (recommended)
https://<handheld-ip>:8443/    self-signed TLS, first time: Advanced → Proceed
```

## Highlights

- **Two storage cards**: card 1 `/data` and card 2 `/run/sd2` (shown when inserted), switch freely at the top while keeping the current folder
- **File management**: browse / download / multi-select upload / upload folder / drag and drop / create / rename / delete / recursive search / sort / batch ZIP, copy, move, delete / streamed ZIP64 folder download / on-device copy, move and paste
- **Game Manager**: ROM recognition and cover scraping for 22 platforms, local-ROM compare and on-card ROM modes, multi-folder picking, subfolder picker dialog, drag in several folders, manual covers, list and cover-wall views, cover size switch
- **Transfers**: multi-task upload queue, 4 MB chunked resume, pause / resume / cancel (from the web page and the handheld bottom screen), duplicate-name prompts, leave-page confirmation while transferring
- **Backup and restore**: one-click backup / restore of roms, cheats, shaders, saves and related folders per card; restore offers "Selective" and "All" modes
- **Handheld menu**: full-screen SDL2 menu, dual-screen layout, QR code, battery level, auto-start server, live transfer HUD on the bottom screen, host-side sleep guard
- **Interface**: Chinese and English (system language by default, 🌐 flips at any time), dark theme, card layout on narrow screens

## Game Manager (2.6)

Switch between the **📁 Files** and **🎮 Game Manager** tabs in the page header. Game Manager does platform detection, cover matching and uploads in the desktop browser; the handheld bottom-screen HUD shows progress as usual and supports pause / resume / cancel.

### Platform recognition and cover matching

- **22 platforms**: NES, SNES, GB, GBC, GBA, NDS, N64, **Nintendo 3DS** (`.3ds/.cci/.cxi/.app/.cia/.3dsx`), Mega Drive, PS1, **PlayStation 2** (`.iso/.chd/.cso/.bin/.cue/.m3u`), PSP, PICO-8, Commodore 64, ZX Spectrum, Arcade (FBNEO), Neo Geo, CPS-1 / CPS-2 / CPS-3, Game & Watch, Ports
- **Platform folder aliases**: `GBA hack` / `GBA vib` → gba, `famicom`, `FC官方` / `FC非官方` / `FC hack` → nes, `sfc` / `SFC hack` → snes, `MD` / `MD hack` → megadrive, `pico8` → pico-8, `PS1`, `PCSX2`, `3DS`, `N3DS` and more; unsupported folders such as `NGC`, `WII` and `DC` are skipped instead of being misclassified by extension
- **Three media sources**:
  - Tianma: `boxfront`, `logo` and `cover` under `media/<game>/`
  - ES-DE: `covers` / `marquees` under `downloaded_media/`, including nested folders
  - SaveDeck: `<platform>/savedeck.toml` plus `<platform>/media/<game>/cover.png|jpg`; reads `name`, `file` and `cover`, and falls back to `x_pegasus_assets_box_front` / `x_pegasus_assets_logo` when `cover` is missing
- **Matching rules**: PNG > JPG > WEBP priority; `cover.png`, `cover.jpg` and `cover.webp` are all recognized; five-level name matching (exact → strip brackets → prefix variants → fuzzy ≥ 0.80 → none); covers shared by several versions, `name` differing from the file name, `Title · Disc` multi-disc entries and ROMs with `(Disc N)` all match; WebP covers are converted to PNG in the browser before upload
- **Only missing items are uploaded**: games that already have a cover are skipped; a manual cover takes priority; uploads go to the matching `media/box` and `media/label` locations on the card

### Two working modes

- **Local ROM compare**: pick the ROM folder and the cover media folder on your computer; the page detects platforms locally, matches names against the ROMs under `/roms` on the handheld and lists the missing art for each game, uploading only what is missing through the existing upload queue. Supports search, platform filter, list / cover-wall views, multi-select / invert / tick filtered; up to 300 rows are shown (narrow down with search or filters)
- **On-card ROMs**: without picking a local folder it lists every ROM under `roms/` on the card (including subfolders, real file names and sizes) with search, has-cover / missing-cover filters, list / cover-wall views, cover thumbnails, multi-select / invert. Clicking **🖼 Match covers** opens a cover media folder picker right away when no local media is selected, and uploads covers / logos only — never touches the ROMs

### Picking local folders

The browser's folder dialog only lets you pick one directory at a time, so three methods are provided:

1. **Accumulate across picks**: click "Pick ROM folder" repeatedly to add several folders; picked folders appear as removable chips
2. **Subfolder picker dialog**: picking a parent folder that holds several platform subfolders (for example a whole `Roms` folder) opens a dialog listing each subfolder with its ROM count — tick, select all, select none or invert — and only the ticked ones are scanned
3. **Drag and drop**: box-select or Ctrl-select several folders in Explorer and drop them onto the card to add them all at once (subfolders are read recursively)

Picking a ROM folder automatically scans cover media inside it (Tianma `media/`, ES-DE `downloaded_media/`, SaveDeck `savedeck.toml`) and matches immediately; a `media` folder can also be picked directly (its `<game>/cover.png|jpg` files are recognized without `savedeck.toml`); a manually picked media folder takes priority

### Cover browsing and management

- **List / cover wall**: one-click toggle, remembers the last preference
- **Cover size**: "Default shape" (original aspect ratio), "Square" and "Rectangle" (3:4 portrait)
- **Platform filter**: a chip list with per-platform counts sits under the search bar — click to filter, click again to clear
- **Clickable summary chips**: Total / Needs transfer / Missing ROM / Missing cover / Complete / No cover matched filter the list when clicked
- **Manual cover**: the 🖼 button on each row or card assigns a manual cover (PNG / JPG / WebP, converted to PNG in the browser), tagged "manual cover", with ✕ to clear
- **Retry failed**: failed items stay listed; "🔁 Retry failed" re-uploads only the failed files and never repeats the ones that already succeeded
- **Duplicate names**: a clickable "Duplicate names" summary chip lists the full source paths; a confirmation appears before transfer, and duplicate targets are uploaded once instead of overwriting each other
- **Delete selected**: tick games and click "🗑 Delete selected" — the dialog shows deletable counts and offers "Covers only" or "ROM + covers"; only real files under `roms/` are touched and the view refreshes
- **Clear list**: in local mode "🗑 Clear ROM list" clears only the picked folders and the local list, never files on your computer

## File management

- **Upload**: "⬆ Upload files" (multi-select), "📁 Upload folder" (the whole tree recreated in place), or drag files and folders straight onto the page
- **Smart ROM**: pick a pile of ROMs with "🎮 Smart ROM" and each lands in `roms/<system>/` by extension (gba / nds / gbc / gb / nes / snes / psx / psp / n64 / megadrive / c64 …, unknown files go to `roms/`; folders are created on demand)
- **Upload queue**: keep adding files while one uploads, the next starts automatically; one Pause / Resume button and one Cancel upload button (tap twice to confirm) for the whole queue
- **Resume**: 4 MB chunks written to `xxx.part`; pausing, losing Wi-Fi or closing the page keeps the offsets — the next visit lists unfinished tasks, and re-picking the same file continues from the exact byte
- **Name conflicts**: Replace / Keep both (`name (1).nds`) / Skip, with "use this choice for all remaining conflicts"; names differing only in letter case count as the same file (`GBA` and `gba` are one folder / file); the target folder and file names are read on demand so large folders do not cause a wait
- **On-device copy / move / paste**: click Copy or Move on a row, open the target folder, click "📋 Paste"; same-card operations are instant, cross-card falls back to copy + delete; when the target already has the same name it asks Skip existing / Keep both (auto-rename) / Replace (folders merge); after a copy you can paste repeatedly, after a move the clipboard clears
- **Progress popup**: item N of M, current file name ("folder/file" inside folders), processed size, speed, ETA, file count in the folder; the popup adapts its width and wraps long names and target paths; you can keep browsing other folders while it runs, and a page refresh reattaches the progress; pause / resume / cancel work from the popup (cancel cleans up partial output and keeps the source)
- **Search**: "🔍 Search file names…" searches recursively under the current folder, or tick "Whole card" to start from the top; hits are highlighted and sorted exact → prefix → contains, each row shows its folder and offers Open / Show folder / Download / Copy / Move; names only, up to 400 hits, `.part` files excluded
- **Sort**: click the Name / Size / Modified headers or use the box next to the search field; folders always come first and the choice is remembered
- **Multi-select batch**: tick rows (or the header box) to download as one ZIP, copy, move or delete in one go
- **Folder download**: clicking "⬇ Download" on a folder streams a ZIP64 archive to the browser without using temporary space on the card, works past 4 GB
- **One-click backup / restore**: packs roms (per system), cheats, shaders, store and save-related folders (saves, states, nds-saves, save-backups, save-vault, …) of a chosen card into a zip; on restore, "Selective" reads the zip in the browser first and lets you tick groups / items before uploading, while "All" does not read the zip at all and uploads it whole to extract everything
- **Sleep guard**: "☕ Sleep guard" in the top-right keeps the handheld awake too (the server writes `/run/banana/transfer.pid`, so closing the lid stays connected) and uses Wake Lock under `https://` to keep this device from sleeping or locking, turning off after 10 minutes without activity or transfers; **Y** in the handheld menu toggles the host-side guard
- **Dark theme**: "🌙 Dark / ☀️ Light" toggle, remembered
- **Phone / touch UI**: below 760 px the list turns into cards with larger buttons and a fixed bottom action bar
- **Language**: 🌐 in the top-right switches Chinese / English for the current browser; defaults to the system language (`language=` in `/data/banana/settings.conf`, then `$LANG`); `BFM_LANG=zh|en` forces one

## Transfer protection

- Clicking the **📁 Files / 🎮 Game Manager** tabs, switching cards, changing the language or entering Game Manager during an active transfer asks first (stay and keep uploading / interrupt and leave) instead of silently killing the upload
- Leaving aborts the current request and cleans up `.part` chunks; reloading or closing the page also warns
- The upload popup shows overall percentage, current file, uploaded / total size, speed and ETA in real time; it is 360px wide, clamped to the viewport, and does not jump between files
- During folder / multi-file uploads the handheld bottom-screen HUD shows "Transfer complete" only after the whole batch succeeds

## Handheld menu

After installing the Ports entry (or installing from the Store), **Ports → BananaFileManager** (or the Store tile) opens the full-screen SDL2 menu:

- **The server starts automatically every time the menu opens** (started first if it was off); **A** starts / stops the server, **Y** toggles the host-side sleep guard, **B** exits
- **Dual screen (RG DS / RG DS Plus)**: the top screen shows the server state, every IP address, a scannable QR code, key hints and the battery level in the top-right corner (percent + battery icon; while charging a gold bolt sits inside the icon and it turns green, full is green, ≤15% is red); the bottom touch screen is a **HUD** — a clock while idle, and during uploads or on-device copy / move it shows the operation, file name, percent, progress bar, size, speed, ETA and item number, with touch buttons to pause / resume / cancel (cancel needs a two-tap confirm)
- The sleep guard matches the web page: a popup when enabled, auto-off after 10 minutes without activity or transfers (transfers keep it alive), released when the server stops or the menu exits; while active, `awake.py` stashes `game.pid` and points `/run/banana/transfer.pid` at the server process so closing the lid no longer disconnects
- The Chinese UI uses a localized brand name (Banana All-in-One Manager) and shows the credit "Power by acggxx" on the bottom screen; the menu follows the system language and falls back to English when no CJK font is found

## Screenshots

| File list (batch bar after ticking rows) | Dark theme |
|---|---|
| ![File list](docs/screenshots/en-desktop.png) | ![Dark theme](docs/screenshots/en-dark.png) |
| **Folder navigation (breadcrumb)** | **Card layout on a narrow window** |
| ![Folder navigation](docs/screenshots/en-folders.png) | ![Card layout](docs/screenshots/en-mobile.png) |

Captured from the real UI on an RG DS Plus; sort order, theme and language are remembered per browser. Chinese screenshots are in the Chinese section above.

## Install

**Option 1: one-shot script (recommended)**

```sh
tar xzf BananaFileManager-<version>.tar.gz -C /data
sh /data/BananaFileManager/install.sh
```

The script installs to `/data/BananaFileManager`, adds the Ports entry and icon, starts the server and prints the URLs. Machines without a Ports folder skip the menu part and keep the web UI.

**Option 2: run manually**

```sh
sh start.sh       # start the daemon in the background (detached from the launcher's process group)
sh stop.sh        # stop it
python3 BananaFileManager.py   # or run in the foreground
```

**Option 3: drop-in folder package**

```sh
python3 tools/make-local-package.py 2.8
```

Unzip it, put the `BananaFileManager/` folder (with `libs/`, `fonts/`, the certificate and the Ports entry) under `/data` and run `sh start.sh`. Nothing to install.

**Option 4: Store package**

```sh
python3 tools/make-store-package.py 2.8
```

Outputs `dist/BananaFileManager-2.8-aarch64.zip`: the server, `library.py`, `awake.py`, `menu.py` (bundled PySDL2 and font), `launch.sh` / `start.sh` / `stop.sh`, `VERSION`, the 256 px icon, and the bundled self-signed certificate under `cert/`. On first start the certificate is copied to `data/cert`, so HTTPS (8443) works even on devices without `openssl`; without a certificate only 8080 is served, and the menu and start/stop scripts still detect the server state correctly.

## Use

Open the page and you get the file list — there is no login page. You can also try `banana.local` (depends on mDNS support on your computer).

- **Upload / download**: ⬆ Upload files / 📁 Upload folder / drag and drop; click a file name or "⬇ Download", folders are zipped on the fly as ZIP64
- **Resume**: the next visit lists unfinished tasks; re-pick the same file to continue from the exact byte
- **Conflicts**: Replace / Keep both / Skip in the dialog
- **Copy / move**: Copy or Move on a row → open the target folder → "📋 Paste"
- **Language**: 🌐 in the top-right switches Chinese / English instantly and is remembered in the browser
- **Stop**: `sh /data/BananaFileManager/stop.sh`
- **Server version**: HTTP header `Server: BananaFileManager/2.8`

## Security

- **No password by default** — LAN use only, never expose ports 8080 / 8443 to the internet
- To require a login, set `USER` and `PASSWORD` at the top of `BananaFileManager.py` and restart (Cookie and Basic Auth are both supported)
- The self-signed private key in `cert/` ships with the repository and packages; it only guards against casual sniffing — regenerate a pair if you care
- `https://` shows a certificate warning once; click "Advanced → Proceed". The page sends no data to any third party — the server only talks to the browser that opened it

## Measured throughput

The Wi-Fi chip (rtl8821cs) sits on the SDIO bus, so the ceiling is the link, not the software:

| | Measured |
|---|---|
| TF card write | 33 MB/s (not the bottleneck) |
| 2.4 GHz Wi-Fi upload / download | 4.7 / 4.8 MB/s |
| 5 GHz Wi-Fi upload | 5.6–6.0 MB/s |
| Raw TCP (no HTTP / TLS / disk) | 4.7 MB/s (the link is saturated) |
| 3 parallel connections | 4.9 MB/s (no gain from concurrency) |

The only real speed-up is **joining the 5 GHz SSID** (~+25–80%): pick the SSID ending with `-5G` in Settings → Network, or append `network={ssid="your-5G" psk="password" priority=7}` to `/data/banana/wifi.conf`.

## Layout

```
BananaFileManager/          one bilingual package (UI, scripts and docs follow the system language)
  BananaFileManager.py      server (stdlib HTTP + TLS + file manager)
  library.py                game manager (platform detection, cover matching, cover-wall page)
  menu.py                   on-device SDL2 menu
  install.sh                one-shot installer
  start.sh / stop.sh        start and stop the daemon
  ports/                    Ports entry and icon
  images/                   Ports icon / 256 px icon
  cert/                     self-signed certificate and key
  fonts/  libs/             bundled font and PySDL2
  README.md                 full manual inside the package (Chinese and English sections)
  README-FIRST.txt          quick start for first install
store/                      Store package launch script and readme
tools/make-local-package.py  builds the drop-in zip
tools/make-store-package.py  builds the Store zip
docs/screenshots/           Chinese and English UI screenshots
```

## Changelog

- **2.8** — fixes the sleep guard button only appearing on the Files page: the Game Manager header now has the ☕ Sleep guard button too (Chinese and English UI), sharing its on/off state, the host-side guard (stays connected with the lid shut) and the 10-minute idle auto-off with the Files page

- **2.7** — fixes disconnects when the lid is closed with the sleep guard on: a new host-side guard module `awake.py` stashes this app's `/run/banana/game.pid` and points `/run/banana/transfer.pid` at the live server process, so bananad no longer sleeps / SIGSTOPs the server on lid close; everything is restored on release, expiry or exit. The web sleep guard now also heartbeats the server (`/api/awake`, auto-off after 10 minutes without uploads or file activity) and still layers browser Wake Lock on `https://`; the handheld Y key and the web button share the same guard
- **2.6** — adds the **Game Manager**: **📁 Files** and **🎮 Game Manager** tabs in the header; 22-platform recognition (adds Nintendo 3DS and PlayStation 2) and Tianma / ES-DE / SaveDeck cover matching and scraping; "local ROM compare" and "on-card ROMs" modes; auto-scan of covers when picking a ROM folder; multi-folder accumulation, subfolder picker dialog and dragging in several folders; platform filter, clickable summary chips, list / cover-wall views, cover size (Default shape / Square / Rectangle), manual covers, retry failed, duplicate-name warnings, delete covers only or ROM + covers, clear ROM list; leave-page confirmation that cleans up chunks when switching tabs / cards / language mid-transfer; localized Chinese brand name and the "Power by acggxx" bottom-screen credit; fixes HTTPS certificate loss — the certificate ships in the Store package and is restored automatically on first start
- **2.5.1** — rebuilt the pixel icon to the BananaOS I1 spec (blue folder with gold `BFM` pixel lettering, transparent background); version number shown on the top-screen title bar
- **2.5** — battery level in the top-right of the handheld top screen (percent + battery icon, green while charging, red when low); server auto-starts when the menu opens; on-device copy / move supports pause / resume / cancel, keeps the popup across folders and reattaches after refresh, adds speed and ETA; handheld bottom HUD shows live on-device copy / move progress; switching Card 1 / Card 2 keeps the current relative folder; one-click backup / restore (Selective / All); wider upload popup with fixed height, "Transfer complete" only after the whole folder / batch succeeds; faster web ↔ handheld HUD sync (200 ms heartbeats, 250 ms popup polling); batch percentage computed from the total size
- **2.4** — on-device copy / move with a bottom-right progress popup; conflict handling asks Skip / Keep both / Replace; `/cp` and `/mv` accept `mode=keep|replace|skip`
- **2.3** — dual-screen menu for RG DS / RG DS Plus: status, addresses, QR code and buttons on top, touch HUD on the bottom (idle clock, upload progress, pause / resume / cancel); sleep guard matching the web page; the Store package ships the handheld menu
- **2.2** — Chinese and English merged into one package, UI follows the system language with a 🌐 switch; QR code and Y sleep guard in the handheld menu; "🎮 Smart ROM" in the web page
- **2.1.1** — sort by name / size / modified and multi-select batch (ZIP / copy / move / delete)
- **2.1** — touch UI: card list below 760 px with a fixed bottom action bar
- **2.0** — recursive file-name search (8 s / 200k entry budget, up to 400 hits, `.part` excluded)
- **1.9** — pause and resume merged into one button, added Cancel upload (two-tap confirm)
- **1.8** — one-step resume; dark theme
- **1.7** — upload queue; on-device copy / move / paste; web sleep guard
- **1.6** — 4 MB chunked resume; bundled PySDL2 and fonts
- **1.3** — chunked upload
- **1.0** — first version: browse / download / upload / rename / delete

For earlier details and the in-package manual, see [BananaFileManager/README.md](BananaFileManager/README.md).

## License

MIT — see [LICENSE](LICENSE).
