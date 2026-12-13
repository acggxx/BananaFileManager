# BananaFileManager

A tiny file server for retro handhelds. Browse, upload and download the files on
your device from any browser on the same Wi-Fi — no USB cable, no SMB mount, no
extra software to install.

Built for **BananaOS** on the Anbernic RG DS Plus (RK3568), but it is plain
Python 3 with nothing but the standard library, so it runs on any Linux box that
has `python3`.

- **Zero dependencies** — one `.py` file, standard library only
- **Two ports at once** — `http://IP:8080/` (fast, no certificate prompt) and `https://IP:8443/`
- **Two roots** — card 1 (`/data`) and card 2 (`/run/sd2`, shown when inserted)

---

## Screenshots

| File list — three rows ticked for one action | Dark theme |
|---|---|
| ![File list with three rows ticked, the batch bar above the table](../docs/screenshots/en-desktop.png) | ![The same list in the dark theme](../docs/screenshots/en-dark.png) |

| A subfolder, with the breadcrumb | Phone layout |
|---|---|
| ![NEOGEO roms folder, breadcrumb Root / roms / neogeo](../docs/screenshots/en-folders.png) | ![Card layout on a narrow window, batch bar at the bottom](../docs/screenshots/en-mobile.png) |

Captured from this build on an Anbernic RG DS Plus: the rows are what a card really
holds, and both the sort order and the theme are remembered per browser.

---

## Features

| | |
|---|---|
| **Browse / download / upload** | multi-select upload, delete, rename, create folder |
| **Upload a folder** | pick a directory and the whole tree is recreated here (`webkitdirectory`) |
| **Drag and drop** | drop files *or* folders straight onto the page |
| **Upload queue** | keep adding files while one is uploading; batches run one after another behind a single Pause / Resume button and one Cancel upload button |
| **Resume after a drop** | 4 MB chunks written to `xxx.part`; pause, lose Wi-Fi or close the page and the unfinished tasks are listed next time, continuing from the exact byte |
| **Name conflicts** | Replace / Keep both (`name (1).nds`) / Skip, with "apply to all remaining" |
| **Copy / move on the device** + paste | data never crosses the browser, so a 1 GB folder moves instantly on the same card; cross-card falls back to copy + delete |
| **Search by name** | recursive, under the current folder or the whole card; hits highlighted, sorted exact → prefix → contains, with a location column |
| **Sort** | click Name / Size / Modified, or pick the order from the box next to the search field; folders stay on top and the choice is remembered |
| **Multi-select** | tick rows (or the header box) and download them as one ZIP, copy them, move them or delete them in one go |
| **Folder download** | streams a ZIP64 archive on the fly, no temp file, works past 4 GB |
| **Live progress** | percentage, current file, speed, ETA; the UI refreshes on a 400 ms timer so the main thread stays free |
| **Touch UI** | below 760 px the list turns into cards with 40 px targets and a fixed bottom action bar |
| **Dark theme** | one-click toggle, remembered in `localStorage` |
| **Sleep guard** | keeps the PC / phone awake during long uploads (Wake Lock, HTTPS only), auto-off after 10 min idle |
| **Self-healing** | the supervisor restarts the server 2 s after a crash |
| **Optional login** | fill `USER` / `PASSWORD` at the top of the script; empty means no login page |

## Install

**One-shot script** (recommended). Copy the folder to the device and run:

```sh
sh /data/BananaFileManager-en/install.sh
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

## Use

Open either address in a browser on the same network (the first one is faster):

```
http://<handheld-ip>:8080/     plain HTTP, no certificate warning
https://<handheld-ip>:8443/    TLS with a self-signed certificate
```

The HTTPS certificate is self-signed: the browser warns once, click
**Advanced → Proceed**. Data is neither uploaded anywhere nor sent to any third
party — the script only talks to the browser that opened it.

- **Upload** — "⬆ Upload files" (multi-select), "📁 Upload folder", or drag things onto the page
- **Pause / resume** — one button that turns into `▶ Resume`; the offsets stay on the device, and a page reload offers to continue where it stopped
- **Conflicts** — you are asked per file, with a "use this for all" checkbox
- **Copy / move** — click Copy or Move on a row, open the target folder, click 📋 Paste (paste as often as you like; Move clears the clipboard)
- **Download** — the file name, or "⬇ Download" on the row; folders are zipped on the fly
- **Search** — type part of a name, press Enter; tick "Whole card" to start from the top of the card
- **Roots** — "Card 1 /data" and "Card 2 /run/sd2" at the top

## Ports menu

With the installer's Ports entry, **Ports → BananaFileManager** shows a small
full-screen menu: A toggles the server, B exits, 30 s of no input closes it. The
server keeps running after the menu exits, so you are back in the launcher
immediately. The menu screen lists every IP address the device currently has.

## Security

- **LAN use only.** There is no password by default: anyone who can reach port
  8443 can delete your files. Never expose it to the internet.
- To require a login, set `USER` and `PASSWORD` at the top of
  `BananaFileManager.py` and restart. Cookie and Basic Auth are both accepted.
- The self-signed key pair in `cert/` is public (it ships with this repository).
  It only protects the local hop against casual sniffing — regenerate it if you
  care: `openssl req -x509 -newkey rsa:2048 -nodes -keyout cert/key.pem \
  -out cert/cert.pem -days 3650 -subj "/CN=banana"` and restart.

## Files

```
BananaFileManager.py   the server (stdlib HTTP + TLS + file manager)
menu.py                on-device menu (SDL2, full screen)
install.sh             one-shot installer
start.sh / stop.sh     start / stop the daemon
ports/                 Ports launcher (installed to /data/roms/ports/)
images/                Ports icon
cert/                  self-signed certificate and key
fonts/                 bundled pixel font (Pixelify Sans)
libs/sdl2/             bundled PySDL2, so the menu works without PortMaster
```

## Measured throughput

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

## Changelog

- **2.1.1** — sort by name / size / modified (folders on top, remembered), and tick rows for one ZIP, one copy, one move or one delete
- **2.1** — touch UI: card list below 760 px, fixed bottom bars, horizontal crumbs; search results also become cards
- **2.0** — search by file name (recursive, budgeted at 8 s / 200k entries, 400 hits max, `.part` files excluded)
- **1.9** — pause and resume merged into one button, added "✕ Cancel upload" (two taps), removed the per-row buttons in the queue
- **1.8** — resume in one step (no more file-or-folder question), dark theme
- **1.7** — server keeps running while you browse; page never reloads during an upload
- **1.6** — works on machines without PortMaster (bundled PySDL2, font fallback to English UI)
- **1.3** — chunked upload with resume
- **1.0** — first version: browse / download / upload / rename / delete

## License

MIT — see `LICENSE`.
