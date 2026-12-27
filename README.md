# BananaFileManager (BFM)

**BananaFileManager 3.0** — 掌机上的网页文件管理器，功能对齐 CFM 1.0.26，商店管理改为上游 BananaLinux 仓库直连（不使用镜像），支持中文与 English 双语切换。

A dual-screen handheld web file manager for BananaOS (RG DS / RG DS Plus).
Feature parity with **CFM 1.0.26**, **bilingual Chinese / English** UI (follows BananaOS system language with a `🌐` switch on every page), and a **Store Manager that pulls the BananaLinux catalog and downloads directly from upstream `BananaLinux/BananaLinux` (`Bananalinux/BananaLinux`, `main`) with no mirrors**.

## Highlights (v3.0)

- **File Manager**: browse both cards, drag-and-drop / folder upload with 4 MB resumable chunks, download single files or ZIP-packed folders, multi-select, rubber-band selection, right-click menu, rename, copy/move/cut/paste, text editor with Markdown preview, backup & one-click restore.
- **Game Library (游戏管理)**: local ROM & cover comparison with Pegasus / ES-DE / SaveDeck assets, match covers from local assets, online cover scraping, manage existing ROMs and covers on the card.
- **Store Manager (商店管理)**: upstream `BananaLinux/BananaLinux` catalog & GitHub Releases **direct connection only** (no `gh-proxy`/`jsDelivr`/`ghfast` mirrors), bundled upstream catalog snapshot for offline fallback, local app / Ports ZIP import with progress, hide/uninstall/reinstall store apps without touching app `data/`. Uses its own CLI working directory so the built-in Store cache is never polluted.
- **Theme Manager (主题管理)** and **Asset Scraper (素材刮削)**.
- **On-device SDL2 menu**: bilingual Chinese / English based on system language, D-pad support (evdev + SDL), A start/stop service, Y sleep-guard timer (10 / 20 / 30 min / Unlimited, shared with web page), bottom-screen live transfer HUD.
- **Bilingual web UI**: `?lang=zh` / `?lang=en` or the `🌐` button; sets the `bfm_lang` cookie.

## Two ways to install

1. **Store package** (`BananaFileManager-3.0-aarch64.zip`): installed by BananaOS Store (`rocknixds-store`); top-level folder `BananaFileManager/`, keeps `data/` on updates.
2. **Drop-in package** (`BananaFileManager-3.0-rootdir.zip`): extract into `/data`, then run `sh /data/BananaFileManager/install.sh` once to install the Ports entry and start the service.

## Ports

- HTTP `8080` (`BFM_HTTP_PORT`), HTTPS `8443` (`BFM_HTTPS_PORT`).
- Can run at the same time as CFM (`8081` / `8444`).
- Only modifies its own app folder and its own Ports entry; never modifies the kernel or system directories.

Author: acggxx · Power by acggxx
