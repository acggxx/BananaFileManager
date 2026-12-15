BananaFileManager 2.2 —— 直接放根目录版（中英双语）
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
4. 菜单里 A 键 = 启动/停止服务，Y 键 = 开/关防休眠，B 键 = 退出。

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
In the menu: A = start/stop the server, Y = sleep guard on/off, B = exit.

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
