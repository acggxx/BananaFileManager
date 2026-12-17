# BananaFileManager

The card, in a browser. The handheld serves; any phone, tablet or computer on the
same Wi-Fi opens `http://<the handheld's address>:8080/` and browses, downloads,
uploads, renames, deletes, downloads a folder as a ZIP.

Nothing is installed on the other side, and there is no login by default: it is a
browser, not an app store download. The address is in Settings › Network.

## Which of the three ways to move files is this one?

BananaOS already has two, and they point the other way:

| | Who starts it | What the other side needs |
|---|---|---|
| File sharing (Settings › Network) | the handheld shares the card over SMB3 | a computer that mounts `\\<address>\banana` |
| Files › Add a server, Bshare | the handheld reaches out | an SMB/SFTP/FTP box, or LocalSend |
| **BananaFileManager** | **the handheld serves a page** | **only a browser — phones included** |

So this is the one for "someone hands me a phone and I need to put a ROM on the
card": no SMB client, no share password, no app on the phone, nothing to install
on the handheld every time. Uploads go up in 4 MB chunks and keep the offsets, so
closing the page on a 3 GB file and opening it again offers to carry on.

## Start and stop

The Store's tile opens BananaFileManager's on-screen menu: service state, every
address and a QR code to scan. **A** starts or stops the browser server, **Y**
toggles the sleep guard (popup when enabled, auto-off after 10 minutes without
activity or transfers, like the web page), **B** exits. On dual-screen handhelds
the bottom touch screen is a HUD: a clock while idle, live upload progress
(name, percent, speed, ETA) while a browser transfers, with touch buttons to
pause, resume from the breakpoint and cancel (tap twice). From a shell:

```sh
sh launch.sh              # the on-device menu (starts/stops the server from it)
sh start.sh               # start the server only
sh stop.sh                # stop it
```

It serves two roots, the same ones the card always has: card 1 (`/data`) and card
2 (`/run/sd2`, when one is inserted).

## Ports

- `8080` plain HTTP: the one to use. No certificate warning, and 30–40% faster
  than TLS on this CPU.
- `8443` HTTPS: on when a certificate is in `data/cert/cert.pem` and `key.pem`,
  which the first start makes with `openssl` if the image carries it. Put your own
  pair there and restart to use it instead; the browser warns once about the
  self-signing (Advanced › Proceed).

## What an update keeps

`data/` holds the certificate, the log and the pid file, and an update leaves it
alone. Files you move into the card are untouched by anything here.

## No password

There is no login unless you set `USER` and `PASSWORD` at the top of
`BananaFileManager.py` and restart. Use it on your own network only: this is a page
that writes to the card, and it has no idea who is asking.

MIT. The Chinese edition and the standalone installer are in
[the project's repository](https://github.com/acggxx/BananaFileManager).
