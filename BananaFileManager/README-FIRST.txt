BananaFileManager 3.12 —— 放根目录包 / Drop-in /data package (中英双语 Bilingual)
====================================================

中文说明
--------
1. 将压缩包解压到存储卡根目录（/data），让 BananaFileManager/ 与 roms/ports/ 就位。
2. 若菜单里没有入口，在掌机上执行一次：
     sh /data/BananaFileManager/install.sh
   或者在电脑上用 Ports 入口启动菜单（roms/ports/BananaFileManager.sh）。
3. 浏览器访问：http://<掌机IP>:8080/ （HTTPS 为 https://<掌机IP>:8443/）。
4. 右上角 🌐 可切换中文 / English；默认跟随 BananaOS 系统语言（settings.conf 的 language=）。
5. Store 管理：目录与下载全部直连上游 BananaLinux/BananaLinux（GitHub 规范名 Bananalinux/BananaLinux，main 分支），不使用任何镜像。
6. 只改本应用目录与自身 Ports 入口，不改掌机内核或系统目录；可与 CFM（8081/8444）同时运行。

English
-------
1. Extract this archive into the root of your storage card (/data) so that
   BananaFileManager/ and roms/ports/ land in place.
2. If the menu entry is missing, run once on the handheld:
     sh /data/BananaFileManager/install.sh
   Or launch via the Ports entry roms/ports/BananaFileManager.sh.
3. Open in a browser: http://<handheld-IP>:8080/ (HTTPS: https://<handheld-IP>:8443/).
4. Use the top-right 🌐 link to switch 中文 / English. Default follows the BananaOS system language.
5. Store Manager uses direct upstream BananaLinux/BananaLinux (canonical GitHub name Bananalinux/BananaLinux, main branch) for catalog and downloads — no mirrors.
6. Modifies only its own app folder and Ports entry; never touches the kernel or system directories, and can run alongside CFM (8081/8444).

3.12 新增 / New in 3.12
- USB 有线直连兼容 BananaOS 0.8.3（内核 7.2.15-banana），包内自带新旧两套 RNDIS 模块并按 uname -r 自动选择，不改系统目录与内核。
- USB wired direct link now supports BananaOS 0.8.3 (kernel 7.2.15-banana): bundled RNDIS modules auto-selected by kernel release, system folders and kernel untouched.
