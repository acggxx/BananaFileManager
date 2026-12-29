# BananaFileManager (BFM)

**BananaFileManager 3.5** — 掌机上的网页文件管理器，功能对齐 CFM 1.1.0（商店管理直连上游 BananaLinux 仓库、不使用镜像，新增自包含 USB 有线直连与分卡自学习自适应控速），支持中文与 English 双语切换。

A dual-screen handheld web file manager for BananaOS (RG DS / RG DS Plus).
Feature parity with **CFM 1.1.0** (including USB wired RNDIS and self-learning adaptive upload pacing), **bilingual Chinese / English** UI (follows BananaOS system language with a `🌐` switch on every page), and a **Store Manager that pulls the BananaLinux catalog and downloads directly from upstream `BananaLinux/BananaLinux` (`Bananalinux/BananaLinux`, `main`) with no mirrors**.

## Highlights (v3.5)

- **File Manager**: browse both cards, drag-and-drop / folder upload with 8 MB resumable chunks, download single files or ZIP-packed folders, multi-select, rubber-band selection, right-click menu, rename, copy/move/cut/paste, text editor with Markdown preview, backup & one-click restore.
- **USB Wired Link & Adaptive Pacing**: self-contained RNDIS (`10.7.0.1:8080`) + Dropbear SSH (port 22) with one-click copy, Wi-Fi auto-redirect, and per-card self-learning sweet-spot upload pacing.
- **Game Library (游戏管理)**: local ROM & cover comparison with Pegasus / ES-DE / SaveDeck assets, match covers from local assets, online cover scraping, manage existing ROMs and covers on the card.
- **Store Manager (商店管理)**: upstream `BananaLinux/BananaLinux` catalog & GitHub Releases **direct connection only** (no `gh-proxy`/`jsDelivr`/`ghfast` mirrors), bundled upstream catalog snapshot for offline fallback, local app / Ports ZIP import with progress, hide/uninstall/reinstall store apps without touching app `data/`. Uses its own CLI working directory so the built-in Store cache is never polluted.
- **Theme Manager (主题管理)** and **Asset Scraper (素材刮削)**.
- **On-device SDL2 menu**: bilingual Chinese / English based on system language, D-pad support (evdev + SDL), A start/stop service, Y sleep-guard timer (10 / 20 / 30 min / Unlimited, shared with web page), bottom-screen live transfer HUD.
- **Bilingual web UI**: `?lang=zh` / `?lang=en` or the `🌐` button; sets the `bfm_lang` cookie.

## Two ways to install

1. **Store package** (`BananaFileManager-3.5-aarch64.zip`): installed by BananaOS Store (`rocknixds-store`); top-level folder `BananaFileManager/`, keeps `data/` on updates.
2. **Drop-in package** (`BananaFileManager-3.5-rootdir.zip`): extract into `/data`, then run `sh /data/BananaFileManager/install.sh` once to install the Ports entry and start the service.

## Ports

- HTTP `8080` (`BFM_HTTP_PORT`), HTTPS `8443` (`BFM_HTTPS_PORT`).
- Can run at the same time as CFM (`8081` / `8444`).
- Only modifies its own app folder and its own Ports entry; never modifies the kernel or system directories.

## Changelog / 更新记录

### 中文

## BFM 3.5 更新说明（2026-12-29）

BFM 3.5 同步 CFM 1.1.0 的 **USB 有线直连与上传提速/自适应控速** 全部能力（含中英双语界面与下屏菜单支持）：

- **USB 有线直连（包内自包含）**：内置 `usb_net/`（自带 RNDIS 内核模块与轻量 DHCP，仅运行时 insmod/configfs，不修改系统目录或内核镜像）；开启后电脑免驱识别网卡，访问 `http://10.7.0.1:8080/`。支持网页按钮、下屏菜单触摸按钮或手柄/键盘 **X 键** 开关。
- **SSH 自动拉起与一键复制**：开启 USB 时自动拉起 Dropbear SSH（22 端口，运行态不修改系统配置），网页横幅显示 `ssh root@10.7.0.1`、地址与端口并提供一键复制；下屏菜单显示 SSH 地址与端口提示。
- **关闭 USB 自动回跳 Wi-Fi**：在网页关闭 USB 有线时自动切回 Wi-Fi 地址，避免卡在断开的 `10.7.0.1`。
- **上传提速与自适应控速**：写入句柄复用减少 exFAT 每块 close 元数据刷盘卡顿；前端分片由 4MB 加大到 8MB 降低往返空档损耗；按系统脏页水位自适应临时收油与快速回血（分卡自学习甜点位：按物理卡独立记忆上限并持久化，干净期自动向上探测（不被 26 封顶，最高探至 64），持续高脏页时温和回调（地板 16，不因单次 GC 棘轮锁死））。
- **速度显示平滑**：网页与下屏速度统一为 8 秒滑动窗口。

### English

## BFM 3.5 What's New (2026-12-29 / English)

BFM 3.5 brings all **USB wired RNDIS connectivity and upload pacing / adaptive speed control** capabilities from CFM 1.1.x into BananaFileManager, with full **Chinese & English UI and on-device menu support**:

- **Self-contained USB wired link (RNDIS)**: Bundled `usb_net/` kernel modules and lightweight DHCP script load only at runtime (`insmod` + configfs in RAM) — **never modifies `/lib`, `/usr/lib`, the kernel image, or device tree**. Plug in USB and your PC sees a network card at `http://10.7.0.1:8080/`. Toggle from the web banner button, bottom-screen touch menu, or gamepad/keyboard **X** button.
- **Auto Dropbear SSH + One-Click Copy**: Enabling USB automatically starts Dropbear SSH on port **22** (runtime-only, system configs untouched). The web banner shows `ssh root@10.7.0.1`, host IP, and port with one-click copy buttons (with `execCommand` fallback for non-HTTPS contexts). The bottom-screen menu also displays SSH connection info.
- **Automatic Wi-Fi / USB page switching**: Clicking "Enable USB" from a Wi-Fi page redirects to `http://10.7.0.1:8080/`; turning USB off redirects back to your current Wi-Fi address so the page never gets stuck on an unreachable `10.7.0.1`.
- **Faster uploads & self-learning adaptive pacing**: Persistent file-handle reuse avoids repeated exFAT metadata flushes; upload chunks increased from 4 MB to 8 MB. Speed adapts to memory dirty-page levels (Dirty + Writeback in `/proc/meminfo`), featuring **per-card self-learning sweet-spot limits**: each physical TF card learns and remembers its own ceiling (`data/adaptive_pace.json`), automatically probing upward on clean writes (not capped at 26 MB/s, up to 64 MiB/s) and gently backing off under sustained dirty-page pressure (floor 16 MiB/s) without ratcheting down permanently after a single GC stall. High-end TF cards are no longer throttled by a fixed target, and budget cards are protected from cache blowouts.
- **Consistent 8-second speed window**: Fixed a sample-pruning bug (`_xfer_clean` kept only 3.2 s) so both the bottom-screen HUD and the web transfer overlay now report the true 8-second rolling average speed.
- **Direct upstream store**: Store catalog and downloads remain **direct-only from `BananaLinux/BananaLinux`** (no mirrors), with release tag/asset naming aligned to upstream store rules (`v3.5`).

Author: acggxx · Power by acggxx
