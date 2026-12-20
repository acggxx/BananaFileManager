**Thanks to Xiangxiang Mengnan for providing the ROM manager source code!**

---

# BananaFileManager

**English** | [简体中文](README.md)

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
- **Sleep guard**: "☕ Sleep guard" in the top-right uses Wake Lock under `https://` to keep the device awake, and turns off after 10 minutes without activity; **Y** in the handheld menu toggles the host-side guard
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
- The sleep guard matches the web page: a popup when enabled, auto-off after 10 minutes without activity or transfers (transfers keep it alive), released when the server stops or the menu exits
- The Chinese UI uses a localized brand name (Banana All-in-One Manager) and shows the credit "Power by acggxx" on the bottom screen; the menu follows the system language and falls back to English when no CJK font is found

## Screenshots

| File list (batch bar after ticking rows) | Dark theme |
|---|---|
| ![File list](docs/screenshots/en-desktop.png) | ![Dark theme](docs/screenshots/en-dark.png) |
| **Folder navigation (breadcrumb)** | **Card layout on a narrow window** |
| ![Folder navigation](docs/screenshots/en-folders.png) | ![Card layout](docs/screenshots/en-mobile.png) |

Captured from the real UI on an RG DS Plus; sort order, theme and language are remembered per browser. Chinese screenshots are in the [Chinese README](README.md#截图).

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
python3 tools/make-local-package.py 2.6
```

Unzip it, put the `BananaFileManager/` folder (with `libs/`, `fonts/`, the certificate and the Ports entry) under `/data` and run `sh start.sh`. Nothing to install.

**Option 4: Store package**

```sh
python3 tools/make-store-package.py 2.6
```

Outputs `dist/BananaFileManager-2.6-aarch64.zip`: the server, `library.py`, `menu.py` (bundled PySDL2 and font), `launch.sh` / `start.sh` / `stop.sh`, `VERSION`, the 256 px icon, and the bundled self-signed certificate under `cert/`. On first start the certificate is copied to `data/cert`, so HTTPS (8443) works even on devices without `openssl`; without a certificate only 8080 is served, and the menu and start/stop scripts still detect the server state correctly.

## Use

Open the page and you get the file list — there is no login page. You can also try `banana.local` (depends on mDNS support on your computer).

- **Upload / download**: ⬆ Upload files / 📁 Upload folder / drag and drop; click a file name or "⬇ Download", folders are zipped on the fly as ZIP64
- **Resume**: the next visit lists unfinished tasks; re-pick the same file to continue from the exact byte
- **Conflicts**: Replace / Keep both / Skip in the dialog
- **Copy / move**: Copy or Move on a row → open the target folder → "📋 Paste"
- **Language**: 🌐 in the top-right switches Chinese / English instantly and is remembered in the browser
- **Stop**: `sh /data/BananaFileManager/stop.sh`
- **Server version**: HTTP header `Server: BananaFileManager/2.6`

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
