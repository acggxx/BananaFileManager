BananaFileManager 2.8 —— 直接放根目录版（中英双语）
=====================================================

这个压缩包解压后原样放进掌机存储卡的数据分区根目录（就是能看到 roms/ 目录的那一层，
一般是 /data）：

    BananaFileManager/                  <- 程序本体（含 libs/sdl2、fonts、cert、install.sh）
    roms/ports/BananaFileManager.sh     <- Ports 菜单入口
    roms/ports/images/BananaFileManager.png
    README-FIRST.txt                    <- 就是本文件，看完可以删

放好以后应该是：

    /data/BananaFileManager/BananaFileManager.py
    /data/BananaFileManager/libs/sdl2/...
    /data/roms/ports/BananaFileManager.sh

然后在掌机菜单进 Ports -> BananaFileManager，屏幕会显示状态、访问地址和二维码。
不想走 Ports 入口也行：SSH 里 `sh /data/BananaFileManager/start.sh` 直接拉起服务。

首次使用要点
------------
1. 先让掌机连上 WiFi（菜单里能看到 IP）。
2. 电脑 / 手机浏览器打开 http://掌机IP:8080/  （明文，最快，无证书提示）
   或 https://掌机IP:8443/  （首次要点「高级 -> 继续访问」）
3. 不用账号密码。语言默认跟系统走，网页右上角 🌐 可随时切中英文。
4. 每次打开菜单会自动开启服务；菜单里 A 键 = 启动/停止服务，Y 键 = 开/关防休眠，B 键 = 退出。

English quick start
-------------------
Unzip this archive straight into the root of the data partition (the level that
holds roms/, usually /data). Then pick Ports -> BananaFileManager on the
handheld: the screen shows the server state, every IP address and a QR code.
Or from SSH: `sh /data/BananaFileManager/start.sh`.

Open http://<handheld-ip>:8080/ on any phone or computer on the same Wi-Fi
(plain HTTP, the fastest; https://...:8443/ also works — accept the self-signed
certificate once). No login by default. The UI follows the system language;
the 🌐 button in the page header switches Chinese / English at any time.
The server is turned on automatically each time the menu opens.
In the menu: A = start/stop the server, Y = sleep guard on/off, B = exit.

2.8 新增：游戏管理页也加上防休眠按钮
--------------------------------------------
  * 防休眠按钮（☕ 防休眠）现在文件管理、游戏管理页头都有，中英文界面同步；
    两个页面共享开关状态，掌机合盖不断连，10 分钟无操作或传输自动关闭。

2.7 新增：修复开防休眠合盖后仍断连
--------------------------------------------
  * 新增主机端防休眠模块 awake.py：开启防休眠（掌机菜单 Y 键或网页右上角
    「☕ 防休眠」）时，把本应用的 /run/banana/game.pid 暂存到标记文件，
    并把 /run/banana/transfer.pid 指向正在运行的服务进程，bananad 不再在
    合盖时休眠 / 暂停服务；关闭防休眠、到期或退出菜单时自动还原。
  * 网页防休眠同时通知服务端保活（/api/awake，10 分钟无操作或传输自动关闭），
    https:// 下仍叠加浏览器 Wake Lock；掌机 Y 键与网页开关共用同一套保护。

2.5 新增：实机修复机内复制 / 移动体验（含切卡回到该卡上次目录）
------------------------------------------------------------------
  * 新增「💾 备份配置 / 📥 导入配置」（网页「上传文件夹」按钮右侧）：选择来源卡（卡1 / 卡2）和内容
    ——roms（可按机种勾选）、金手指、着色器、store、存档相关目录（saves、states、
    nds-saves、save-backups、save-vault 等，卡上其它存档目录会自动列出）——
    打包成 zip 下载；导入时选择 zip 后先显示可勾选的分组 / 条目（roms 按机种、
    金手指、着色器、store、存档等），勾好再解压覆盖回所选卡根目录（同名覆盖）。
    日志、.part 缓存和 __pycache__ 不会进备份。
  * 进度浮窗更完整：自适应窄屏宽度、长文件名与目标路径自动换行不截断，新增
    已处理字节 / 总大小、速度与剩余时间；完成后保留 2.6 秒再收起。
  * 掌机下屏 HUD 现在也会显示机内复制 / 移动的实时进度（正在复制 / 移动、文件名、
    百分比、已处理大小、速度、剩余时间、第几项），不占用上传通道；触摸按钮可
    暂停 / 继续 / 取消机内任务。
  * 机内复制 / 移动中切换目录不再丢失进度浮窗（页面内切目录不刷新，任务继续跑；
    整页刷新后也会自动接上正在进行的任务）；浮窗同样带暂停 / 继续 / 取消按钮，
    取消会清理本次写出的半成品并保留源文件。
  * 进度浮窗补全：速度带平均速度兜底（不再长期停在「正在计算速度…」），
    复制 / 移动文件夹时额外显示文件夹内文件计数，并实时显示当前正在传输的文件
    名（文件夹内显示为「文件夹/文件」）。
  * 掌机端每次打开菜单都默认自动开启服务（服务没在跑会先拉起），A 键仍可手动启停。
  * 文件夹上传时目录与目标文件名按需建立 / 读取，重名询问不再等整棵树扫完，
    选完文件夹马上弹出。
  * 仅英文大小写不同视为同一个文件夹 / 文件（GBA 和 gba）：上传复用已有目录、
    复制 / 移动先按重名询问，选「替换」合并进已有文件夹，不再悄悄生成 (1)。
  * 上传进度弹窗：宽 360px 且不超出窗口，当前文件名单独一行（长名最多两行、
    悬停看完整路径），所在子目录在下方小字显示，底部提示精简为一行；
    各信息行固定预留高度，切文件 / 刷新进度时弹窗大小保持不变。
  * 一键导入提供「选择导入 / 全部导入」两种模式：选择导入选完 zip 立刻在浏览器
    本机解析 zip 目录并列出分组 / 条目（大备份不用先整包传上掌机）；全部导入
    不读取压缩包，选完直接点「开始导入」上传整包并解压恢复全部内容，再显示
    上传百分比。
  * 文件夹 / 多文件上传的间隙（建目录、重名确认、准备下一文件等）掌机下屏
    HUD 保持传输状态不闪回时钟，取消后立即回到空闲。
  * 整批传输完成的前景提示显示总文件夹名（多文件夹为「文件夹 等 N 项」）与
    整批总容量，不再显示最后一个文件名。
  * 网页与掌机 HUD 双向响应提速：网页上传心跳 200ms，HUD 暂停 / 继续 / 取消
    即时同步，网页浮窗 250ms 轮询。
  * 掌机 HUD 与上屏提示的上传百分比按整个文件夹 / 整批总大小计算（随当前文件
    实时刷新），下屏进度条维持按当前文件进度显示。
  * 上传文件夹 / 多文件时，掌机下屏 HUD 不再在单个文件传完时弹「传输完成」，
    整个上传队列全部成功传完才弹一次（有失败或取消不弹）。
  * 卡1 / 卡2 切换：目标卡有和当前相同的目录时直接进去；没有时不再跳根目录，
    而是回到你上次在目标卡停留的目录（页面存在浏览器本地，不用登录）；
    没有记录时才打开这张卡的根目录。提示语会写明原因，例如
    「卡2 上没有 /banana，已回到上次在卡2 的目录 /roms」。

2.4 新增：机内复制 / 移动的进度浮窗与覆盖询问
------------------------------------------------
  * 卡1 <-> 卡2 复制 / 移动时，右下角出现进度浮窗（正在第几项 / 当前文件 / 已用时间），
    完成后变绿并显示耗时，有失败项会标红。
  * 目标文件夹已有同名项时先弹窗询问：跳过已存在的 / 自动改名并存 / 替换
    （选「替换」时同名文件覆盖，同名文件夹合并，目标里多出来的文件保留）。

2.5 新增：掌机菜单上屏右上角电量
  * 上屏标题栏右侧显示电池图标 + 百分比：充电时电池图标内叠金色闪电并整块变绿，
    充满绿色，放电且 <=15% 变红；读不到电池节点时不显示（保留原来的副标题）。

2.3 新增：RG DS / RG DS Plus 双屏 HUD + 防休眠对齐网页版
-----------------------------------------------------------
  * 双屏掌机：上屏显示状态、地址、二维码、右上角电量与按键说明；下屏是触摸 HUD——
    空闲显示时钟，上传时实时显示文件名 / 百分比 / 进度条 / 已传与总大小 /
    速度 / 剩余时间，传输完成显示卡片；触摸「暂停传输 / 继续传输」可在
    断点接着传，触摸「取消传输」需点两下确认并清理 .part。
  * 防休眠：跟网页版一致，Y 开启时弹窗提醒，10 分钟无操作或传输自动关闭
    （传输中会自动续期），停服务 / 退出菜单自动释放；菜单不再 30 秒自动退出。
  * 弹窗不重复：防休眠提醒只在上屏，小提示（toast）只在下屏。
  * 证书迁移：从旧安装升级到 Store 包时沿用 /data/BananaFileManager/cert
    的证书；没有证书 / 没有 openssl 时菜单与网页只显示实际监听的 8080。
  * 上传进度 / 暂停 / 继续 / 取消新增 HUD 触摸控制通道（/api/hud/*、/upctl）。

2.2 新增：中英文合并
-------------------
  * 只有一个包、一份代码：界面默认跟 BananaOS 的系统语言走
    （/data/banana/settings.conf 的 language=；没写就看 $LANG），
    网页右上角 🌐 一键切中 / 英，选择记在浏览器 cookie（bfm_lang）里，
    只影响这台浏览器，不改系统设置；`BFM_LANG=zh|en` 可临时强制。
  * 掌机菜单同样跟系统语言；同时显示扫码二维码，Y 键开 / 关主机端防休眠
    （写 /run/banana/transfer.pid，合盖也不断连）。
  * 网页多「🎮 智能传游戏」：选一堆 ROM，按后缀自动归类到 roms/<机种>/。
  * 1.x / 2.0 / 2.1 的功能（断点续传、搜索、深色、触屏卡片、排序、多选批量）
    全部保留，详见 BananaFileManager/README.md。

One package, both languages
---------------------------
The UI follows the system language (language= in /data/banana/settings.conf,
then $LANG). The 🌐 button in the page header switches Chinese / English for the
current browser only (cookie bfm_lang); BFM_LANG=zh|en forces one. The handheld
menu follows the same setting, now shows a QR code for the HTTP URL, and Y
toggles the host-side sleep guard (/run/banana/transfer.pid). The page also has
a "🎮 Smart ROM" button that files ROMs into roms/<system>/ by extension.

万一出问题
----------
起不来或菜单闪退时，把这两个日志发给作者即可定位：

    /data/BananaFileManager/launcher.log    <- 启动过程、Python 路径、退出码
    /data/BananaFileManager/menu.log        <- 菜单自己的日志（异常带完整 traceback）

菜单起不来时脚本会直接把文件服务拉起来（后台常驻），网页照样能用。

If something goes wrong, the two logs above hold the story; the launcher also
starts the server directly when the menu cannot start, so the web UI still
works.

删掉的话
--------
    rm -rf /data/BananaFileManager
    rm -f  /data/roms/ports/BananaFileManager.sh /data/roms/ports/images/BananaFileManager.png
