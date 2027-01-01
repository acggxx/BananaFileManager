**感谢香香猛男提供的ROM管理器源码！**

---

# BananaFileManager · 香蕉全能管理器

<a id="zh"></a>

**简体中文** ｜ [English](#english)

给掌机用的浏览器文件管理器与游戏管理台。同一个 Wi-Fi（或 USB 有线直连）下，电脑或手机的浏览器打开就能浏览、上传、下载、整理掌机里的文件；内置「游戏管理」（识别 59 个平台的 ROM 并匹配/刮削封面）、「商店管理」（直连上游 BananaLinux 仓库，不走镜像）、以及集成在游戏管理页内的自动刮削功能。文件服务后端基于纯 Python 3 标准库，跑在 BananaOS（Anbernic RG DS / RG DS Plus，RK3568）上；随包自带 SDL2 菜单运行库、字体与 USB 有线 RNDIS 模块，不修改系统目录或内核镜像。

**3.12 版本**让 USB 有线直连完整支持 BananaOS 0.8.3（内核 `7.2.15-banana`）：0.8.3 官方固件关闭了 `USB_CONFIGFS` 导致旧版 7.2.7 模块无法加载，本版在包内新增针对 `7.2.15-banana` 交叉编译的 RNDIS 三件套模块，并按 `uname -r` 自动选用匹配的内核模块目录，网页与下屏开关同时生效，同时保持对 0.8.1 的兼容；全程只 insmod 包内模块到运行内存，绝不改系统目录或内核镜像。3.11 的机内刮削（`banana-scrape`）别名目录合并与所选范围精确刮削、`Imgs` 扁平封面识别、59 平台与 199 别名能力全部保留。

```
http://<掌机IP>:8080/      Wi-Fi 明文 HTTP，无证书提示，速度更快（推荐）
http://10.7.0.1:8080/     USB 有线直连地址（开启 USB 后电脑免驱网卡直连，延迟更低）
https://<掌机IP>:8443/    自签 TLS，首次点「高级 → 继续访问」
```

## 特性一览

- **双存储卡**：卡1 `/data`、卡2 `/run/sd2`（插卡才显示），顶层随意切换并保留当前目录
- **文件管理**：浏览 / 下载 / 多选上传 / 上传文件夹 / 拖拽上传 / 新建 / 重命名 / 删除 / 递归搜索 / 排序 / 多选批量（ZIP、复制、移动、删除）/ 整目录流式 ZIP64 下载 / 机内复制移动粘贴
- **游戏管理**：22 平台 ROM 识别与封面刮削、本地 ROM 对比与「掌机已有 ROM」两种模式、多文件夹选择、子文件夹勾选弹窗、拖入多文件夹、手动封面、列表 / 封面墙、封面大小切换
- **传输**：多任务上传队列、8 MB 分片断点续传 + 文件句柄复用、暂停 / 继续 / 取消（网页与掌机下屏都能控制）、分卡自学习甜点位自适应控速、重名询问、传输中离页二次确认
- **USB 有线直连**：包内自包含 RNDIS 网卡与 DHCP（仅运行时内存加载，不改 `/lib` / 内核镜像），`10.7.0.1` 一键连接，自动拉起 SSH（22 端口）并支持一键复制，关 USB 自动跳回 Wi-Fi
- **商店 / 主题 / 刮削**：上游 BananaLinux 目录与 Release 直连下载（无镜像）、主题在线安装与本地导入、游戏管理内置自动刮削
- **备份还原**：「一键备份配置 / 一键导入配置」，按卡打包 roms、金手指、着色器、存档等目录；导入支持「选择导入 / 全部导入」
- **掌机菜单**：SDL2 全屏菜单，双屏显示、二维码、电量、自动开服务、下屏实时传输 HUD、主机端防休眠
- **界面**：中英双语（跟系统语言，网页 🌐 可随时切换）、深色主题、窄屏卡片布局

## USB 有线直连与自适应控速（3.6）

- **自包含 RNDIS 网卡（`usb_net/`）**：包内自带 `libcomposite.ko`、`u_ether.ko`、`usb_f_rndis.ko` 内核模块与轻量 DHCP 脚本。所有模块只在开启时加载到内存（`insmod` + configfs），关闭时卸载，**绝不写入 `/lib`、`/usr/lib` 或修改内核镜像与设备树**，未装任何兼容层的其他 BananaOS 玩家拿到包即可直接用。
- **多内核自动适配（兼容 BananaOS 0.8.3 与 0.8.1）**：`usb_net/ko/` 同时内置 `7.2.7-banana` 与 `7.2.15-banana`（0.8.3）两套 RNDIS 模块；`usb_net.sh` 启动时按 `uname -r` 自动优先选择 `ko/<内核版本>/` 目录、找不到时回退默认目录，0.8.3 下报 `insmod u_ether failed` 的问题彻底修复。
- **开关方式**：网页顶部 USB 横幅按钮、掌机下屏菜单触摸按钮，或掌机手柄 / 键盘 **X 键**均可切换 USB 有线开关；横幅实时轮询状态，异常断连或切换失败有明确提示。
- **自动 SSH 与一键复制**：开启 USB 后自动拉起 Dropbear SSH（端口 **22**，运行态启动，不改系统配置）；网页横幅显示 `ssh root@10.7.0.1`、IP 地址与端口号，各带「复制」按钮（兼容 `http://10.7.0.1` 非 HTTPS 环境的 `execCommand` 回退），下屏菜单同步显示 SSH 连接提示。
- **Wi-Fi / USB 自动跳转**：在 Wi-Fi 地址的网页点开启 USB 后自动跳转到 `http://10.7.0.1:8080/`；在 USB 页面关闭 USB 时自动跳回当前 Wi-Fi 地址（`http://<Wi-Fi-IP>:8080/`），避免浏览器卡在打不开的 `10.7.0.1`。
- **与 CFM 有线共存**：BFM 固定用 `8080`（HTTPS `8443`），CFM 用 `8081`（HTTPS `8444`），同一根 USB 线可同时打开两边网页互不影响。
- **甜水位窄死区自适应控速（v7d）**：不写死单一速度上限，每张物理 TF 卡按块设备 `主:次` 号独立调节并记忆参考上限到 `data/adaptive_pace.json`：
  - **窄甜区守水位**：实时采样 `/proc/meminfo` 的 Dirty + Writeback（包含正在回写的页），把缓存水位稳在 **38~65MB 甜区**；窗口均值一旦超过 65MB 立即每 2 秒收 8%，**绝不把脏页攒到约 124MB 的内核硬节流区**（避免卡进入慢速回收段后速度崩到几 MB/s）。
  - **甜点位自动爬升不被限速**：水位低于 38MB 且写入顺畅（无卡顿）时，按 **+8%/2s 比例自动上探甜点位**（最高 128 MiB/s），高性能 TF 卡不会被固定 26 MB/s 之类的写死数值限速。
  - **慢速段不叠加惩罚**：检测到内核已开始硬节流（平均写块耗时 `avg_w` 过高）时主动下调目标并**不再额外叠加 sleep**，缩短慢速回收段的恢复时间；跨文件起步采用安全参考上限，卡体质差异自动适应。
  - **网页「智能调速」开关**：顶栏 `⚡ 智能调速：开/关` 一键切换（中/英文界面同步显示）。关闭即**零限速直通写入**（方便对比裸传速度或高速链路），立即生效、跨标签页同步，并持久化在 `data/up_adapt_enabled.json`。
- **真实 8 秒速度窗口**：下屏掌机 HUD 与网页传输浮窗统一保留最近 8 秒的速度采样（修复了底层只保留 3.2 秒导致两边显示不一致的问题），长文件传输时速度读数平滑且两边一致。

## 游戏管理

页头「📁 文件管理 / 🎮 游戏管理」两个标签切换。游戏管理在电脑浏览器里完成平台识别、封面匹配与上传，掌机下屏照常显示进度，可暂停 / 继续 / 取消。

### 平台识别与封面匹配

- **59 个平台**（对齐 BananaOS 0.8.1 原生 `systems.conf` 并扩充 Rocknix / 整合包平台）：NES（FC）、SNES（SFC）、GB、GBC、GBA、NDS、N64、3DS、Mega Drive（MD）、PS1（PS / PSX）、PS2、PSP、Dreamcast（DC）、Master System（SMS）、Game Gear（GG）、32X、Mega CD、SG-1000、WonderSwan / WSC、NGP / NGPC、Virtual Boy、Pokémon mini（POKE）、PC Engine（PCE）/ PCE-CD、Atari 2600（A2600）/ 5200 / 7800 / 800 / Lynx、C64、VIC-20、ZX Spectrum、DOS、ColecoVision、Intellivision、Vectrex、Odyssey 2、Amstrad CPC、Amiga、Atari ST、MSX、Arcade（MAME / FBNEO / HBMAME / VARCADE / PGM2）、Neo Geo、Neo Geo CD、CPS-1 / 2 / 3、NAOMI、Atomiswave、Game & Watch（GW）、PICO-8、TIC-80、Arduboy、EasyRPG、OpenBOR 等（Ports 不作为 ROM 平台扫描）
- **199 个平台目录 / 压缩包别名**：`GBA hack` → gba，`FC` / `famicom` → nes，`SFC` → snes，`MD` → megadrive，`PS` / `PS1` / `PSX` → psx，`SMS` → mastersystem，`GG` → gamegear，`GW` → gameandwatch，`WS` / `WSC` → wonderswan / wonderswancolor，`PCE` / `PCECD` → pcengine / pcenginecd，`A2600` / `A5200` / `A7800` / `A800` → atari 对应平台，`POKE` → pokemini，`VARCADE` / `HBMAME` / `PGM2` → arcade，`DC` / `DREAMCAST` → dreamcast 等；`PORTS` 不作为 ROM 扫描，`NGC` / `WII` / `PSVITA` 为当前原生不支持平台自动跳过
- **四种素材来源（含扁平封面目录 Imgs）**：
  - 天马：`media/<游戏>/` 下的 `boxfront`（封面）、`logo`（字标）、`cover`
  - ES-DE：`downloaded_media/` 下的 `covers` / `marquees`，支持嵌套目录
  - SaveDeck：`<平台>/savedeck.toml` + `<平台>/media/<游戏>/cover.png|jpg`，解析其中的 `name` / `file` / `cover`；缺失 `cover` 字段时回退 `x_pegasus_assets_box_front` / `x_pegasus_assets_logo`
  - Imgs 扁平同名封面：`<平台>/Imgs/<与 ROM 同名>.png|jpg|jpeg|webp`（如 `SFC/Imgs/游戏名.png`），按精确同名优先匹配封面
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

## 商店管理（上游直连）

- **直连上游仓库**：商店目录与下载**只走** `BananaLinux/BananaLinux`（`Bananalinux/BananaLinux`）GitHub 仓库与 Releases 直连，不使用 `gh-proxy` / `jsDelivr` / `ghfast` 等第三方镜像；内置上游商店目录快照，网络异常时可离线兜底浏览。
- **本地导入**：支持上传本地应用 ZIP 与 Ports ZIP 离线安装，显示实时进度条与「已上传，解压识别中…」状态；多级目录与多级嵌套 ZIP（最多 4 层）自动识别，防路径穿越；Ports 导入到含启动脚本的目录层级即视为 Ports 根，不再误把负载内部脚本拆成多余条目。
- **应用管理**：已装商店应用可隐藏 / 卸载 / 重装，卸载与重装**保留应用的 `data/` 数据目录**；独立 CLI 工作目录，不会污染系统自带商店缓存。

## 主题管理与刮削

- **主题管理**：浏览与下载 BananaOS 主题，在线下载即安装（校验大小与完整性后解压覆盖到主题目录并应用），也支持导入本地主题 ZIP；自带默认主题备份，不喜欢可随时还原。
- **自动刮削（内置于游戏管理页）**：集成于「游戏管理」页右上角「⚡ 自动刮削」，按弹窗勾选平台/游戏执行两个阶段：① 本地素材匹配（卡内 `Imgs` 扁平封面、天马、ES-DE 等，只补缺失封面）→ ② 机内刮削（原生 `banana-scrape` 联网补剩余封面；支持 `SFC`/`PS` 等别名目录合并到原生平台段，只处理所选范围、跳过已有封面、隔离另一张卡、不写标题画面，只把新封面写回各 ROM 真实 `media/box` 并显示实际新增张数）。不单独提供独立素材刮削网页页。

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
python3 tools/make-local-package.py 3.12
```

解压出来是一个 `BananaFileManager/` 文件夹（含 `libs/`、`fonts/`、证书、Ports 入口），整个丢到 `/data` 下即可 `sh start.sh`，无需安装。

**方式四：Store 包**

```sh
python3 tools/make-store-package.py 3.12
```

输出 `dist/BananaFileManager-3.12-aarch64.zip`（外层 `BananaFileManager/` 目录，商店安装至 `/data/store/apps/bananafilemanager/` 并保留 `data/` 升级；直接放根目录版文件名为 `BananaFileManager-3.12-rootdir.zip`）：服务器 + `library.py` + `awake.py` + `menu.py`（内置 PySDL2 与字体）+ `launch.sh` / `start.sh` / `stop.sh` + `VERSION` + 256 px 图标，并随包附带自签证书（`cert/`）。首次启动会把证书复制到 `data/cert`，掌机没有 `openssl` 也能直接使用 HTTPS（8443）；读不到证书时只监听 8080，菜单与启停脚本仍能正确识别服务状态。

## 使用

打开页面就是文件列表，没有登录页。可以试 `banana.local`（取决于电脑的 mDNS 支持）。

- **上传 / 下载**：⬆ 上传文件 / 📁 上传文件夹 / 拖拽；点文件名或「⬇ 下载」，文件夹自动打包成 ZIP64
- **断点续传**：下次打开会列出未完成任务，重选同名文件从断点继续
- **重名**：弹窗选择替换 / 并存 / 跳过
- **复制 / 移动**：每行「复制」「移动」→ 打开目标文件夹 →「📋 粘贴」
- **语言**：右上角 🌐 切换中文 / English，立即生效并记在浏览器里
- **停止**：`sh /data/BananaFileManager/stop.sh`
- **服务版本**：HTTP 响应头 `Server: BananaFileManager/3.12`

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
  BananaFileManager.py      服务器（HTTP + TLS + 文件管理 + 上传自适应控速）
  i18n.py                   中英文词条翻译
  library.py / media*.py    游戏管理（平台识别、封面匹配与内置自动刮削后端）
  store.py / store-catalog/ 商店管理（上游 BananaLinux 直连与离线目录快照）
  themes.py / default-theme/ 主题管理与默认主题备份
  menu.py / awake.py        掌机 SDL2 双屏菜单与主机端防休眠模块
  usb_net/                  自包含 USB RNDIS 内核模块(.ko)、DHCP 脚本与启停脚本
  VERSION                   版本号（3.12）
  install.sh                一键安装（安装到 /data/BananaFileManager 并配置 Ports 入口）
  start.sh / stop.sh        启停守护进程（支持 BFM_DIR 指定运行目录）
  ports/  images/           Ports 入口脚本与图标 / 256 px 图标
  cert/                     自签证书与私钥
  fonts/  libs/             字体与随包 PySDL2 / SDL2 运行库
  README.md                 包内完整手册（中英分区）
  README-FIRST.txt          首次安装速览
store/                      Store 包的启动脚本与说明
tools/make-local-package.py  打「直接放根目录」整包 zip
tools/make-store-package.py  打 Store 包 zip
docs/screenshots/           中英文界面截图
```

## 更新记录

- **3.12** — **USB 有线直连兼容 BananaOS 0.8.3（内核 7.2.15-banana），多内核模块自包含自适应（中英双语同步）**：0.8.3 内核升级至 `7.2.15-banana` 且 OTG 配置关闭 `USB_CONFIGFS`，导致原 `7.2.7-banana` 模块无法 `insmod`（报 `insmod u_ether failed`）。本版新增按官方板级内核配置与补丁编译的 `7.2.15-banana` 专用 `libcomposite.ko` / `u_ether.ko` / `usb_f_rndis.ko`（vermagic 精确匹配），置于 `usb_net/ko/7.2.15-banana/`（0.8.1 的 7.2.7 模块原样保留）；`usb_net.sh` 按 `uname -r` 自动选用对应目录模块，网页 USB 横幅按钮与下屏菜单开关同时兼容 0.8.3 与 0.8.1；`tools/make-store-package.py` 改为自动收录 `ko/` 全部子目录的 `.ko`。仅运行时加载包内模块到内存，不修改 `/lib`、`/usr/lib` 或内核镜像。已在 RG DS Plus 真机 0.8.3 通过 BFM 网页 API 实测：USB 开关两轮完整关开稳定，开启后约 3.7 秒完成、`ping 10.7.0.1` 约 4 秒恢复，`http://10.7.0.1:8080/` 网页返回 200 且 SSH `10.7.0.1:22` 可登录。保留 3.11 机内刮削别名合并与所选范围精确刮削、3.10 Imgs 识别与 59 平台/199 别名等全部能力。
- **3.11** — **机内刮削（banana-scrape）支持别名目录合并与所选范围精确刮削（中英双语同步）**：自动刮削第②阶段更名为「② 机内刮削」（英文 `② On-Device Scrape`），与①本地素材匹配（含 Imgs 扁平封面）先后接力不冲突（①先补本地现成封面，②自动跳过①已补封面）；②仍调用掌机原生 `/usr/bin/banana-scrape` 在线下载封面，但在应用包装层用 `/tmp` 临时符号链接暂存区 + 独立临时 `systems.conf`（`BANANA_SYSTEMS` / `BANANA_ROMS`）把 `SFC`/`snes`、`PS`/`psx`、`FC`/`nes` 等别名目录合并到对应原生平台段，机内工具可直接识别；不再整卡裸跑后再删图：只暂存并处理勾选的平台/游戏，跳过已有封面（不覆盖），`BANANA_SD2` 指向空目录隔离另一张卡，不把标题画面 label 写入卡内，仅将新封面原子写回各 ROM 真实目录 `media/box`，结束自动清理暂存区；完成提示显示「机内刮削新增 N 张」（英文 `On-device scrape added N`）。不修改 `/usr/bin/banana-scrape` 与 `/etc/banana/systems.conf` 等系统文件；同步完整中英双语界面词条与双语手册。保留 3.10 的 Imgs 扁平封面识别、59 平台与 199 别名、3.9 四页顶栏像素级对齐与智能调速零闪变。
- **3.10** — **支持 Imgs 扁平同名封面 + 自动刮削开放全部平台 + 平台表扩至 59 个（199 个别名）**：封面索引新增 `Imgs` 桶，识别 `<平台>/Imgs/<游戏同名>.png|jpg|jpeg|webp`（如 `D:\QQD\SFC\Imgs` 结构，实测 906 个原生 `.smc/.sfc` ROM 100% 精确同名命中封面），扫描 ROM 自动跳过 `Imgs` 目录；自动刮削平台列表与后端不再写死 GB / GBC / GBA / NDS，放开为卡上实际存在的全部支持平台（在线 API 只请求支持的源，不为其他平台扣积分），卡 1 新识别 `megadrive` 118 个游戏、卡 2 识别 `snes` 120 个游戏及 `GBA hack` 合并；平台表由 22 扩充到 **59 个**、目录 / 压缩包别名扩到 **199 个**（完整支持 `PS / SMS / GG / GW / WS / VB / PCE / PCECD / A2600 / HBMAME / VARCADE / POKE / EASYRPG` 与 `SFC.zip` 等压缩包平台名），`DC / DREAMCAST` 移入原生支持；同步中英双语词条并修正 `ports` 启动脚本误当 ROM 扫描的问题。保留 3.9 的四页顶栏像素级对齐与智能调速零闪变、3.8 的独立素材刮削页剥离与密钥保护。
- **3.9** — **四页顶栏像素级对齐修复 + 智能调速切页零闪变**：彻底修复商店管理与主题管理顶栏未与文件管理对齐的问题（清理商店 `.tabs` 上下 14px/10px margin、主题 `.tabs` 下 margin 10px 对顶栏 `nav.tabs` 的样式串扰，此前分别将顶栏撑高至 71px/57px）；子页面标签字号与高度恢复为与文件页桌面端完全一致的 14px / 29px，补齐深色模式下按钮底色（`#1e2731`）、悬停与高亮规则以及激活标签色（`#2f6ac0`），窄屏移动端同样保持吸顶与紧凑布局；桌面端全页预留滚动条槽位（`scrollbar-gutter:stable`），消除因页面有无滚动条差异导致的右侧版本号与按钮组 15px 横向偏移。修复「智能调速」开关在切换页面时先闪「开」再变「关」的问题：首屏 HTML 按钮样式、文字及 JS `AP_ON` 初值直接由服务端真实状态渲染，中英文（含 Smart Pace: Off 英文词条）界面均不再出现状态闪烁。
- **3.8** — **剥离独立「素材刮削」网页页，刮削统一集成在游戏管理页**：刮削能力集中由「🎮 游戏管理」第 3 步右上角「⚡ 自动刮削」提供；删除 `media.py` 中独立素材刮削页的 HTML 模板与页面渲染，旧 `/media` 地址自动 302 跳转至 `/library`；关闭仅独立页使用、会返回卡内绝对路径的接口（`plan` / `sources` / `apply`），只保留游戏管理刮削所需的 `state` / `games` / `scrape` / `stop` 四个接口；API 密钥仅从卡上配置文件读取、不写入代码、不在网页回显。顶栏保持文件管理、游戏管理、商店管理、主题管理四个标签完全统一（版本号、防休眠、智能调速、BananaDeck 弹窗、深色与中英切换均一致可用），全页面空闲去闪烁。
- **3.7** — 新增 **「🖥 BananaDeck」网页副屏面板与内嵌服务**（支持电脑 exe ＞ CFM 8081 / BFM 8080 三源优先规则：电脑运行 1.0.3+ `BananaDeck-PC.exe` 时自动优先切电脑数据并支持网页消息转发推送，未开 exe 时使用本机内嵌服务显示掌机实时状态；支持网页推送 QQ/Discord/自定义消息、主题选中即应用并约 1 秒热换肤）；**修复同时打开 CFM/BFM 网页时的闪烁问题**：USB 状态栏、防休眠按钮与最近推送列表只在内容变化时更新 DOM，后台隐藏标签页暂停轮询并在切回时补刷，减少周期重绘引发的窗口/页面闪动。**子页面顶栏与防闪烁统一**：游戏管理、商店管理、主题管理、素材刮削四个子页面顶栏与文件管理页完全对齐（相同标签导航与高亮、`v3.7 · Power by acggxx` 版本号、防休眠、智能调速、BananaDeck 弹窗、深色切换与中英切换均一致可用）；子页面防休眠与商店任务计时器同步改为仅内容变化时写 DOM，所有页面统一消除空闲闪烁。完整保留 3.6 的窄甜区控速、智能调速开关与 USB 有线直连能力。
- **3.6** — 控速升级为**窄甜区水位控制（38~65MB Dirty+Writeback）**，远离约 124MB 内核脏页硬顶，避免 TF 卡进入慢速回收段后掉到几 MB/s；低水位干净期按 **+8%/2s 比例自动爬升甜点位**（最高 128 MiB/s，高性能卡不被固定上限限速），内核节流时不叠加 sleep；新增顶栏**「智能调速 / Smart Pace」开关**（关闭即零限速直通写入，即时生效并持久化，中英文界面同步）；补偿定时唤醒开销、网页与 HUD 8 秒速度窗口增加左端线性插值；**修复掌机菜单下屏 USB 有线开关触摸点击无响应**（`hud_view` 返回 `clock` 而旧判断写 `idle`），重新进入菜单即生效。
- **3.5** — 新增 **USB 有线直连**（包内自包含 `usb_net/` RNDIS 模块与 DHCP，仅运行期内存加载不改系统目录/内核；开启自动拉起 Dropbear SSH 22 端口，网页横幅一键复制 SSH 地址与端口；Wi-Fi 开启自动跳 `10.7.0.1:8080`、关闭自动跳回 Wi-Fi；支持网页按钮、下屏菜单触摸与手柄 X 键切换，中英文界面同步）；上传升级为**分卡自学习甜点位自适应控速**（每张 TF 卡独立学习并持久化速度上限，好卡最高上探至 64 MiB/s 不被固定 26 限速，慢卡按脏页水位温和回调地板 16 MiB/s，不棘轮锁死）+ 文件句柄复用 + 8 MB 分片；修复下屏 HUD 采样被裁剪到 3.2 秒导致与网页速度不一致的问题，统一为真实 8 秒平滑窗口；商店管理保持上游 BananaLinux 直连无镜像

- **3.0** — 大版本功能对齐 CFM 1.0.26：重构游戏库与封面匹配，新增游戏管理内置自动刮削与商店管理（改为上游 `BananaLinux/BananaLinux` 目录与 Release 直连下载、去除第三方镜像，内置上游目录快照离线兜底；支持本地应用 / Ports ZIP 离线导入与进度条、Ports 目录层级识别优化）；新增主题管理；完善中英文双语与手柄操作，版本号独立从 3.0 起算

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

A browser-based file manager and game manager for retro handhelds. On the same Wi-Fi (or over USB wired direct link), any phone or computer browser can browse, upload, download and organize files on the device. Built-in **Game Manager** (59-platform ROM recognition and cover matching/scraping), **Store Manager** (direct-only connection to the upstream BananaLinux repository, no mirrors), **Theme Manager** and **Asset Scraper**. The file server backend is pure Python 3 standard library running on BananaOS (Anbernic RG DS / RG DS Plus, RK3568); SDL2 menu libraries, fonts and USB RNDIS kernel modules ship inside the package and never touch system directories or the kernel image.

**Version 3.12** brings USB wired direct link support to BananaOS 0.8.3 (kernel `7.2.15-banana`): official 0.8.3 disables `USB_CONFIGFS`, which broke loading the old 7.2.7 modules. This release bundles dedicated `7.2.15-banana` RNDIS modules alongside the 7.2.7 set and auto-selects the matching kernel folder via `uname -r`, so both the web toggle and the bottom-screen menu toggle work out of the box on 0.8.3 and 0.8.1. Modules are only loaded into memory at runtime — system folders and kernel images are never modified. All 3.11 features remain intact, including alias-folder merging and scoped on-device `banana-scrape` scraping, `Imgs` flat covers, 59 systems and 199 aliases.

```
http://<handheld-ip>:8080/     Wi-Fi plain HTTP, no certificate prompt, faster (recommended)
http://10.7.0.1:8080/          USB wired direct link (driver-free PC network card once USB is enabled)
https://<handheld-ip>:8443/    self-signed TLS, first time: Advanced → Proceed
```

## Highlights

- **Two storage cards**: card 1 `/data` and card 2 `/run/sd2` (shown when inserted), switch freely at the top while keeping the current folder
- **File management**: browse / download / multi-select upload / upload folder / drag and drop / create / rename / delete / recursive search / sort / batch ZIP, copy, move, delete / streamed ZIP64 folder download / on-device copy, move and paste
- **Game Manager**: ROM recognition and cover scraping for 59 platforms, local-ROM compare and on-card ROM modes, multi-folder picking, subfolder picker dialog, drag in several folders, manual covers, list and cover-wall views, cover size switch
- **Transfers**: multi-task upload queue, 8 MB chunked resume with persistent file handles, pause / resume / cancel (from the web page and the handheld bottom screen), per-card self-learning sweet-spot adaptive pacing, duplicate-name prompts, leave-page confirmation while transferring
- **USB Wired Direct Link**: self-contained RNDIS interface & DHCP (runtime in-memory modules only, never touches `/lib` or the kernel image) at `10.7.0.1`, auto-started SSH on port 22 with one-click copy, and automatic redirect back to Wi-Fi when USB is turned off
- **Store / Themes / Scraper**: upstream BananaLinux catalog & GitHub Releases direct downloads (no mirrors), online & local theme installation, online cover scraping
- **Backup and restore**: one-click backup / restore of roms, cheats, shaders, saves and related folders per card; restore offers "Selective" and "All" modes
- **Handheld menu**: full-screen SDL2 menu, dual-screen layout, QR code, battery level, auto-start server, live transfer HUD on the bottom screen, host-side sleep guard
- **Interface**: Chinese and English (system language by default, 🌐 flips at any time), dark theme, card layout on narrow screens

## USB Wired Direct Link & Adaptive Pacing (3.6)

- **Self-contained RNDIS (`usb_net/`)**: bundles `libcomposite.ko`, `u_ether.ko`, `usb_f_rndis.ko` kernel modules and a lightweight DHCP script. Modules are loaded into memory only while USB mode is on (`insmod` + configfs) and removed when turned off — **never writes to `/lib`, `/usr/lib`, or modifies the kernel image / device tree**, so any BananaOS player can use the package directly without extra compatibility layers.
- **Multi-kernel auto-selection (BananaOS 0.8.3 & 0.8.1)**: `usb_net/ko/` bundles RNDIS modules for both `7.2.7-banana` and `7.2.15-banana` (0.8.3). `usb_net.sh` checks `uname -r` at start and prefers `ko/<kernel-release>/` with fallback to `ko/`, fixing the `insmod u_ether failed` failure on 0.8.3.
- **Ways to toggle**: web top USB banner button, bottom-screen touch button on the handheld menu, or gamepad/keyboard **X** button. The banner polls USB status and reports failures clearly.
- **Auto SSH + one-click copy**: enabling USB starts Dropbear SSH on port **22** (runtime-only, system configs untouched). The web banner shows `ssh root@10.7.0.1`, IP and port with one-click copy buttons (with `execCommand` fallback on non-HTTPS `http://10.7.0.1` pages); the bottom-screen menu also shows SSH connection hints.
- **Automatic Wi-Fi / USB page redirect**: enabling USB from a Wi-Fi URL redirects to `http://10.7.0.1:8080/`; disabling USB while on the USB page redirects back to the current Wi-Fi URL, so the browser never gets stranded on an unreachable `10.7.0.1`.
- **Coexists with CFM**: BFM uses `8080` (HTTPS `8443`) and CFM uses `8081` (HTTPS `8444`), so both web UIs work over the same USB cable at the same time.
- **Narrow sweet-band water-level pacing (v7d)**: no single hardcoded speed cap. Each physical TF card (keyed by block `major:minor` device ID) adapts its own pacing target and persists a reference cap in `data/adaptive_pace.json`:
  - **Hold the sweet band**: samples `Dirty + Writeback` from `/proc/meminfo` (pages actively flushing included) and keeps cache backlog inside the **38–65 MB sweet band**. Once the window average exceeds 65 MB it cuts rate by 8% every 2 s, **never letting dirty pages pile up to the ~124 MB kernel hard-throttle ceiling** (which previously caused multi-MB/s collapses when a card entered its slow TLC fold / garbage-collection phase).
  - **Automatic sweet-spot climb (fast cards not throttled)**: below 38 MB with smooth write timings, the cap climbs proportionally at **+8% every 2 s** (ceiling **128 MiB/s**), so fast TF cards are never capped by a hardcoded 26 MB/s limit.
  - **No double penalty during kernel stalls**: when the kernel is already throttling writers (`avg_w` block write time high), the controller lowers its target and **skips extra sleep on top of kernel blocking** so recovery from flash garbage-collection stalls is much faster. Cross-file starts use a safe reference cap.
  - **Web Smart Pace toggle**: a header button `⚡ 智能调速 / Smart Pace` switches pacing on/off in both Chinese and English UI. **Off = zero-throttle direct writes** (great for speed comparisons or fast links), applied immediately, synced across tabs, and persisted in `data/up_adapt_enabled.json`.
- **True 8-second speed window**: both the handheld bottom-screen HUD and the web progress overlay average over a real 8-second sample window (fixing a 3.2 s sample-pruning bug that made the two disagree), giving smooth, consistent speed readings on long transfers.

## Game Manager

Switch between the **📁 Files** and **🎮 Game Manager** tabs in the page header. Game Manager does platform detection, cover matching and uploads in the desktop browser; the handheld bottom-screen HUD shows progress as usual and supports pause / resume / cancel.

### Platform recognition and cover matching

- **59 platforms** (aligned with BananaOS 0.8.1 native `systems.conf` plus common Rocknix / ROM-pack platforms): NES (FC), SNES (SFC), GB, GBC, GBA, NDS, N64, 3DS, Mega Drive (MD), PS1 (PS / PSX), PS2, PSP, Dreamcast (DC), Master System (SMS), Game Gear (GG), 32X, Mega CD, SG-1000, WonderSwan / WSC, NGP / NGPC, Virtual Boy, Pokémon mini (POKE), PC Engine (PCE) / PCE-CD, Atari 2600 (A2600) / 5200 / 7800 / 800 / Lynx, C64, VIC-20, ZX Spectrum, DOS, ColecoVision, Intellivision, Vectrex, Odyssey 2, Amstrad CPC, Amiga, Atari ST, MSX, Arcade (MAME / FBNEO / HBMAME / VARCADE / PGM2), Neo Geo, Neo Geo CD, CPS-1 / 2 / 3, NAOMI, Atomiswave, Game & Watch (GW), PICO-8, TIC-80, Arduboy, EasyRPG, OpenBOR and more (Ports is not scanned as a ROM platform)
- **199 folder / zip-name aliases**: `GBA hack` → gba, `FC` / `famicom` → nes, `SFC` → snes, `MD` → megadrive, `PS` / `PS1` / `PSX` → psx, `SMS` → mastersystem, `GG` → gamegear, `GW` → gameandwatch, `WS` / `WSC` → wonderswan / wonderswancolor, `PCE` / `PCECD` → pcengine / pcenginecd, `A2600` / `A5200` / `A7800` / `A800` → corresponding Atari systems, `POKE` → pokemini, `VARCADE` / `HBMAME` / `PGM2` → arcade, `DC` / `DREAMCAST` → dreamcast; `PORTS` is skipped as a ROM platform, and native-unsupported `NGC` / `WII` / `PSVITA` folders are ignored instead of misclassified by extension
- **Four media sources (including flat Imgs folders)**:
  - Tianma: `boxfront`, `logo` and `cover` under `media/<game>/`
  - ES-DE: `covers` / `marquees` under `downloaded_media/`, including nested folders
  - SaveDeck: `<platform>/savedeck.toml` plus `<platform>/media/<game>/cover.png|jpg`; reads `name`, `file` and `cover`, and falls back to `x_pegasus_assets_box_front` / `x_pegasus_assets_logo` when `cover` is missing
  - Flat `Imgs` same-name covers: `<platform>/Imgs/<exact ROM stem>.png|jpg|jpeg|webp` (e.g. `SFC/Imgs/Game Name.png`), matched first by exact same-name rule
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

## Store Manager (Direct Upstream)

- **Direct-only upstream repo**: catalog listings and downloads connect **only** to `BananaLinux/BananaLinux` (`Bananalinux/BananaLinux`) on GitHub and GitHub Releases — **no `gh-proxy` / `jsDelivr` / `ghfast` mirrors**. A bundled upstream catalog snapshot provides offline browsing fallback.
- **Local offline import**: install local app ZIPs and Ports ZIPs offline with a live progress bar and an "Uploaded, extracting…" state. Multi-level folders and nested ZIPs (up to 4 levels) are recognized safely (path-traversal protected). Ports import treats the folder level containing the Ports launcher script as the Ports root, never mis-detecting inner payload scripts as extra entries.
- **App management**: hide / uninstall / reinstall store apps **without touching each app's `data/` directory**. Uses its own CLI working directory so the built-in system Store cache is never polluted.

## Theme Manager & Asset Scraper

- **Theme Manager**: browse and download BananaOS themes. Online themes download and install directly (size & integrity checked, extracted and applied immediately), or import a local theme ZIP. A bundled default theme backup lets you revert anytime.
- **Auto Scrape (built into Game Manager)**: opens from the "⚡ Auto Scrape" button in Game Manager and runs two sequential stages on your selected platforms/games: ① Local asset matching (on-card `Imgs` flat covers, Pegasus, ES-DE — fills missing covers only) → ② On-Device Scrape (native `banana-scrape` downloads remaining covers online, with alias folders like `SFC`/`PS` merged into canonical sections, scoped strictly to your selection, skipping existing covers, isolating the other card, never writing labels, copying only new covers back to each ROM's real `media/box`, and reporting the exact count added). No standalone scraper web page is provided.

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
python3 tools/make-local-package.py 3.12
```

Unzip it, put the `BananaFileManager/` folder (with `libs/`, `fonts/`, the certificate and the Ports entry) under `/data` and run `sh start.sh`. Nothing to install.

**Option 4: Store package**

```sh
python3 tools/make-store-package.py 3.12
```

Outputs `dist/BananaFileManager-3.12-aarch64.zip` (top-level `BananaFileManager/` folder, Store installs to `/data/store/apps/bananafilemanager/` and preserves `data/` across upgrades; drop-in root package is `BananaFileManager-3.12-rootdir.zip`): the server, `library.py`, `awake.py`, `menu.py` (bundled PySDL2 and font), `launch.sh` / `start.sh` / `stop.sh`, `VERSION`, the 256 px icon, and the bundled self-signed certificate under `cert/`. On first start the certificate is copied to `data/cert`, so HTTPS (8443) works even on devices without `openssl`; without a certificate only 8080 is served, and the menu and start/stop scripts still detect the server state correctly.

## Use

Open the page and you get the file list — there is no login page. You can also try `banana.local` (depends on mDNS support on your computer).

- **Upload / download**: ⬆ Upload files / 📁 Upload folder / drag and drop; click a file name or "⬇ Download", folders are zipped on the fly as ZIP64
- **Resume**: the next visit lists unfinished tasks; re-pick the same file to continue from the exact byte
- **Conflicts**: Replace / Keep both / Skip in the dialog
- **Copy / move**: Copy or Move on a row → open the target folder → "📋 Paste"
- **Language**: 🌐 in the top-right switches Chinese / English instantly and is remembered in the browser
- **Stop**: `sh /data/BananaFileManager/stop.sh`
- **Server version**: HTTP header `Server: BananaFileManager/3.12`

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
  BananaFileManager.py      server (HTTP + TLS + file manager + adaptive upload pacing)
  i18n.py                   Chinese / English translation strings
  library.py / media*.py    game manager (platform detection, cover matching) & asset scraper
  store.py / store-catalog/ store manager (direct upstream BananaLinux + offline catalog snapshot)
  themes.py / default-theme/ theme manager & bundled default theme backup
  menu.py / awake.py        on-device SDL2 dual-screen menu & host sleep-guard module
  usb_net/                  self-contained USB RNDIS kernel modules (.ko), DHCP & control scripts
  VERSION                   version file (3.12)
  install.sh                one-shot installer (installs to /data/BananaFileManager + Ports entry)
  start.sh / stop.sh        start and stop the daemon (supports BFM_DIR override)
  ports/  images/           Ports entry script & icon / 256 px icon
  cert/                     self-signed certificate and key
  fonts/  libs/             bundled fonts and PySDL2 / SDL2 runtime libraries
  README.md                 full manual inside the package (Chinese and English sections)
  README-FIRST.txt          quick start for first install
store/                      Store package launch script and readme
tools/make-local-package.py  builds the drop-in zip
tools/make-store-package.py  builds the Store zip
docs/screenshots/           Chinese and English UI screenshots
```

## Changelog

- **3.12** — **USB wired direct link support for BananaOS 0.8.3 (kernel 7.2.15-banana), self-contained multi-kernel module selection (bilingual)**: 0.8.3 upgrades the kernel to `7.2.15-banana` and disables `USB_CONFIGFS`, preventing the old `7.2.7-banana` modules from loading (`insmod u_ether failed`). This release bundles dedicated `7.2.15-banana` `libcomposite.ko` / `u_ether.ko` / `usb_f_rndis.ko` modules cross-compiled with the official board kernel config and patches (exact vermagic) in `usb_net/ko/7.2.15-banana/`, while keeping the 0.8.1 `7.2.7-banana` modules intact in `ko/`. `usb_net.sh` picks the folder matching `uname -r` at runtime, so both the web USB banner button and the bottom-screen menu switch work on 0.8.3 and 0.8.1. `tools/make-store-package.py` now packs every `.ko` under `ko/` including per-kernel subdirectories. Only in-memory `insmod` is used — `/lib`, `/usr/lib` and kernel images are never touched. Verified on a real RG DS Plus running 0.8.3 via BFM's own web API: two full off/on cycles succeeded, USB came up in ~3.7 s, ping to `10.7.0.1` recovered in ~4 s, `http://10.7.0.1:8080/` returned HTTP 200 and SSH on `10.7.0.1:22` worked. All 3.11 scoped on-device scraping and 3.10 Imgs / 59-system / 199-alias features are retained.
- **3.11** — **On-device scrape (banana-scrape) with alias-folder merging and exact selected-scope scraping (bilingual)**: Renames stage 2 in Auto Scrape to "② On-Device Scrape" ("② 机内刮削") with a clear relay workflow alongside stage 1 local asset matching (including Imgs flat covers): stage 1 fills local covers first, then stage 2 skips covers already present (including those just written by stage 1). Stage 2 still invokes the handheld's native `/usr/bin/banana-scrape` for online cover downloads, but wraps it in an app-managed `/tmp` staging area of symbolic links plus a temporary `systems.conf` (via `BANANA_SYSTEMS` / `BANANA_ROMS`) that merges alias folders such as `SFC`/`snes`, `PS`/`psx`, and `FC`/`nes` into their canonical native sections so banana-scrape recognizes them. No more whole-card runs with post-hoc deletion: only ROMs in the selected platforms/games are staged, existing covers are skipped (never overwritten), `BANANA_SD2` points to an empty folder to isolate the other card, title screens (`media/label`) are never written to the card, and only newly downloaded covers are atomically copied back into each ROM's real `media/box` directory before cleaning up the staging area. The completion toast reports the exact number added ("On-device scrape added N"). Leaves `/usr/bin/banana-scrape` and `/etc/banana/systems.conf` untouched. Includes matching English/Chinese i18n strings and the full bilingual manual, while retaining 3.10's Imgs matching, 59 systems / 199 aliases, and 3.9's pixel-perfect headers and zero-flicker Smart Pace.
- **3.10** — **Flat `Imgs` same-name covers + Auto Scrape for all platforms + 59 supported systems (199 aliases)**: Adds an `Imgs` media index bucket matching `<platform>/Imgs/<exact ROM stem>.png|jpg|jpeg|webp` by exact same-name priority (verified 100% exact match on a 906-ROM SNES `Imgs` folder; `Imgs` folders are skipped during ROM scans). Removes the hardcoded GB / GBC / GBA / NDS restriction from Auto Scrape so the platform list and backend cover every supported platform present on the card (online API calls are only made for supported sources — never wasting credits on other platforms). Card 1 now detects 118 Mega Drive games and card 2 detects 120 SNES games plus merged `GBA hack` entries. Expands the platform table from 22 to **59** and folder/zip aliases to **199** (`PS`, `SMS`, `GG`, `GW`, `WS`, `VB`, `PCE`, `PCECD`, `A2600`, `HBMAME`, `VARCADE`, `POKE`, `EASYRPG`, `SFC.zip`, etc.), enables native Dreamcast (`DC` / `DREAMCAST`) instead of skipping it, and keeps `ports` launch scripts out of ROM scans. Includes matching Chinese and English i18n strings, while retaining 3.9's pixel-perfect four-page header alignment and zero-flicker Smart Pace and 3.8's removal of the standalone scraper page.
- **3.9** — **Pixel-perfect four-page header alignment fix + zero-flicker Smart Pace on page switches**: Fixes Store and Themes headers not matching File Manager (eliminates leaked `.tabs` top/bottom margins — 14px/10px on Store and 10px bottom on Themes — which had inflated the header to 71px/57px). Subpage tabs now match File Manager's desktop font size and height (14px / 29px), dark-mode button backgrounds (`#1e2731`), hover/active states, and active-tab accent color (`#2f6ac0`); mobile narrow viewports retain the same sticky compact layout. Desktop pages now reserve a stable scrollbar gutter (`scrollbar-gutter:stable`), removing the 15px horizontal jump of the version label and right-side buttons between pages with and without a vertical scrollbar. Fixes the Smart Pace button briefly flashing "On" before reverting to "Off" when switching pages: the initial HTML button class, label, and JS `AP_ON` value are rendered server-side from the actual current state in both Chinese and English (including the `Smart Pace: Off` translation key), with dirty-checked DOM updates.
- **3.8** — **Removes the standalone Media Scraper web page; scraping is now unified inside Game Manager**: scraping runs through Game Manager's built-in "⚡ Auto Scrape" button (Step 3, top right). The standalone page's HTML template and page handler have been removed from `media.py`, and old `/media` URLs now redirect (HTTP 302) to `/library`. Page-only endpoints that exposed card directory paths (`plan` / `sources` / `apply`) are disabled, keeping only the four endpoints required by Game Manager (`state` / `games` / `scrape` / `stop`). API keys are read only from the card's config file, never hardcoded in source or echoed to the browser. The top header stays unified across the four tabs (Files, Game Manager, Store, Themes) with identical version label, sleep guard, Smart Pace, BananaDeck modal, dark mode, and language switch, with idle DOM redraw eliminated.
- **3.7** — adds the **web 🖥 BananaDeck companion panel and embedded service** (priority rule: PC exe > CFM 8081 / BFM 8080; when PC exe 1.0.3+ runs on Windows, BananaDeck switches to PC telemetry and web messages forward through it, otherwise the handheld uses the built-in CFM/BFM service for local stats; supports pushing QQ/Discord/custom messages from the browser, applying themes immediately on selection with ~1 s hot skin switching, and live status cards); **fixes flicker when CFM and BFM web pages are open together**: USB status bar, sleep-guard button and recent notifications now update DOM only when content changes, and hidden tabs pause polling until brought back to foreground.**Unified subpage headers and anti-flicker**: Game Manager, Store, Themes, and Media Scraper subpages now share the exact same header bar and active tab style as File Manager (version label `v3.7 · Power by acggxx`, sleep guard, Smart Pace toggle, BananaDeck panel, dark mode, and language switch all working consistently). Subpage sleep-timer and store-elapsed callbacks also update DOM only on change, eliminating idle flicker across every page. Retains all 3.6 narrow sweet-band pacing, Smart Pace toggle and USB wired link features.
- **3.6** — adaptive upload pacing upgraded to **narrow sweet-band water-level control (38–65 MB Dirty+Writeback)** that stays clear of the ~124 MB kernel dirty-page ceiling and avoids multi-MB/s collapses during flash slow phases; clean low-water windows climb the sweet spot proportionally by **+8% per 2 s** (up to 128 MiB/s, never capped by a fixed 26 MB/s figure) and never stack extra sleeps on kernel throttling; new header **Smart Pace / 智能调速 toggle** (off = zero-throttle direct writes, instant effect, persisted, synced between Chinese and English UI); timer wake-up overhead compensation and left-edge linear interpolation on the 8-second web/HUD speed windows; **fixed the bottom-screen USB wired button ignoring touch taps** (state value `clock` was compared against `idle`), effective after reopening the handheld menu.
- **3.5** — adds **USB Wired Direct Link** (self-contained `usb_net/` RNDIS modules & DHCP loaded into RAM at runtime only — system folders and kernel image untouched; Dropbear SSH port 22 auto-start with one-click copy on the web banner; auto-redirect to `10.7.0.1:8080` when enabling USB and back to Wi-Fi when disabling; toggle via web banner, bottom-screen touch button, or gamepad X key, in both Chinese and English UIs); upgrades uploads to **per-card self-learning sweet-spot adaptive pacing** (each TF card learns and persists its own cap — clean cards probe up to 64 MiB/s instead of being capped at 26, slow cards ease off gently with a 16 MiB/s floor instead of ratcheting down after GC stalls) plus persistent file handles and 8 MB chunks; fixes bottom-screen HUD speed mismatch by unifying HUD and web overlay to a true 8-second sample window; keeps the Store Manager on direct upstream BananaLinux downloads with no mirrors

- **3.0** — major release bringing feature parity with CFM 1.0.26: revamped game library and cover matching with online asset scraping; new Store Manager (direct-only upstream `BananaLinux/BananaLinux` catalog and Release downloads, no third-party mirrors, bundled offline catalog snapshot; local app / Ports ZIP import with progress bars and improved Ports root detection); new Theme Manager; refined Chinese/English bilingual UI and gamepad support; independent versioning starting at 3.0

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
