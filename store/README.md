# BananaFileManager (BFM 3.0)

掌机上的文件，在浏览器里用。掌机自己当服务端，同一 Wi-Fi 下的手机、平板或电脑打开
`http://<掌机地址>:8080/` 就能浏览、下载、上传、重命名、删除，还能把文件夹或备份打成 ZIP。

功能与 CFM 最新版对齐：文件管理（框选、多选、右键菜单、文本编辑与 Markdown 预览、4 MB 断点续传）、
游戏管理（ROM/封面比对与刮削、一键备份与恢复配置）、商店管理（上游 BananaLinux 直连，无镜像）、
主题管理（在线主题与本地导入）、素材刮削、下屏双屏菜单与防休眠倒计时联动。
界面支持 **中文 / English**（右上角 🌐 切换，默认跟随系统语言）。

The card in a browser, on port `8080` (plain HTTP) or `8443` (HTTPS).
Same feature set as CFM 1.0.26 (file manager, game library & cover scraping, store manager, theme manager,
asset scraper, dual-screen touch HUD and sleep-guard timers) with **Chinese / English** switching and a
**direct upstream BananaLinux store** (no mirrors).

## 上游直连商店 / Direct upstream store

- 商店管理目录与图标直连 GitHub 上游 `Bananalinux/BananaLinux`（即 `BananaLinux/BananaLinux`）`main` 分支：
  `https://raw.githubusercontent.com/Bananalinux/BananaLinux/main/store/catalog.json`。
- 应用包下载直连各应用自己的 GitHub Releases（`api.github.com` 与 `github.com`），**不走任何镜像**；
  离线时回退到包内 `store-catalog/catalog.json` 上游目录快照。
- 应用包仍由系统 `rocknixds-store` 安装（`RNDS_STORE_DATA` 指向 BFM 自己的缓存目录，不影响内置商店缓存）。

## 端口与数据 / Ports and data

- HTTP `8080`（明文、更快），HTTPS `8443`（`data/cert/cert.pem` 存在时启用）。
- 证书、日志、pid 和缓存都在 `data/`，更新时保留。
- 默认无账号密码，适合家里局域网使用；可在 `BananaFileManager.py` 顶部设置 `USER` / `PASSWORD`。
- 只改本应用目录，不改系统或内核；端口与 CFM（8081/8444）错开，可同时运行。

## 命令行 / CLI

```sh
sh launch.sh    # 打开掌机菜单（A 启停服务，Y 防休眠设置，B 退出；下屏触摸控制）
sh start.sh     # 仅启动网页服务
sh stop.sh      # 停止网页服务
```
