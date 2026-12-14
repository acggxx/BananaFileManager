#!/usr/bin/env python3
"""A file server in the browser (stdlib only, no dependencies): BananaOS handhelds
and plain Linux both run it.

On plain Linux `python3 BananaFileManager.py` serves your home folder as-is; point
it somewhere else with
    BFM_ROOTS="home=/srv,usb=/mnt/disk" python3 BananaFileManager.py
    BFM_PORT=8080 BFM_HTTPS_PORT=0 BFM_USER=me BFM_PASSWORD=secret ...
(BFM_HTTPS_PORT=0 turns the HTTPS port off; with no BFM_USER/PASSWORD the page just
opens.)

On a handheld:

Start it from the Store's tile (or `sh launch.sh` in this folder), then open
http://<handheld-ip>:8080/ on a phone or a computer on the same Wi-Fi. Uploads go
up in 4 MB chunks and pick up where they stopped if the page is closed.

https://<handheld-ip>:8443/ is there when a certificate can be made: the first
start writes a self-signed one with openssl into data/cert, so no private key
ships in the package. Without openssl the plain port is the only one and nothing
else changes. The certificate looks unsafe to a browser: Advanced > Proceed.

Features: browse, download, upload (multi-select), delete, rename, make folder.
Two roots to switch between: card 1 (/data) and card 2 (/run/sd2, only when inserted).
Rows sort by name, size or modified time (folders stay on top), and several can be
ticked off for one ZIP download, or for one copy, move or delete.
"""
import os
import sys
import ssl
import io
import html
import json
import re
import signal
import struct
import threading
import time
import zlib
import traceback
import subprocess
import shutil
import socket
import mimetypes
import http.server
import urllib.parse
from http import HTTPStatus

# ---------- config ----------
# both ports can be moved with the environment: BFM_PORT (plain),
# BFM_HTTPS_PORT (TLS; 0 = do not open it at all)
PORT = int(os.environ.get("BFM_HTTPS_PORT") or 8443)
HTTP_PORT = int(os.environ.get("BFM_PORT") or 8080)  #  plain HTTP: 30-40% faster on a LAN (no TLS)
# Where the certificate, the log and the pid file live. The Store's package sets
# BFM_DIR to its data/ folder, which an update leaves alone; a plain checkout keeps
# them beside this file, the way an installed copy always has.
SELF_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_DIR = os.environ.get("BFM_DIR") or SELF_DIR
CERT_DIR = os.path.join(STATE_DIR, "cert")
CERT = os.path.join(CERT_DIR, "cert.pem")
KEY = os.path.join(CERT_DIR, "key.pem")
# Roots: the handheld's two cards by default. On plain Linux override with
#   BFM_ROOTS="home=/home/me,usb=/mnt/disk"
# A bare path uses its last segment as the name. When neither card exists (not a
# handheld) it falls back to the home folder, so `python3 BananaFileManager.py`
# works anywhere without arguments.
def env_roots():
    spec = os.environ.get("BFM_ROOTS", "").strip()
    if spec:
        out = []
        for i, item in enumerate(spec.split(",")):
            item = item.strip()
            if not item:
                continue
            label, sep, path = item.partition("=")
            if not sep:                       # path only: name from its tail
                label, path = "", label
            label = label.strip() or os.path.basename(path.rstrip("/")) or path
            out.append(("r%d" % (i + 1), label, path.strip()))
        return out
    cards = [("card1", "Card 1 /data", "/data"), ("card2", "Card 2 /run/sd2", "/run/sd2")]
    if any(os.path.isdir(p) for _, _, p in cards):
        return cards
    home = os.path.expanduser("~")
    return [("home", os.path.basename(home) or "home", home)]


ROOTS = env_roots()
#  login (leave empty to skip auth: just open the page). On a Linux box on the LAN
#  setting one is a good idea: BFM_USER=me BFM_PASSWORD=secret
USER = os.environ.get("BFM_USER", "")
PASSWORD = os.environ.get("BFM_PASSWORD", "")
MAX_UPLOAD = 4 * 1024 * 1024 * 1024  # 4 GB
CHUNK_MAX = 16 * 1024 * 1024        # max bytes per chunk (the front end sends 4 MB)
CHUNK_READ = 256 * 1024             # read block size when writing a chunk to disk

SESSIONS = {}  # token -> (user, last_seen)


def root_path(key):
    for k, _, p in ROOTS:
        if k == key and os.path.isdir(p):
            return os.path.realpath(p)
    return None


def real_path(root_key, rel):
    """Map a relative URL path onto an absolute one safely, blocking path traversal."""
    base = root_path(root_key)
    if base is None:
        return None
    rel = urllib.parse.unquote(rel or "").lstrip("/")
    p = os.path.realpath(os.path.join(base, rel))
    if p != base and not p.startswith(base + os.sep):
        return None
    return p


def human_size(n):
    for u in ("B", "K", "M", "G", "T"):
        if n < 1024:
            return "%.0f%s" % (n, u)
        n /= 1024.0
    return "%.1fT" % n


def parent_rel(rel):
    parts = [x for x in rel.split("/") if x]
    return "/".join(parts[:-1])


# ---------- search: match names under the current dir (subdirs included) ----------
SEARCH_LIMIT = 400        # max hits returned
SEARCH_SCAN_MAX = 200000  # stop after this many entries so a huge card cannot hang us
SEARCH_BUDGET = 8.0       # seconds; on timeout return what was found so far


def search_tree(root_key, rel, kw, limit=SEARCH_LIMIT, budget=SEARCH_BUDGET):
    """No symlink following, never leaves the card; names only, file contents never read."""
    base = real_path(root_key, rel)
    if base is None or not os.path.isdir(base):
        return None
    kwl = kw.lower()
    hits = []
    scanned = 0
    truncated = False
    t0 = time.monotonic()
    stack = [(base, rel.strip("/"))]
    while stack:
        if time.monotonic() - t0 > budget:
            truncated = True
            break
        d, drel = stack.pop()
        try:
            it = os.scandir(d)
        except OSError:
            continue
        with it:
            for e in it:
                scanned += 1
                if scanned > SEARCH_SCAN_MAX:
                    truncated = True
                    break
                name = e.name
                if name.endswith(".part"):      # .part is a resume cache, not a real file
                    continue
                try:
                    is_dir = e.is_dir(follow_symlinks=False)
                except OSError:
                    is_dir = False
                if kwl in name.lower():
                    size = 0
                    mtime = ""
                    if not is_dir:
                        try:
                            stt = e.stat(follow_symlinks=False)
                            size = stt.st_size
                            mtime = time.strftime("%m-%d %H:%M", time.localtime(stt.st_mtime))
                        except OSError:
                            pass
                    hits.append({"n": name, "p": drel, "d": 1 if is_dir else 0,
                                 "s": size, "t": mtime})
                    if len(hits) >= limit:
                        truncated = True
                        break
                if is_dir:
                    stack.append((e.path, (drel + "/" + name).lstrip("/")))
        if truncated:
            break
    hits.sort(key=lambda x: (0 if x["n"].lower() == kwl else
                             1 if x["n"].lower().startswith(kwl) else 2,
                             0 if x["d"] else 1,
                             x["p"].count("/"), x["n"].lower()))
    return {"ok": True, "q": kw, "base": rel, "items": hits,
            "scanned": scanned, "truncated": truncated,
            "ms": int((time.monotonic() - t0) * 1000)}


# ---------- upload: streaming multipart parser (flat memory, never buffers the file) ----------
def _mp_filename(head):
    h = head.decode("utf-8", "replace")
    m = re.search(r"filename\*=UTF-8''([^\r\n;]+)", h)
    if m:
        return urllib.parse.unquote(m.group(1))
    m = re.search(r'filename="([^"]+)"', h)
    if m:
        return m.group(1)
    return None


def _unique_name(dest_dir, name):
    """Pokemon.nds -> Pokemon (1).nds / (2) ... pick a name nobody has taken yet."""
    base, ext = os.path.splitext(name)
    for i in range(1, 10000):
        cand = "%s (%d)%s" % (base, i, ext)
        full = os.path.join(dest_dir, cand)
        if not os.path.exists(full) and not os.path.exists(full + ".part"):
            return cand
    return "%s (%d)%s" % (base, int(time.time()), ext)


def _safe_basename(raw):
    n = os.path.basename((raw or "").replace("\\", "/")).strip()
    if not n or n in (".", "..") or "\x00" in n:
        return None
    return n


def _part_size(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def up_begin(dest_dir, name, size, mode="replace", resume=False):
    """Start a chunked upload: settle the final name, keep any existing .part to resume.

    Returns (name, have). have is the byte count already on disk; the front end resumes there.
    """
    dest = os.path.join(dest_dir, name)
    if os.path.isdir(dest) or (mode == "keep" and os.path.exists(dest)):
        name = _unique_name(dest_dir, name)
        dest = os.path.join(dest_dir, name)
    part = dest + ".part"
    have = _part_size(part)
    # resume only when asked to and the existing .part is no longer than the file
    if resume and have <= size:
        if not os.path.exists(part):
            open(part, "wb").close()
        return name, have
    with open(part, "wb"):
        pass
    return name, 0


def up_chunk(part, fp, length, off):
    """Append this chunk to the .part file. Returns the byte count now on disk."""
    if _part_size(part) != off:
        return _part_size(part), False
    got = 0
    with open(part, "ab") as f:
        remain = length
        while remain > 0:
            d = fp.read(min(CHUNK_READ, remain))
            if not d:
                break
            f.write(d)
            got += len(d)
            remain -= len(d)
        f.flush()
    return off + got, got == length


def stream_multipart(fp, length, boundary, dest_dir, mode="replace", chunk=256 * 1024):
    """Write to disk as data arrives, never holding the upload in memory.

    Returns the saved names. Bytes land in xxx.part first and the file is renamed at the end,
    so an interrupted upload never leaves a half-written file under its real name.
    """
    sep = b"--" + boundary
    delim = b"\r\n" + sep
    keep = len(delim) + 8          # so a delimiter cannot be split across chunk boundaries
    buf = b""
    remain = length
    saved = []

    def pull():
        nonlocal buf, remain
        if remain <= 0:
            return False
        d = fp.read(min(chunk, remain))
        if not d:
            remain = 0
            return False
        remain -= len(d)
        buf += d
        return True

    # align to just past the first delimiter
    while True:
        i = buf.find(sep)
        if i >= 0:
            buf = buf[i + len(sep):]
            break
        if len(buf) >= len(sep):
            buf = buf[-(len(sep) - 1):]
        if not pull():
            return saved

    while True:
        while len(buf) < 2:
            if not pull():
                return saved
        if buf[:2] == b"--":           # closing marker
            return saved
        if buf[:2] == b"\r\n":
            buf = buf[2:]
        while b"\r\n\r\n" not in buf:   # read until the part headers end
            if not pull() or len(buf) > 64 * 1024:
                return saved
        head, _, buf = buf.partition(b"\r\n\r\n")

        name = _mp_filename(head)
        dest = part = f = None
        if name:
            name = os.path.basename(name.replace("\\", "/"))
            if name:
                dest = os.path.join(dest_dir, name)
                # keep: rename to xxx (1).ext on conflicts; replace: overwrite in place
                if os.path.exists(dest) and (mode == "keep" or os.path.isdir(dest)):
                    name = _unique_name(dest_dir, name)
                    dest = os.path.join(dest_dir, name)
                part = dest + ".part"
                try:
                    f = open(part, "wb")
                except OSError:
                    part = f = None
                    name = None

        aborted = False
        while True:                     # copy until the next delimiter arrives
            i = buf.find(delim)
            if i >= 0:
                if f:
                    f.write(buf[:i])
                buf = buf[i + len(delim):]
                break
            if len(buf) > keep:
                n = len(buf) - keep
                if f:
                    f.write(buf[:n])
                buf = buf[n:]
            if not pull():
                aborted = True
                break

        if f:
            try:
                f.close()
            except Exception:
                pass
        if aborted:
            if part:
                try:
                    os.remove(part)
                except OSError:
                    pass
            return saved
        if part:
            try:
                os.replace(part, dest)
                saved.append(name)
            except OSError:
                try:
                    os.remove(part)
                except OSError:
                    pass


# ---------- folder download (streaming ZIP64, stdlib only, no temp space) ----------
def _dos_time(ts):
    t = time.localtime(ts)
    return (((t.tm_hour << 11) | (t.tm_min << 5) | (t.tm_sec // 2)),
            (((t.tm_year - 1980) << 9) | (t.tm_mon << 5) | t.tm_mday))


def zip_total(items):
    """Byte count the writer below will produce for these items: it doubles as Content-Length."""
    total = 0
    for arc, _, size, _ in items:
        nl = len(arc.encode("utf-8"))
        total += 30 + nl + 20 + size + 24   # local header + data + data descriptor
        total += 46 + nl + 28               # central directory entry
    total += 56 + 20 + 22                   # ZIP64 trailer + locator + classic trailer
    return total


def zip_plan(base):
    """Walk the tree and return (items, total_len).
    item = (arcname, abspath_or_None, size, mtime); abspath is None for directory entries.
    total_len matches the output byte count exactly, so it works as Content-Length."""
    parent = os.path.dirname(base.rstrip("/"))
    items = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames.sort()
        for fn in sorted(filenames):
            if fn.endswith(".part"):     # never pack resume caches into the zip
                continue
            fp = os.path.join(dirpath, fn)
            try:
                stt = os.stat(fp)
            except OSError:
                continue
            if not os.path.isfile(fp):
                continue
            arc = os.path.relpath(fp, parent).replace(os.sep, "/")
            items.append((arc, fp, stt.st_size, stt.st_mtime))
        # empty directories need an entry too, or they vanish when unzipping
        if not filenames and not dirnames:
            arc = os.path.relpath(dirpath, parent).replace(os.sep, "/") + "/"
            try:
                mt = os.stat(dirpath).st_mtime
            except OSError:
                mt = time.time()
            items.append((arc, None, 0, mt))
    return items, zip_total(items)


def zip_plan_many(bases):
    """One archive for several selected files and folders, each at the top level under its
    own name (a folder keeps its tree). Resume caches never go in."""
    items = []
    for base in bases:
        base = base.rstrip("/")
        if os.path.isdir(base):
            sub, _ = zip_plan(base)
        elif os.path.isfile(base) and not base.endswith(".part"):
            try:
                stt = os.stat(base)
            except OSError:
                continue
            sub = [(os.path.basename(base), base, stt.st_size, stt.st_mtime)]
        else:
            continue
        items.extend(sub)
    return items, zip_total(items)


def zip_write(out, items):
    """Stream items out as ZIP64 in store mode (no compression), reading as it sends."""
    pos = 0
    central = []

    def emit(b):
        nonlocal pos
        out.write(b)
        pos += len(b)

    for arc, fp, size, mt in items:
        nb = arc.encode("utf-8")
        tm, dt = _dos_time(mt)
        extra = struct.pack("<HHQQ", 1, 16, size, size)   # ZIP64: original size / compressed size
        off = pos
        emit(struct.pack("<IHHHHHIIIHH", 0x04034B50, 45, 0x0808, 0, tm, dt,
                         0, 0xFFFFFFFF, 0xFFFFFFFF, len(nb), len(extra)))
        emit(nb)
        emit(extra)
        crc = 0
        if fp:
            # send exactly size bytes: a file that grows meanwhile (a log, say)
            # would break Content-Length and truncate the client; pad with zeros if it shrinks.
            remain = size
            with open(fp, "rb") as f:
                while remain > 0:
                    b = f.read(min(256 * 1024, remain))
                    if not b:
                        b = b"\x00" * remain
                    remain -= len(b)
                    crc = zlib.crc32(b, crc)
                    emit(b)
        emit(struct.pack("<IIQQ", 0x08074B50, crc & 0xFFFFFFFF, size, size))
        central.append((nb, tm, dt, crc & 0xFFFFFFFF, size, off))

    cd_start = pos
    for nb, tm, dt, crc, size, off in central:
        extra = struct.pack("<HHQQQ", 1, 24, size, size, off)
        emit(struct.pack("<IHHHHHHIIIHHHHHII", 0x02014B50, 45 | (3 << 8), 45,
                         0x0808, 0, tm, dt, crc, 0xFFFFFFFF, 0xFFFFFFFF,
                         len(nb), len(extra), 0, 0, 0, 0o100644 << 16, 0xFFFFFFFF))
        emit(nb)
        emit(extra)
    cd_size = pos - cd_start

    z64_off = pos
    emit(struct.pack("<IQHHIIQQQQ", 0x06064B50, 44, 45, 45, 0, 0,
                     len(central), len(central), cd_size, cd_start))
    emit(struct.pack("<IIQI", 0x07064B50, 0, z64_off, 1))
    emit(struct.pack("<IHHHHIIH", 0x06054B50, 0, 0, 0xFFFF, 0xFFFF,
                     0xFFFFFFFF, 0xFFFFFFFF, 0))


# ---------- copy / move (done on the device, data never crosses the browser) ----------
def _unique_path(full):
    """Fall back to name (1).ext when dest already exists."""
    d, name = os.path.split(full)
    base, ext = os.path.splitext(name)
    for i in range(1, 10000):
        cand = os.path.join(d, "%s (%d)%s" % (base, i, ext))
        if not os.path.exists(cand):
            return cand
    return os.path.join(d, "%s (%d)%s" % (base, int(time.time()), ext))


def _copy_file(src, dst):
    with open(src, "rb") as fi, open(dst, "wb") as fo:
        shutil.copyfileobj(fi, fo, 1024 * 1024)
    try:
        shutil.copystat(src, dst)  # cards are FAT32/exFAT: mode bits may not stick, ignore that
    except OSError:
        pass


def _copy_tree(src, dst):
    """Recursive copy. Not shutil.copytree: copystat fails on FAT cards and aborts halfway."""
    os.makedirs(dst, exist_ok=True)
    for entry in os.scandir(src):
        s, d = entry.path, os.path.join(dst, entry.name)
        try:
            if entry.is_dir(follow_symlinks=False):
                _copy_tree(s, d)
            elif entry.is_file(follow_symlinks=False):
                _copy_file(s, d)
        except OSError:
            continue  # skip a single bad file instead of throwing the whole copy away


def transfer(src, dest_dir, move=False):
    """Move src (file or folder) into dest_dir, renaming to xxx (1) on conflict. Returns the name."""
    name = os.path.basename(src.rstrip(os.sep))
    dest = os.path.join(dest_dir, name)
    if os.path.exists(dest) or os.path.exists(dest + ".part"):
        dest = _unique_path(dest)
    is_dir = os.path.isdir(src)
    if move:
        try:
            os.rename(src, dest)  # same partition: a rename, nothing copied
            return os.path.basename(dest)
        except OSError:
            pass  # cross-partition (card 1 <-> card 2): fall back to copy + delete
    if is_dir:
        _copy_tree(src, dest)
    else:
        _copy_file(src, dest)
    if move:
        if is_dir:
            shutil.rmtree(src)
        else:
            os.remove(src)
    return os.path.basename(dest)


# ---------- login ----------
def check_auth(handler):
    """True means authenticated. Both the cookie and Basic Auth are accepted."""
    if not USER and not PASSWORD:
        return True  # no user/password configured -> no login needed
    cookie = handler.headers.get("Cookie", "")
    for part in cookie.split(";"):
        part = part.strip()
        if part.startswith("session="):
            tok = part.split("=", 1)[1]
            if tok in SESSIONS:
                SESSIONS[tok] = (SESSIONS[tok][0], __import__("time").time())
                return True
    auth = handler.headers.get("Authorization", "")
    if auth.startswith("Basic "):
        import base64
        try:
            u, p = base64.b64decode(auth[6:]).decode().split(":", 1)
            if u == USER and p == PASSWORD:
                return True
        except Exception:
            pass
    return False


def ask_auth(handler):
    handler.send_response(401)
    handler.send_header("WWW-Authenticate", 'Basic realm="BananaFileManager"')
    handler.send_header("Content-Type", "text/html; charset=utf-8")
    handler.end_headers()
    handler.wfile.write(b"<h1>401 Unauthorized</h1>")


# ---------- pages ----------
def local_addresses():
    """Every reachable IPv4 address (handheld Python lacks getifaddrs, so shell out to ip)."""
    out = []
    try:
        txt = subprocess.run(["ip", "-4", "addr"], capture_output=True, text=True, timeout=2).stdout
        for line in txt.splitlines():
            m = re.search(r"inet\s+([0-9.]+)/", line)
            if m and not m.group(1).startswith("127."):
                out.append(m.group(1))
    except Exception:
        pass
    if not out:
        # minimal distros (Alpine and friends) have no `ip`: ask the default route
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            if ip and not ip.startswith("127."):
                out.append(ip)
        except Exception:
            pass
    return sorted(set(out))


def render_index(root_key, rel, entries, msg="", app=False):
    roots_html = ""
    for k, label, p in ROOTS:
        if not os.path.isdir(p):
            label += " (not inserted)"
        cls = " active" if k == root_key else ""
        roots_html += '<a class="root%s" href="/?root=%s&p=">%s</a>' % (cls, k, html.escape(label))

    parts = [x for x in rel.split("/") if x]
    crumbs = ['<a href="/?root=%s&p=">Root</a>' % root_key]
    acc = ""
    for part in parts:
        acc = (acc + "/" + part).lstrip("/")
        crumbs.append('<a href="/?root=%s&p=%s">%s</a>' % (
            root_key, urllib.parse.quote(acc), html.escape(part)))
    crumbs = '<span class="sep">/</span>'.join(crumbs)

    rows = ""
    if rel:
        up = parent_rel(rel)
        rows += ('<tr class="up"><td class="s"></td><td><a href="/?root=%s&p=%s">📁 ..</a></td>'
                 '<td></td><td></td><td></td></tr>'
                 % (root_key, urllib.parse.quote(up)))
    for name, is_dir, size, mtime, mtime_raw in entries:
        q = urllib.parse.quote(name)
        full = (rel + "/" + name).lstrip("/")
        qfull = urllib.parse.quote(full)
        if is_dir:
            icon, link, size_s = "📁", '/?root=%s&p=%s' % (root_key, qfull), "—"
        else:
            icon, link, size_s = "📄", '/dl?root=%s&p=%s' % (root_key, qfull), human_size(size)
        jsfull = html.escape(qfull).replace("'", "\\'")
        dl = '/dl?root=%s&p=%s' % (root_key, qfull)
        dltip = "Download as zip" if is_dir else "Download file"
        rows += ('<tr data-p="%s" data-n="%s" data-s="%d" data-t="%d" data-d="%d">'
                 '<td class="s"><input type="checkbox" class="ck" title="Select this one" onclick="pick(this)"></td>'
                 '<td><span class="ico">%s</span><a href="%s">%s</a></td>'
                 '<td class="size">%s</td><td class="date">%s</td>'
                 '<td class="ops">'
                 '<button class="opc" onclick="clipSel(\'copy\',\'%s\')" title="Copy, then open the target folder and click Paste">Copy</button>'
                 '<button class="opc" onclick="clipSel(\'move\',\'%s\')" title="Move (cut), then open the target folder and click Paste">Move</button>'
                 '<a class="btn" href="%s" title="%s">⬇ Download</a>'
                 '<button onclick="rn(\'%s\')">Rename</button> '
                 '<button class="del" onclick="del_(\'%s\')">Delete</button></td></tr>'
                 % (qfull, qfull, 0 if is_dir else size, int(mtime_raw), 1 if is_dir else 0,
                    icon, link, html.escape(name), size_s, mtime,
                    jsfull, jsfull, dl, dltip, jsfull, jsfull))

    msg_html = ('<div class="msg">%s</div>' % html.escape(msg)) if msg else ""
    addrs = local_addresses()
    http_html = "".join(
        '<span class="addr" title="Click to copy · plain HTTP is faster" onclick="cp(this)">http://%s:%d/</span>'
        % (a, HTTP_PORT) for a in addrs)
    https_html = "".join(
        '<span class="addr" title="Click to copy · encrypted" onclick="cp(this)">https://%s:%d/</span>'
        % (a, PORT) for a in addrs) if PORT else ""
    addr_html = (http_html + https_html) or "<span class='hint'>(no network detected)</span>"
    share_html = ('<div class="share"><b>📡 Share address</b> (click to copy; send it to anyone to let them in)<br>%s'
                  '<div class="hint">%s</div></div>' % (addr_html, (
                      'The <b>http://</b> one is faster (no TLS overhead); '
                      'the first <b>https://</b> visit shows a certificate warning → Advanced → Proceed.'
                      if PORT else
                      'Plain HTTP only (BFM_HTTPS_PORT=0); on a LAN the one address is all you need.')))
    tpl = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>BananaFileManager</title><script>try{if(localStorage.getItem('bfm_theme')==='1')
 document.documentElement.className='dark'}catch(e){}</script><style>
*{box-sizing:border-box}body{margin:0;font:14px -apple-system,system-ui,sans-serif;background:#f5f6f8;color:#222}
header{background:#1b1f24;color:#fff;padding:10px 16px;display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header h1{font-size:16px;margin:0 12px 0 0}.root{color:#9fb4c9;text-decoration:none;padding:5px 10px;border-radius:5px}
.root.active{background:#3a7bd5;color:#fff}.logout{margin-left:auto;color:#9fb4c9}
main{max-width:1100px;margin:20px auto;padding:0 16px}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0;align-items:center}
.bar input,.bar button{padding:7px 10px;font-size:13px;border:1px solid #ccd2da;border-radius:5px;background:#fff}
.bar button{cursor:pointer;background:#eef2f6}.bar button.go{background:#3a7bd5;color:#fff;border-color:#3a7bd5}
.bar button.off{color:#aab4bf;background:#f4f6f8;border-color:#e3e8ed;cursor:not-allowed}
.bar .clipinfo{font-size:12px;color:#7a8fa6}
.bar.sbar{margin-top:-4px}
.bar.sbar #sq{flex:1 1 220px;min-width:150px}
.bar.sbar .cb{display:inline-flex;align-items:center;gap:5px;font-size:12px;color:#5a6a7a;cursor:pointer;white-space:nowrap}
.sres{display:none;margin:6px 0 0}
.sres.on{display:block}
.sres-hd{font-size:12.5px;color:#5a6a7a;margin:8px 2px;line-height:1.75}
.sres-hd b{color:#1a4d80}
.sres-hd .x{float:right;font-size:12px;color:#7a8fa6;text-decoration:none}
.sres-hd .x:hover{color:#3a7bd5;text-decoration:underline}
.sres table mark{background:#ffe9a8;color:inherit;border-radius:2px;padding:0 1px}
td.path{color:#7a8fa6;font-size:12px;max-width:300px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
/* touch screens (phone / tablet / handheld): controls at least 40px tall, one card per file */
#mbar{display:none}
.upbtns{display:contents}
@media (hover:none){a,button,td a.btn{-webkit-tap-highlight-color:rgba(58,123,213,.18)}}
@media (max-width:760px){
 body{font-size:15px;-webkit-text-size-adjust:100%}
 header{position:sticky;top:0;z-index:60;padding:8px 12px;gap:8px}
 header h1{font-size:15px;margin-right:4px}
 .root{padding:9px 12px;font-size:14px}
 header .wk{padding:9px 12px;font-size:13px;margin-left:0}
 main{margin:12px auto 92px;padding:0 10px}
 .share{padding:10px 12px;font-size:12.5px;line-height:1.6}
 .share .hint{display:none}
 .bar{gap:8px;margin:10px 0}
 .bar input,.bar button{padding:10px 12px;font-size:14px;min-height:44px;border-radius:8px}
 .bar input#nd{flex:1 1 120px;min-width:100px}
 .bar .droptip,.bar .clipinfo{display:none}
 #sq{font-size:15px}
 .crumb{white-space:nowrap;overflow-x:auto;-webkit-overflow-scrolling:touch;padding-bottom:2px;font-size:13px}
 main>table{display:block;width:100%;background:transparent;box-shadow:none;border-radius:0}
 main>table thead{display:none}
 main>table tbody,main>table tr,main>table td{display:block}
 main>table tr{background:#fff;border:1px solid #e6ebf1;border-radius:12px;padding:11px 12px 9px;margin-bottom:10px}
 main>table td{border:0;padding:0}
 main>table td:nth-child(2){font-size:15.5px;line-height:1.45;word-break:break-all}
 main>table td.size,main>table td.date{display:inline-block;font-size:12px;color:#8b9aab;margin:3px 12px 0 0}
 main>table td.ops{display:flex;flex-wrap:wrap;gap:8px;margin-top:9px;white-space:normal;text-align:left}
 main>table td.ops button,main>table td.ops a.btn{flex:1 1 auto;min-height:40px;padding:9px 10px;font-size:13.5px;
  border-radius:9px;text-align:center;margin:0;line-height:20px}
 main>table td.ops button.opc{flex:0 1 auto;min-width:64px}
 #mbar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:80;background:#fff;
  border-top:1px solid #e2e8ef;padding:8px 10px calc(8px + env(safe-area-inset-bottom));gap:8px;
  box-shadow:0 -4px 16px #0001}
 #mbar button{flex:1;min-height:48px;font-size:14.5px;border:1px solid #ccd2da;border-radius:11px;
  background:#fff;color:#1a4d80;cursor:pointer;font-weight:500}
 #mbar button.pri{background:#3a7bd5;border-color:#3a7bd5;color:#fff}
 #mbar button.off{color:#aab4bf;background:#f4f6f8;border-color:#e3e8ed}
 #mbar button:active{transform:scale(.985)}
 .upbtns{display:none}
 .roots2{display:none}
}
html.dark main>table tr{background:#1a212a;border-color:#2c3642}
html.dark #mbar{background:#141a21;border-top-color:#28313c;box-shadow:0 -4px 16px #0006}
html.dark #mbar button{background:#232c37;border-color:#33404e;color:#cfe0f2}
html.dark #mbar button.pri{background:#3a7bd5;border-color:#3a7bd5;color:#fff}
html.dark #mbar button.off{background:#191f27;color:#5c6a7a;border-color:#28313c}

/* narrow screens (phone / handheld held upright): search hits become one card each */
@media (max-width:720px){
 #sres .sres-hd{font-size:12px}
 #sres table,#sres tbody,#sres tr,#sres td{display:block}
 #sres thead{display:none}
 #sres tbody tr{background:#fff;border:1px solid #e6ebf1;border-radius:8px;padding:8px 10px 4px;margin-bottom:8px}
 #sres td{border:0;padding:0}
 #sres td:first-child{font-size:13.5px;margin-bottom:2px}
 #sres td.path{max-width:100%;white-space:normal;word-break:break-all;font-size:11.5px;color:#8b9aab;margin-bottom:3px}
 #sres td.size,#sres td.date{display:inline-block;font-size:11.5px;color:#8b9aab;margin-right:10px}
 #sres td.ops{white-space:normal;text-align:left;margin-top:6px;padding-bottom:4px}
 html.dark #sres tbody tr{background:#1a212a;border-color:#2c3642}
}
.droptip{color:#8a97a6;font-size:12px}
.crumb{color:#555;word-break:break-all;margin:10px 0}.crumb a{color:#2c6fbd;text-decoration:none}.sep{margin:0 5px;color:#aaa}
table{width:100%;border-collapse:collapse;background:#fff;border-radius:8px;overflow:hidden;box-shadow:0 1px 3px #0001}
th,td{padding:9px 12px;text-align:left;border-bottom:1px solid #eef0f3}th{background:#f0f3f6;color:#555;font-weight:600}
td.size,td.date{color:#777;white-space:nowrap}.ico{margin-right:7px}td a{color:#1a4d80;text-decoration:none}
td a:hover{text-decoration:underline}.ops{white-space:nowrap;text-align:right}
td button{padding:3px 8px;font-size:12px;border:1px solid #ccd2da;background:#fff;border-radius:4px;cursor:pointer}
td a.btn{display:inline-block;padding:3px 8px;font-size:12px;border:1px solid #ccd2da;background:#fff;border-radius:4px;
 color:#1a4d80;text-decoration:none;margin-right:4px}
td a.btn:hover{background:#eaf2fb;border-color:#a9c6e5}
td button.opc{color:#5a6b7c}td button.opc:hover{background:#f2f6fa;border-color:#a9c6e5}
header .wk{margin-left:auto;background:#2b333c;color:#cfe0f2;border:1px solid #3d4a58;border-radius:6px;
 padding:5px 10px;font-size:12px;cursor:pointer;white-space:nowrap}
header .wk:hover{background:#36404c}header .wk.on{background:#1f6f3f;border-color:#2e8b52;color:#eafaf0}
header .wk.on:hover{background:#25804a}
header .wk.onwarn{background:#6b5010;border-color:#8a6a15;color:#ffe9b0}
header .wk.onwarn:hover{background:#7d5e13}
td button.del{color:#c0392b}.msg{background:#fff8e1;border:1px solid #ffe082;padding:9px 12px;border-radius:6px;margin:10px 0}
small{color:#888}
.share{background:#e8f4ff;border:1px solid #b9d9f5;border-radius:8px;padding:10px 14px;margin:12px 0}
.share b{color:#1a4d80}.share .addr{display:inline-block;background:#fff;border:1px solid #ccd2da;border-radius:5px;
 padding:4px 9px;margin:4px 6px 0 0;font-family:monospace;color:#0b4f8a;cursor:pointer;user-select:all}
.share .addr:hover{background:#f0f7ff}.share .hint{color:#557;font-size:12px;margin-top:6px}
#upbox{position:fixed;right:18px;bottom:18px;width:320px;background:#fff;border:1px solid #d6dde5;
 border-radius:10px;box-shadow:0 8px 28px #0002;padding:12px 14px 13px;font-size:13px;display:none;z-index:99}
#upbox .hd{display:flex;justify-content:space-between;align-items:center;font-weight:600;margin-bottom:8px;color:#333}
#upbox .pct{color:#3a7bd5;font-variant-numeric:tabular-nums}
#upbox .track{height:8px;background:#eef1f4;border-radius:5px;overflow:hidden;contain:paint}
#upbox .fill{height:100%;width:100%;transform:scaleX(0);transform-origin:left center;
 background:linear-gradient(90deg,#3a7bd5,#63abf0);border-radius:5px;
 transition:transform .18s linear;will-change:transform}
#upbox .fn{margin-top:8px;color:#444;font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#upbox .meta{display:flex;justify-content:space-between;color:#777;font-size:12px;margin-top:4px;
 font-variant-numeric:tabular-nums}
#upbox .spd{color:#3a7bd5;font-weight:600}
#upbox .acts{margin-top:10px;text-align:right;display:none}
#upbox .acts button{padding:4px 12px;margin-left:6px;font-size:12px;border:1px solid #9dc3ea;
 background:#fff;color:#1a4d80;border-radius:6px;cursor:pointer;min-width:84px}
#upbox .acts button:hover{background:#eaf2fb}
#upbox .acts #upcancel{border-color:#e0b4b4;color:#c0392b}
#upbox .acts #upcancel:hover{background:#fdf0f0}
#upbox .acts #upcancel.arm{background:#c0392b;border-color:#c0392b;color:#fff}
#upbox .acts #upcancel.arm:hover{background:#a93226}
#rsbox{position:fixed;inset:0;background:rgba(20,30,45,.45);display:none;align-items:center;
 justify-content:center;z-index:310}
#rsbox.on{display:flex}
#rsbox .rs{background:#fff;border-radius:12px;padding:20px 22px 16px;width:520px;max-width:92vw;
 box-shadow:0 18px 50px #0004}
#rsbox .rslist{max-height:46vh;overflow:auto;margin:4px 0 8px}
#rsbox .rli{border:1px solid #e4eaf1;border-radius:8px;padding:9px 11px;margin-bottom:8px;background:#fbfcfe}
#rsbox .rln{font-weight:600;font-size:13px;color:#1a2b3c;word-break:break-all}
#rsbox .rlinfo{font-size:12px;color:#66788a;margin-top:3px;line-height:1.6}
#rsbox .rlb{margin-top:8px;text-align:right}
#rsbox .rlb button{padding:4px 10px;margin-left:6px;font-size:12px;border:1px solid #ccd2da;
 background:#fff;border-radius:5px;cursor:pointer}
#rsbox .rlb button.pri{background:#3a7bd5;border-color:#3a7bd5;color:#fff}
#rsbox .rlb button.pri:hover{background:#2f6ac0}
#rsbox .rlb button.warn{color:#c0392b;border-color:#e6c3c3}
#rsbox .rsh{font-size:16px;font-weight:700;color:#1a2b3c;margin-bottom:10px}
#rsbox .rsn{font-family:monospace;background:#f4f7fa;border:1px solid #e2e8ef;border-radius:6px;
 padding:7px 10px;font-size:12px;color:#2b4a67;word-break:break-all;margin-bottom:10px}
#rsbox .rsq{font-size:13px;color:#5a6a7a;margin-bottom:8px;line-height:1.65}
#rsbox .rsb{text-align:right;margin-top:14px}
#rsbox .rsb button{padding:6px 16px;margin-left:8px;font-size:13px;border:1px solid #ccd2da;
 background:#fff;border-radius:6px;cursor:pointer}
#rsbox .rsb button.pri{background:#3a7bd5;border-color:#3a7bd5;color:#fff}
#rsbox .rsb button.pri:hover{background:#2f6ac0}
#rsbox .rsb button.warn{color:#c0392b;border-color:#e6c3c3}
#rsbox .rsb button.warn:hover{background:#fdf0f0}
#rsbox .rsl{text-align:right;font-size:12px;margin-top:10px}
#rsbox .rsl a{color:#7a8fa6;text-decoration:none}
#rsbox .rsl a:hover{color:#3a7bd5;text-decoration:underline}
#upbox.done{border-color:#bfe3c3}#upbox.done .fill{background:#43a047}#upbox.done .pct{color:#2e7d32}
#upbox.done .acts{display:none}
#upbox .note{margin-top:9px;padding-top:8px;border-top:1px dashed #e6ebf1;color:#7a8fa6;
 font-size:11px;line-height:1.5}
#upbox .uq{margin-top:9px;padding-top:8px;border-top:1px dashed #e6ebf1;display:none;
 max-height:136px;overflow:auto}
#upbox .qi{display:flex;align-items:baseline;gap:8px;font-size:12px;color:#4a5a6a;padding:2px 0}
#upbox .qi .qn{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#upbox .qi .qp{color:#7a8fa6;font-variant-numeric:tabular-nums;white-space:nowrap}
#upbox .qi.pz .qp{color:#c08a2b}
#cfbox{position:fixed;inset:0;background:rgba(20,30,45,.45);display:none;align-items:center;
 justify-content:center;z-index:300}
#cfbox.on{display:flex}
#cfbox .cf{background:#fff;border-radius:12px;padding:20px 22px 16px;width:400px;max-width:92vw;
 box-shadow:0 18px 50px #0004}
#cfbox .cfh{font-size:16px;font-weight:700;color:#1a2b3c;margin-bottom:10px}
#cfbox .cfn{font-family:monospace;background:#f4f7fa;border:1px solid #e2e8ef;border-radius:6px;
 padding:7px 10px;font-size:12px;color:#2b4a67;word-break:break-all;margin-bottom:12px}
#cfbox .cfq{font-size:13px;color:#5a6a7a;margin-bottom:8px}
#cfbox .cfx{display:block;font-size:12px;color:#5a6a7a;margin:10px 0 14px;cursor:pointer}
#cfbox .cfa{font-size:12px;margin:-6px 0 10px}
#cfbox .cfa a{color:#b0545a;text-decoration:none}
#cfbox .cfa a:hover{color:#c0392b;text-decoration:underline}
#cfbox .cfb{text-align:right}
#cfbox .cfb button{padding:6px 16px;margin-left:8px;font-size:13px;border:1px solid #ccd2da;
 background:#fff;border-radius:6px;cursor:pointer}
#cfbox .cfb button.pri{background:#3a7bd5;border-color:#3a7bd5;color:#fff}
#cfbox .cfb button.pri:hover{background:#2f6ac0}
#dropov{position:fixed;inset:0;background:rgba(58,123,213,.10);border:3px dashed #3a7bd5;display:none;
 align-items:center;justify-content:center;z-index:200}
#dropov.on{display:flex}
#dropov .box{background:#fff;border:1px solid #cfe0f2;border-radius:14px;padding:24px 34px;text-align:center;
 box-shadow:0 12px 40px #0003;color:#1a4d80;font-size:16px;font-weight:600;pointer-events:none}
#dropov .box small{display:block;margin-top:8px;color:#7a8fa6;font-weight:400;font-size:12px}
/* ---------- dark theme: html.dark is set by the inline script in head, before paint ---------- */
html.dark body{background:#12161c;color:#dfe6ee}
html.dark header{background:#0e1218}
html.dark .root.active{background:#2f6ac0}
html.dark .bar input,html.dark .bar button{background:#1e2731;border-color:#2f3a47;color:#dfe6ee}
html.dark .bar button{background:#222b36}
html.dark .bar button.go{background:#3a7bd5;border-color:#3a7bd5;color:#fff}
html.dark .bar button.off{background:#191f27;color:#5c6a7a;border-color:#28313c}
html.dark .bar .clipinfo{color:#7d8fa3}
html.dark table{background:#1a212a;box-shadow:none}
html.dark th{background:#222b36;color:#a9b7c6}
html.dark th,html.dark td{border-bottom-color:#28313c}
html.dark td.size,html.dark td.date{color:#8b9aab}
html.dark td a{color:#7fb2e5}
html.dark td a.btn,html.dark td button{background:#232c37;border-color:#33404e;color:#cfe0f2}
html.dark td a.btn{color:#9fc8f0}
html.dark td a.btn:hover,html.dark td button.opc:hover{background:#2b3746;border-color:#44586b}
html.dark td button.del{color:#ef8a80}
html.dark .crumb,.html.dark .crumb .sep{color:#93a3b5}
html.dark .crumb a{color:#7fb2e5}
html.dark .share{background:#18222e;border-color:#2b3a4a}
html.dark .share b{color:#9fc8f0}
html.dark .share .addr{background:#1e2833;border-color:#32404f;color:#a8cdf0}
html.dark .share .hint{color:#8b9aab}
html.dark .msg{background:#2b2718;border-color:#5a4c1f;color:#f0e0b8}
html.dark small,html.dark .droptip{color:#6f7f90}
html.dark header .wk{background:#1e2731;color:#cfe0f2;border-color:#33404e}
html.dark header .wk:hover{background:#27323e}
html.dark header .wk.on{background:#1f6f3f;border-color:#2e8b52;color:#eafaf0}
html.dark header .wk.onwarn{background:#4a3a0f;border-color:#6b5416;color:#ffe9b0}
html.dark #upbox{background:#1a212a;border-color:#2c3642;box-shadow:0 10px 30px #0007}
html.dark #upbox .hd{color:#dfe6ee}
html.dark #upbox .track{background:#232c37}
html.dark #upbox .fn{color:#c7d3df}
html.dark #upbox .meta{color:#8b9aab}
html.dark #upbox .note{color:#7d8fa3;border-top-color:#28313c}
html.dark #upbox .uq{border-top-color:#28313c}
html.dark #upbox .qi{color:#a9b7c6}
html.dark #upbox .acts button{background:#232c37;border-color:#34506b;color:#9fc8f0}
html.dark #upbox .acts #upcancel{border-color:#5a3a3a;color:#ef8a80}
html.dark #upbox .acts #upcancel.arm{background:#a93226;border-color:#a93226;color:#fff}
html.dark #rsbox,html.dark #cfbox{background:rgba(4,7,10,.62)}
html.dark #rsbox .rs,html.dark #cfbox .cf{background:#1a212a;box-shadow:0 18px 50px #0009}
html.dark #rsbox .rsh,html.dark #cfbox .cfh{color:#eaf0f6}
html.dark #rsbox .rli{background:#1e2731;border-color:#2f3a47}
html.dark #rsbox .rln{color:#eaf0f6}
html.dark #rsbox .rlinfo{color:#93a3b5}
html.dark #rsbox .rsq,html.dark #cfbox .cfq,html.dark #cfbox .cfx{color:#a9b7c6}
html.dark #rsbox .rsn,html.dark #cfbox .cfn{background:#131a22;border-color:#2c3642;color:#a8cdf0}
html.dark #rsbox .rlb button,html.dark #rsbox .rsb button,html.dark #cfbox .cfb button{
 background:#232c37;border-color:#33404e;color:#dfe6ee}
html.dark #rsbox .rlb button.pri,html.dark #rsbox .rsb button.pri,html.dark #cfbox .cfb button.pri{
 background:#3a7bd5;border-color:#3a7bd5;color:#fff}
html.dark #rsbox .rlb button.pri:hover,html.dark #cfbox .cfb button.pri:hover{background:#2f6ac0}
html.dark #rsbox .rlb button.warn,html.dark #rsbox .rsb button.warn{color:#ef8a80;border-color:#5a3a3a}
html.dark #rsbox .rsl a{color:#7d8fa3}
html.dark #cfbox .cfa a{color:#ef8a80}
html.dark #dropov{background:rgba(58,123,213,.16)}
html.dark #dropov .box{background:#1a212a;border-color:#32404f;color:#9fc8f0;box-shadow:0 12px 40px #0007}
html.dark #dropov .box small{color:#7d8fa3}
html.dark .sres-hd{color:#93a3b5}
html.dark .sres-hd b{color:#9fc8f0}
html.dark .sres-hd .x{color:#7d8fa3}
html.dark .sres table mark{background:#6b5416;color:#ffe9b0}
html.dark td.path{color:#8b9aab}
html.dark .bar.sbar .cb{color:#8b9aab}
/* sorting (click a header, or the picker on a phone) and multi-select for one ZIP / copy / move / delete */
th.sort{cursor:pointer;user-select:none;white-space:nowrap}
th.sort:hover,th.sort.on{color:#1a4d80}
th.sort.on[data-dir=asc]::after{content:" ▲";font-size:10px}
th.sort.on[data-dir=desc]::after{content:" ▼";font-size:10px}
th.s,td.s{width:34px;text-align:center;padding-left:8px;padding-right:4px}
td.s input.ck{width:17px;height:17px;cursor:pointer;vertical-align:-3px}
tr.picked{background:#eaf4ff}
tr.picked td{border-bottom-color:#d3e6fb}
html.dark tr.picked{background:#1d2c3d}
html.dark tr.picked td{border-bottom-color:#28425c}
html.dark th.sort:hover,html.dark th.sort.on{color:#9fc7ee}
.bar select{padding:7px 8px;font-size:13px;border:1px solid #ccd2da;border-radius:5px;background:#fff;color:#222}
.selbar{display:none;gap:8px;flex-wrap:wrap;align-items:center;margin:10px 0;padding:8px 10px;
 background:#eaf4ff;border:1px solid #b9d9f5;border-radius:8px}
.selbar.on{display:flex}
.selinfo{font-size:12.5px;color:#1a4d80;margin-right:auto}
.selbar button{padding:6px 10px;font-size:12.5px;border:1px solid #ccd2da;border-radius:5px;background:#fff;cursor:pointer}
.selbar button:hover{background:#f2f6fa;border-color:#a9c6e5}
.selbar button.del{color:#c0392b}
html.dark .selbar{background:#16222f;border-color:#28425c}
html.dark .selinfo{color:#9fc7ee}
html.dark .selbar button{background:#232c37;border-color:#33404e;color:#cfe0f2}
html.dark .bar select{background:#232c37;border-color:#33404e;color:#cfe0f2}
@media (max-width:760px){
 .bar select{min-height:44px;font-size:14px;border-radius:8px}
 main>table td.s{float:right;width:auto;margin:-2px -4px 0 8px;padding:0}
 main>table td.s input.ck{width:22px;height:22px;vertical-align:-5px}
 #selbar.on{position:fixed;left:0;right:0;bottom:0;z-index:81;margin:0;border:0;border-radius:0;
  border-top:1px solid #e2e8ef;padding:8px 10px calc(8px + env(safe-area-inset-bottom));
  background:#fff;box-shadow:0 -4px 16px #0001}
 #selbar button{flex:1 1 auto;min-height:44px;font-size:13.5px;border-radius:10px}
 #selinfo{width:100%;margin:0 0 2px}
 body.selmode #mbar{display:none}
 html.dark #selbar.on{background:#141a21;border-top-color:#28313c;box-shadow:0 -4px 16px #0006}
}
</style></head><body>
<header><h1>🍌 BananaFileManager</h1>@@ROOTS@@<button id="wk" class="wk"
 onclick="awakeToggle()" title="Keep this device (PC / phone) from idling into sleep or a lock screen; turns itself off after 10 minutes without uploads or file activity">☕ Sleep guard: off</button><button
 id="th" class="wk" onclick="themeToggle()" title="Switch between dark and light theme">🌙 Dark</button></header>
<main>
@@SHARE@@
<div class="bar roots2">@@ROOTS2@@</div>
<div class="crumb">@@CRUMBS@@</div>
@@MSG@@
<div class="bar"><span class="upbtns"><button onclick="document.getElementById('u').click()">⬆ Upload files</button>
<input id="u" type="file" multiple style="display:none" onchange="upload(this)">
<button onclick="document.getElementById('ud').click()">📁 Upload folder</button>
<input id="ud" type="file" multiple webkitdirectory directory style="display:none" onchange="uploadDir(this)"></span>
<input id="nd" placeholder="New folder name"><button onclick="mkdir()">New folder</button>
<button id="paste" class="off" disabled onclick="pasteClip()" title="Pick Copy or Move on a file first">📋 Paste</button>
<span id="clipinfo" class="clipinfo"></span>
<span id="st"></span><span class="droptip">or drag files / folders straight onto the page</span></div>
<div class="bar sbar">
<input id="sq" placeholder="🔍 Search file names… (all subdirs)" autocomplete="off"
 onkeydown="if(event.key==='Enter'){event.preventDefault();doSearch()}else if(event.key==='Escape'){sresClose()}">
<button class="go" onclick="doSearch()">Search</button>
<label class="cb" title="Tick to search from the top of the card; leave it off to search only this folder and below"><input
 type="checkbox" id="sall"> Whole card</label>
<span id="sst" class="clipinfo"></span>
<select id="sortsel" onchange="sortPick(this.value)" title="How to order this folder (folders stay on top either way)">
<option value="name:asc">Name A-Z</option>
<option value="name:desc">Name Z-A</option>
<option value="size:desc">Biggest first</option>
<option value="size:asc">Smallest first</option>
<option value="time:desc">Newest first</option>
<option value="time:asc">Oldest first</option>
</select></div>
<div id="sres" class="sres"></div>
<div id="selbar" class="selbar">
<span id="selinfo" class="selinfo"></span>
<button onclick="selZip()" title="Everything selected, in one ZIP">⬇ ZIP</button>
<button onclick="selCopy()" title="Copy the selected items: open the target folder, then Paste">Copy</button>
<button onclick="selMove()" title="Move the selected items: open the target folder, then Paste">Move</button>
<button class="del" onclick="selDel()" title="Delete everything selected">Delete</button>
<button onclick="selClear()" title="Clear the selection">Clear</button>
</div>
<table><thead><tr><th class="s"><input type="checkbox" id="ckall" title="Select everything in this folder" onclick="pickAll(this)"></th><th class="sort" data-k="name" onclick="sortBy('name')">Name</th><th class="sort" data-k="size" onclick="sortBy('size')">Size</th><th class="sort" data-k="time" onclick="sortBy('time')">Modified</th><th style="text-align:right">Actions</th></tr></thead>
<tbody>@@ROWS@@</tbody></table>
<p><small>On the first HTTPS visit click Advanced → Proceed · upload limit @@MAXUP@@ · roots: card1=/data, card2=/run/sd2</small></p>
</main>
<div id="mbar"><button class="pri" onclick="document.getElementById('u').click()">⬆ Upload files</button><button onclick="document.getElementById('ud').click()">📁 Folder</button><button id="mpaste" class="off" disabled onclick="pasteClip()">📋 Paste</button></div>
<iframe name="zipframe" id="zipframe" style="display:none" title="ZIP download"></iframe>
<div id="upbox">
  <div class="hd"><span id="upt">Uploading</span><span class="pct" id="uppct">0%</span></div>
  <div class="track"><div class="fill" id="upfill"></div></div>
  <div class="fn" id="upfn"></div>
  <div class="meta"><span id="upsize">0 B / 0 B</span><span class="spd" id="upspd">—</span></div>
  <div class="meta"><span id="upeta"></span><span id="upcnt"></span></div>
  <div id="uq" class="uq"></div>
  <div class="acts"><button id="uppause" onclick="togglePause()">⏸ Pause</button><button id="upcancel" onclick="cancelAll()">✕ Cancel upload</button></div>
  <div class="note" id="upnote">You can browse other folders while uploading; batches you add line up in a queue and go one after another. After a pause, click Resume to carry on</div>
</div>
<div id="cfbox"><div class="cf">
  <div class="cfh">⚠️ File already exists</div>
  <div class="cfn" id="cfname"></div>
  <div class="cfq">A file with this name is already in this folder. What should happen?</div>
  <label class="cfx"><input type="checkbox" id="cfall"> Use this choice for all remaining conflicts</label>
  <div class="cfa"><a href="#" onclick="cfAbort();return false">Abort the whole upload</a></div>
  <div class="cfb">
    <button onclick="cfDo('skip')">Skip this one</button>
    <button onclick="cfDo('keep')">Keep both (auto-rename)</button>
    <button class="pri" onclick="cfDo('replace')">Replace</button>
  </div>
</div></div>
<div id="rsbox"><div class="rs">
  <div class="q">
   <div class="rsh">⏸ Some uploads never finished</div>
   <div class="rslist" id="rslist"></div>
   <div class="rsq">Their resume caches are still on the device. Click Resume transfer and the system picker opens right away
    (folder picker for a folder job, multi-select for loose files), then it continues into the same target. Bytes already sent are not sent again.</div></div>
   <div class="rsb"><button class="warn" onclick="rsNoAll()">None of them, drop the caches</button></div>
   <div class="rsl"><a href="#" onclick="rsLater();return false">Later</a></div>
  </div>
</div></div>
<div id="dropov"><div class="box">📥 Drop to upload<small> to: <b id="dropdir">Root</b></small></div></div>
<script>
let R=@@ROOTJS@@, P=@@PATHJS@@;
const UB=document.getElementById('upbox');
/* progress bar elements are looked up once, so progress events never touch the DOM tree */
const UE={t:document.getElementById('upt'),pct:document.getElementById('uppct'),
 fill:document.getElementById('upfill'),fn:document.getElementById('upfn'),
 size:document.getElementById('upsize'),spd:document.getElementById('upspd'),
 eta:document.getElementById('upeta'),cnt:document.getElementById('upcnt'),
 acts:document.querySelector('#upbox .acts'),
 pause:document.getElementById('uppause'),
 cancel:document.getElementById('upcancel'),
 cf:document.getElementById('cfbox'),cfn:document.getElementById('cfname'),
 cfall:document.getElementById('cfall')};
const L={};   /* last value written to the DOM: skip untouched nodes, saving repaints */
function fmt(n){if(n<1024)return n.toFixed(0)+' B';if(n<1048576)return (n/1024).toFixed(1)+' KB';
 if(n<1073741824)return (n/1048576).toFixed(1)+' MB';return (n/1073741824).toFixed(2)+' GB'}
function upUI(o){
 if(o.title!=null&&o.title!==L.title){L.title=o.title;UE.t.textContent=o.title}
 if(o.pct!=null){let x=Math.max(0,Math.min(100,o.pct));
  let pt=Math.floor(x)+'%';if(pt!==L.pt){L.pt=pt;UE.pct.textContent=pt}
  let sx=(x/100).toFixed(3);if(sx!==L.sx){L.sx=sx;UE.fill.style.transform='scaleX('+sx+')'}}
 if(o.fn!=null&&o.fn!==L.fn){L.fn=o.fn;UE.fn.textContent=o.fn}
 if(o.size!=null&&o.size!==L.size){L.size=o.size;UE.size.textContent=o.size}
 if(o.spd!=null&&o.spd!==L.spd){L.spd=o.spd;UE.spd.textContent=o.spd}
 if(o.eta!=null&&o.eta!==L.eta){L.eta=o.eta;UE.eta.textContent=o.eta}
 if(o.cnt!=null&&o.cnt!==L.cnt){L.cnt=o.cnt;UE.cnt.textContent=o.cnt}}
function upload(inp){
 let fs=[...inp.files];if(!fs.length)return;inp.value='';
 /* resume has its own temporary picker input, this path only handles plain uploads */
 enqueue(fs.map(f=>({f:f,sub:''})))}
/* uploading a whole folder: webkitRelativePath looks like "photos/2024/a.jpg",
   and dropping the file name leaves the subfolders to create here */
function uploadDir(inp){
 let fs=[...inp.files];if(!fs.length)return;inp.value='';
 enqueue(fs.map(f=>{
  let r=f.webkitRelativePath||'';
  let a=r.split('/');a.pop();
  return {f:f,sub:a.join('/')}}))}
function ensureDirs(dirs,RB,BASE){
 if(!dirs.length)return Promise.resolve();
 let all=new Set();
 dirs.forEach(d=>{let a=d.split('/').filter(Boolean);
  for(let k=1;k<=a.length;k++)all.add(a.slice(0,k).join('/'))});
 let list=[...all].sort((a,b)=>a.split('/').length-b.split('/').length),chain=Promise.resolve();
 list.forEach(d=>{
  let a=d.split('/'),name=a.pop(),parent=a.join('/');
  let pr=parent?(BASE?BASE+'/'+parent:parent):BASE;
  chain=chain.then(()=>fetch('/mk?root='+encodeURIComponent(RB)+'&p='+encodeURIComponent(pr)
   +'&n='+encodeURIComponent(name)).catch(()=>{}))});
 return chain}
function lsNames(sub,RB,BASE){
 let pp=sub?(BASE?BASE+'/'+sub:sub):BASE;
 return fetch('/ls?root='+encodeURIComponent(RB)+'&p='+encodeURIComponent(pp))
  .then(r=>r.json()).then(j=>new Set(j&&j.ok?(j.names||[]):[])).catch(()=>new Set())}

/* ---------- copy / move + paste: done on the device, the browser sends one request ---------- */
const CKEY='bfm_clip';
let CLIP=null;
function clipLoad(){try{let s=localStorage.getItem(CKEY);return s?JSON.parse(s):null}catch(e){return null}}
function clipStore(o){try{
 if(o)localStorage.setItem(CKEY,JSON.stringify(o));else localStorage.removeItem(CKEY)}catch(e){}}
function clipSel(mode,p){
 clipStore(CLIP={mode:mode,root:R,p:p,name:decodeURIComponent(p).split('/').pop(),ts:Date.now()});
 renderPaste();touchAct();
 st((mode==='move'?'Cut: ':'Copied: ')+CLIP.name+' -> open the target folder and click Paste')}
function clipList(){return (CLIP&&(CLIP.paths||(CLIP.p?[CLIP.p]:[])))||[]}
function renderPaste(){
 let b=document.getElementById('paste'),i=document.getElementById('clipinfo'),m=document.getElementById('mpaste');
 if(!b)return;
 let has=clipList().length>0;
 if(has){
  b.disabled=false;b.classList.remove('off');
  b.textContent=(CLIP.mode==='move')?'📋 Paste (move)':'📋 Paste';
  b.title=(CLIP.mode==='move'?'Move':'Copy')+': '+CLIP.name;
  if(i)i.textContent='Clipboard: '+(CLIP.mode==='move'?'Move':'Copy')+' '+CLIP.name;
 }else{
  b.disabled=true;b.classList.add('off');b.textContent='📋 Paste';
  b.title='Pick Copy or Move on a file first';
  if(i)i.textContent=''}
 /* the paste key on the phone bottom bar lights up / greys out with it */
 if(m){
  if(has){m.disabled=false;m.classList.remove('off');
   m.textContent=(CLIP.mode==='move')?'📋 Paste (move)':'📋 Paste'}
  else{m.disabled=true;m.classList.add('off');m.textContent='📋 Paste'}}
}
function pasteClip(){
 let list=clipList();
 if(!list.length)return;
 let mv=(CLIP.mode==='move'),nm=CLIP.name,root=CLIP.root,to=P,i=0,bad=[],got='',t0=Date.now();
 touchAct();
 if(list.length===1)st('Working: '+(mv?'move':'copy')+': '+nm+' … (a big folder takes a moment, do not close the page)');
 function step(){
  if(i>=list.length){
   let s=((Date.now()-t0)/1000).toFixed(1)+' s',n=list.length;
   if(mv){CLIP=null;clipStore(null);renderPaste()}
   if(bad.length)st('Failed on '+bad.length+' of '+n+' ('+s+'): '+bad.slice(0,3).join(', ')
     +(bad.length>3?' …':''));
   else if(n===1)st('Done: '+(mv?'move':'copy')+': '+(got||nm)+' ('+s+')'
     +((got&&got!==nm)?' - a name clash in the target, a number was added':''));
   else st('Done: '+(mv?'moved':'copied')+' '+n+' items ('+s+')');
   setTimeout(refresh,900);   /* leave the message up long enough to read */
   return;
  }
  let p=list[i++];
  if(list.length>1)st((mv?'Moving ':'Copying ')+i+' / '+list.length+' …');
  fetch('/'+(mv?'mv':'cp')+'?root='+encodeURIComponent(root)
    +'&toRoot='+encodeURIComponent(R)+'&p='+encodeURIComponent(p)
    +'&to='+encodeURIComponent(to))
   .then(r=>r.json()).then(function(j){
    if(j&&j.ok){if(j.name)got=j.name}
    else bad.push(decodeURIComponent(p));
    step()})
   .catch(function(){bad.push(decodeURIComponent(p));step()});
 }
 step()}

/* ---------- dark theme: stored locally, survives reloads and folder changes ---------- */
const THKEY='bfm_theme';
function themeDark(){return document.documentElement.classList.contains('dark')}
function renderTheme(){
 let b=document.getElementById('th');if(!b)return;
 b.textContent=themeDark()?'☀️ Light':'🌙 Dark';
 b.title=themeDark()?'Dark right now - click for the light theme':'Light right now - click for dark (easier at night)';
 b.classList.remove('on');b.classList.remove('onwarn')}
function themeToggle(){
 let d=!themeDark();
 document.documentElement.classList.toggle('dark',d);
 try{localStorage.setItem(THKEY,d?'1':'0')}catch(e){}
 renderTheme();touchAct();
 st(d?'Switched to the dark theme':'Switched to the light theme')}

/* ---------- sleep guard: Wake Lock, released after 10 min without uploads or file activity ---------- */
const AWKEY='bfm_awake',AW_IDLE=10*60*1000;
let AW={on:false,lock:null,last:0};
function renderAwake(){
 let b=document.getElementById('wk');if(!b)return;
 b.textContent=AW.on?(AW.lock?'☕ Sleep guard: on':'☕ Sleep guard: on (limited)'):'☕ Sleep guard: off';
 b.classList.remove('on');b.classList.remove('onwarn');
 if(AW.on)b.classList.add(AW.lock?'on':'onwarn');
 b.title=!AW.on
  ?'Keep this device (PC / phone) from idling into sleep or a lock screen; turns itself off after 10 minutes without uploads or file activity'
  :(AW.lock?'This device is being kept awake; released after 10 minutes without uploads or file activity'
           :'The switch is on, but the browser blocks the wake lock on this address (plain http is not a secure context). Open the page over the https address (8443) and it really works. Uploads are unaffected, and a dark screen never loses data already sent');
}
function touchAct(){AW.last=Date.now()}
function awakeHold(){
 if(!AW.on)return;
 if(!(navigator.wakeLock&&navigator.wakeLock.request)){
  /* plain http is not a secure context, so the API is refused: keep the switch, label it limited */
  AW.lock=null;AW.why='noapi';renderAwake();
  st('The browser will not grant a wake lock on this address (plain http). Open it over https and it works; uploads and resume points are unaffected');
  return;
 }
 navigator.wakeLock.request('screen').then(function(l){
  AW.lock=l;AW.why='';renderAwake();
  st('Sleep guard on: this device will not idle into sleep or a lock screen (off after 10 minutes without uploads or file activity)');
  l.addEventListener('release',function(){
   AW.lock=null;renderAwake();
   /* the browser drops the lock when the tab is hidden, so ask again on return */
   if(AW.on&&document.visibilityState==='visible')setTimeout(awakeHold,600)});
 }).catch(function(e){
  AW.lock=null;AW.why='denied';renderAwake();
  st('The browser refused the wake lock: '+((e&&e.message)||e)+' (click the page once and try again)');
 });
 renderAwake();
}
function awakeOff(why){
 let was=AW.on;
 AW.on=false;AW.why='';
 try{if(AW.lock){AW.lock.release();AW.lock=null}}catch(e){}
 try{localStorage.setItem(AWKEY,'0')}catch(e){}
 renderAwake();
 if(was&&why)st('Sleep guard off ('+why+')');
}
function awakeToggle(){
 if(AW.on){awakeOff('turned off by hand');return}
 AW.on=true;AW.last=Date.now();
 try{localStorage.setItem(AWKEY,'1')}catch(e){}
 awakeHold();
}
setInterval(function(){
 if(AW.on&&Date.now()-AW.last>AW_IDLE)awakeOff('10 minutes without uploads or file activity')},20000);
document.addEventListener('click',function(){touchAct()},true);
document.addEventListener('keydown',function(){touchAct()},true);
document.addEventListener('visibilitychange',function(){
 if(document.visibilityState==='visible'&&AW.on&&!AW.lock)awakeHold()});

/* ---------- resume: list every unfinished task on the next visit ---------- */
const PKEY='bfm_tasks';
let PEND=[],RSTASK=null,RSKIND=null;
function rsEl(id){return document.getElementById(id)}
function rsDir(t,x){return dirOf(x.sub||'',t.path)}
function rsDropFile(t,x){
 return fetch('/updrop?'+qbase(t.root,rsDir(t,x))+'&n='+encodeURIComponent(x.final||x.name))
  .then(function(r){return r.json()}).catch(function(){return null})}
function rsDropAll(t){
 return Promise.all(t.files.map(function(x){return rsDropFile(t,x)}))}
/* the server is the authority: sync back real bytes on disk, never trust the local cache */
function rsSync(t){
 if(t.files.length>20)return Promise.resolve(t);
 return Promise.all(t.files.map(function(x){
  return fetch('/upart?'+qbase(t.root,rsDir(t,x))+'&n='+encodeURIComponent(x.final||x.name))
   .then(function(r){return r.json()}).catch(function(){return null})}))
  .then(function(rs){
   t.files.forEach(function(x,i){
    let r=rs[i];
    x.got=(r&&r.ok)?Math.max(0,Math.min(r.have||0,x.size)):0});
   return t})}
function rsMaybe(){
 PEND=storeLoad();
 if(!PEND.length)return;
 Promise.all(PEND.map(function(t){return rsSync(t)})).then(function(ls){
  let keep=[];
  ls.forEach(function(t){
   let total=t.files.reduce(function(a,x){return a+x.size},0);
   let got=t.files.reduce(function(a,x){return a+Math.min(x.got||0,x.size)},0);
   let left=t.files.filter(function(x){return (x.got||0)<x.size});
   if(!total||!left.length)return;        /* it actually finished long ago */
   if(got<=0){rsDropAll(t);return}        /* nothing on disk at all, nothing to resume */
   t.total=total;t.got=got;keep.push(t)});
  PEND=keep;storeSave();
  if(PEND.length)rsRender()})}
function rsRender(){
 let el=rsEl('rslist');if(!el)return;
 el.innerHTML=PEND.map(function(t,i){
  let pct=t.total?Math.floor(t.got/t.total*100):0;
  let folder=t.files.some(function(x){return (x.sub||'')!==''});
  return '<div class="rli"><div class="rln">'+esc(taskLabel(t))+'</div>'
   +'<div class="rlinfo">Sent '+fmt(t.got)+' / '+fmt(t.total)+' ('+pct+'%), remaining '+fmt(t.total-t.got)
   +'; target: '+(t.path?('/'+esc(t.path)):'Root')
   +'<br>Click Resume transfer and the picker opens right away: '+(folder?'folder picker (this was a folder job)'
     :'file picker (these were loose files)')+', then it continues from where it stopped.</div>'
   +'<div class="rlb"><button class="pri" onclick="rsGoIdx('+i+')">🔄 Resume transfer</button>'
   +'<button class="warn" onclick="rsNoIdx('+i+')">Not needed</button></div></div>'}).join('');
 rsEl('rsbox').classList.add('on')}
/* Resume transfer never asks file-or-folder: a folder job opens the folder picker,
   loose files open the multi-select, then it continues into the same target and offset.
   The picker uses a throwaway input element, so it never fights with normal uploads. */
let RSWAIT=null,RSFOCUS=null,RSPICK=null;
function rsPickReset(){
 if(RSWAIT){clearTimeout(RSWAIT);RSWAIT=null}
 if(RSFOCUS){window.removeEventListener('focus',RSFOCUS);RSFOCUS=null}
 if(RSPICK){let el=RSPICK;RSPICK=null;
  setTimeout(function(){try{if(el.parentNode)el.parentNode.removeChild(el)}catch(e){}},4000)}
 RSKIND=null;RSTASK=null}
function rsPickCancel(){
 rsPickReset();
 st('Nothing picked, the task is still here - click Resume transfer whenever you like');
 if(PEND.length)rsRender();else rsEl('rsbox').classList.remove('on')}
function rsGoIdx(i){
 let t=PEND[i];if(!t)return;
 if(RSKIND)return;                       /* a picker is already open, never stack a second one */
 let folder=t.files.some(function(x){return (x.sub||'')!==''});
 RSKIND=folder?'dir':'file';RSTASK=t;
 rsEl('rsbox').classList.remove('on');   /* get out of the way of the system picker */
 let inp=document.createElement('input');
 inp.type='file';inp.multiple=true;
 if(folder){inp.setAttribute('webkitdirectory','');inp.setAttribute('directory','')}
 inp.style.cssText='position:fixed;left:-9999px;top:0;width:1px;height:1px;opacity:0';
 inp.addEventListener('change',function(){let fs=[...inp.files];inp.value='';rsGo(fs)});
 inp.addEventListener('cancel',function(){rsPickCancel()});   /* Chromium 113+ fires cancel */
 RSPICK=inp;document.body.appendChild(inp);
 try{inp.click()}catch(e){rsPickCancel();return}
 /* older browsers never fire cancel: re-check when the window regains focus, empty means cancelled */
 setTimeout(function(){
  if(!RSKIND)return;
  RSFOCUS=function(){
   window.removeEventListener('focus',RSFOCUS);RSFOCUS=null;
   setTimeout(function(){
    if(!RSKIND)return;
    if(RSPICK&&RSPICK.files&&RSPICK.files.length)return;
    rsPickCancel()},1500)};
  window.addEventListener('focus',RSFOCUS)},700);
 RSWAIT=setTimeout(function(){if(RSKIND)rsPickCancel()},180000)}   /* safety net: 3 minutes with no activity */
function rsMatch(t,fs){
 /* match on subfolder + name + size first, then fall back to name + size */
 let pool=t.files.filter(function(x){return (x.got||0)<x.size}),used=[],out=[];
 fs.forEach(function(f){
  let sub='',r=f.webkitRelativePath||'';
  if(r){let a=r.split('/');a.pop();sub=a.join('/')}
  let k=-1,i;
  for(i=0;i<pool.length;i++){if(used[i])continue;
   if(pool[i].name===f.name&&pool[i].size===f.size&&(pool[i].sub||'')===sub){k=i;break}}
  if(k<0)for(i=0;i<pool.length;i++){if(used[i])continue;
   if(pool[i].name===f.name&&pool[i].size===f.size){k=i;break}}
  if(k<0){out.push({f:f,sub:sub,got:0});return}
  used[k]=1;
  out.push({f:f,sub:pool[k].sub||'',got:pool[k].got||0,final:pool[k].final||''})});
 return out}
function rsGo(fs){
 let t=RSTASK;if(!t){rsPickCancel();return}
 if(!fs||!fs.length){rsPickCancel();return}
 rsPickReset();                            /* clears RSTASK / RSKIND, which is why a copy was kept above */
 let all=rsMatch(t,fs);
 let hit=all.filter(function(x){return (x.got||0)>0}),miss=all.length-hit.length;
 if(!hit.length){                          /* no match at all: never force it, keep the task */
  st('The files picked do not match the old task (same name and size needed), so nothing resumed; the task is kept');
  if(PEND.length)rsRender();else rsEl('rsbox').classList.remove('on');return}
 /* resume only the files that matched; the rest stay queued with their offsets intact */
 let used={};hit.forEach(function(x){used[(x.sub||'')+'/'+x.f.name+'/'+x.f.size]=1});
 let rest=t.files.filter(function(x){return !used[(x.sub||'')+'/'+x.name+'/'+x.size]});
 let i=PEND.indexOf(t);if(i>=0)PEND.splice(i,1);
 if(rest.length)PEND.push({id:t.id+'#'+(SEQ++),ts:t.ts,root:t.root,path:t.path,files:rest});
 enqueue(hit,{root:t.root,path:t.path,label:t.label});
 storeSave();
 if(miss)st(miss+' file(s) were not picked - resuming the ones that were, the rest next time')}
function rsNoIdx(i){
 let t=PEND[i];if(!t)return;
 PEND.splice(i,1);storeSave();
 rsDropAll(t).then(function(){st('Resume cache for this task deleted')});
 if(PEND.length)rsRender();else rsEl('rsbox').classList.remove('on')}
function rsNoAll(){
 let ls=PEND.slice();PEND=[];storeSave();
 rsEl('rsbox').classList.remove('on');
 Promise.all(ls.map(function(t){return rsDropAll(t)}))
  .then(function(){st('Deleted '+ls.length+' task(s) of resume cache')})}
/* decide later: close the dialog, keep the offsets, ask again next time */
function rsLater(){rsEl('rsbox').classList.remove('on')}

/* ---------- name conflict dialog ---------- */
let CFRES=null;
function askConflict(label){
 return new Promise(function(res){
  UE.cfn.textContent=label;UE.cfall.checked=false;UE.cf.classList.add('on');
  CFRES=function(a){UE.cf.classList.remove('on');CFRES=null;
   res({act:a,all:UE.cfall.checked})}})}
function cfDo(a){if(CFRES)CFRES(a)}
function cfAbort(){if(CFRES)CFRES('skip');doCancelAll()}

/* ---------- chunked upload: 4 MB pieces, resume after a drop ---------- */
let Q=[],RUN=null,SEQ=1,CURX=null,UPLOADING=false,SUM=null,HELD=false;
const CHUNK=4*1024*1024;
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){
 return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function dirOf(sub,BASE){return sub?(BASE?BASE+'/'+sub:sub):BASE}
function qbase(RB,dir){return 'root='+encodeURIComponent(RB)+'&p='+encodeURIComponent(dir||'')}
/* queue and pending tasks are persisted, so reloads and closed tabs lose nothing */
function storeSave(){
 let out=[];
 function push(t){
  let f=t.files.filter(function(x){return (x.got||0)>0&&(x.got||0)<x.size});
  if(!f.length)return;
  out.push({id:t.id,ts:t.ts,root:t.root,path:t.path,files:f.map(function(x){
   return{sub:x.sub||'',name:x.name,size:x.size,got:x.got,final:x.final||''}})})}
 Q.forEach(push);PEND.forEach(push);
 try{
  if(out.length)localStorage.setItem(PKEY,JSON.stringify(out));
  else{localStorage.removeItem(PKEY);localStorage.removeItem('bfm_task')}
 }catch(e){}}
function storeLoad(){
 let out=[];
 try{
  let s=localStorage.getItem(PKEY);
  if(s){let a=JSON.parse(s);if(a&&a.length)out=a}
  if(!out.length){                          /* migrate the single task format from 1.6 */
   let o=localStorage.getItem('bfm_task');
   if(o){let t=JSON.parse(o);if(t&&t.files&&t.files.length)out=[t]}}
 }catch(e){}
 return out}
function taskLabel(t){
 let dirs={};t.files.forEach(function(x){if(x.sub)dirs[x.sub]=1});
 let d=Object.keys(dirs),n=t.files.length;
 let nm=t.files[0]?t.files[0].name:'?';
 return (d.length?(d.length>1?d.length+' folders: ':d[0]+'/'):'')+nm+(n>1?' +'+(n-1)+' files':'')}
function taskBytes(t){return t.files.reduce(function(a,x){return a+Math.min(x.got||0,x.size)},0)}
function queueNote(){
 let w=Q.filter(function(x){return x.state==='wait'}).length;
 let p=Q.filter(function(x){return x.state==='pause'}).length;
 let s='';if(w)s+='Queued: '+w+' waiting';
 if(p)s+=(s?' · ':'')+p+' paused';
 return s}
function mkTask(list,opt){
 let t={id:opt.id||('t'+(SEQ++)),ts:Date.now(),root:opt.root||R,path:(opt.path!=null)?opt.path:P,
        files:[],total:0,state:'wait',fail:[],skip:0,policy:null,label:''};
 list.forEach(function(it){
  let size=it.f.size,got=Math.min(it.got||0,size);
  t.files.push({f:it.f,sub:it.sub||'',name:it.f.name,size:size,got:got,final:it.final||''});
  t.total+=size});
 t.label=opt.label||taskLabel(t);
 return t}
function enqueue(list,opt){
 if(!list.length)return;
 let t=mkTask(list,opt||{});
 Q.push(t);
 storeSave();renderQ();renderActs();
 if(HELD)st('Queue paused (a task was paused) - click Resume to carry on');
 pump()}
function renderQ(){
 let el=document.getElementById('uq');if(!el)return;
 let items=Q.filter(function(t){return t!==RUN&&t.state!=='done'});
 if(!items.length){el.style.display='none';el.innerHTML='';return}
 el.style.display='block';
 el.innerHTML=items.map(function(t){
  let pct=t.total?Math.floor(taskBytes(t)/t.total*100):0;
  let pz=(t.state==='pause');
  let lbl=pz?'Paused':((t.state==='run')?'Uploading':'Queued');
  return '<div class="qi'+(pz?' pz':'')+'"><span class="qn">'+esc(t.label)+'</span>'
   +'<span class="qp">'+lbl+' · '+pct+'%</span></div>'}).join('')}
let ARM=0;   /* the first Cancel upload tap only arms it: tap again within 4 s to really cancel */
function renderActs(){
 let run=!!RUN;
 let pau=Q.some(function(t){return t.state==='pause'});
 let alive=Q.some(function(t){return t.state!=='done'});
 UE.acts.style.display=(run||alive)?'block':'none';
 UE.pause.style.display=(run||pau)?'inline-block':'none';
 UE.pause.textContent=run?'⏸ Pause':(pau?'▶ Resume':'⏸ Pause');
 if(!ARM){UE.cancel.textContent='✕ Cancel upload';UE.cancel.classList.remove('arm')}}
function pump(){
 if(RUN||HELD)return;
 let t=null;
 for(let i=0;i<Q.length;i++)if(Q[i].state==='wait'){t=Q[i];break}
 if(!t){
  UPLOADING=false;renderQ();renderActs();
  if(!Q.some(function(x){return x.state!=='done'}))finishAll();
  return}
 RUN=t;t.state='run';UPLOADING=true;
 if(!SUM)SUM={tasks:0,files:0,bytes:0,fail:0,skip:0,cancel:0};
 UB.style.display='block';UB.classList.remove('done');
 renderQ();renderActs();
 upUI({title:'Uploading 0/'+t.files.length,pct:t.total?taskBytes(t)/t.total*100:0,
       fn:t.label,size:fmt(taskBytes(t))+' / '+fmt(t.total),spd:'—',eta:'',
       cnt:queueNote()});
 runTask(t).then(function(){
  /* paused tasks stay in the queue for Resume; only finished or cancelled ones drop out */
  if(t.state==='done'||t.cancel){let i=Q.indexOf(t);if(i>=0)Q.splice(i,1)}
  RUN=null;UPLOADING=false;storeSave();renderQ();renderActs();pump()})}
function finishAll(){
 if(!SUM||!SUM.tasks){UB.style.display='none';SUM=null;renderActs();return}
 let s=SUM;SUM=null;
 if(s.cancel){UB.style.display='none';renderActs();return}
 UB.classList.add('done');renderActs();
 upUI({title:'All done',pct:100,fn:s.fail?(s.fail+' file(s) failed'):'',
      size:fmt(s.bytes)+' / '+fmt(s.bytes),spd:'',eta:'',
      cnt:s.tasks+' tasks · '+s.files+' files'
        +(s.skip?(' · skipped '+s.skip):'')+(s.fail?(' · failed '+s.fail):'')});
 setTimeout(function(){location.reload()},1200)}
function togglePause(){if(RUN)pauseUpload();else resumeAll()}
function pauseUpload(){
 if(!RUN)return;
 let t=RUN;t.state='pause';HELD=true;
 if(CURX){try{CURX.abort()}catch(e){}}
 renderActs();
 upUI({title:'Pausing…',cnt:''})}
function resumeAll(){
 let n=0,lost=0;
 Q.forEach(function(t){
  if(t.state!=='pause')return;
  if(!t.files.every(function(x){return !!x.f})){lost++;return}
  t.state='wait';n++});
 HELD=false;renderQ();renderActs();
 if(!n){
  if(lost)st('The source files of this task are gone (the page reloaded) - click Resume transfer to pick them again');
  return}
 pump()}
function cancelAll(){
 if(!ARM){
  ARM=1;UE.cancel.textContent='Cancel upload?';UE.cancel.classList.add('arm');
  setTimeout(function(){if(ARM){ARM=0;renderActs()}},4000);
  return}
 ARM=0;doCancelAll()}
function doCancelAll(){
 if(CURX){try{CURX.abort()}catch(e){}}
 let ls=Q.slice();
 Q=[];RUN=null;HELD=false;UPLOADING=false;SUM=null;
 ls.forEach(function(t){t.state='done'});
 storeSave();renderQ();renderActs();
 UB.style.display='none';UB.classList.remove('done');
 st('Upload cancelled, clearing the resume cache…');
 /* let the in-flight chunk land, then delete the .part so no orphan offset is left */
 setTimeout(function(){
  let jobs=[];
  ls.forEach(function(t){t.files.forEach(function(x){
   if((x.got||0)>0)jobs.push(rsDropFile(t,x))})});
  Promise.all(jobs).then(function(){
   st('Upload cancelled, resume cache cleared');setTimeout(refresh,400)})},600)}
function sendChunk(url,blob,onProg){
 return new Promise(function(res){
  let xhr=new XMLHttpRequest();CURX=xhr;
  xhr.open('POST',url);
  xhr.upload.onprogress=function(e){if(e.lengthComputable)onProg(e.loaded)};
  xhr.onload=function(){CURX=null;
   let j={};try{j=JSON.parse(xhr.responseText)}catch(e){}
   res({status:xhr.status,ok:!!(j&&j.ok),error:(j&&j.error)||('HTTP '+xhr.status),
        have:(j&&typeof j.have==='number')?j.have:-1,done:!!(j&&j.done)})};
  xhr.onerror=function(){CURX=null;res({status:0,ok:false,error:'network dropped',have:-1})};
  xhr.onabort=function(){CURX=null;res({status:0,ok:false,error:'Paused',aborted:true,have:-1})};
  xhr.send(blob)})}
/* upload one file: ask how many bytes are on disk, then send the rest chunk by chunk */
function upFile(x,t,ctx,mode){
 return new Promise(function(res){
  let f=x.f,dir=dirOf(x.sub||'',t.path),size=x.size,name=x.final||x.name,qb=qbase(t.root,dir);
  let tries=0,off=0;
  fetch('/upstart?'+qb+'&n='+encodeURIComponent(name)+'&size='+size
        +'&mode='+mode+'&resume='+(((x.got||0)>0)?1:0),{method:'POST'})
   .then(r=>r.json()).then(function(j){
    if(!j||!j.ok){res({ok:false,error:(j&&j.error)||'cannot start the upload'});return}
    name=j.name;x.final=name;off=Math.min(j.have||0,size);x.got=off;
    if(j.done||!size){x.got=size;res({ok:true,name:name});return}
    ctx.chunkAt(off,0);
    (function step(){
     if(t.state!=='run'){res({ok:false,error:'Paused',aborted:true});return}
     if(off>=size){x.got=size;ctx.chunkAt(size,0);res({ok:true,name:name});return}
     let end=Math.min(off+CHUNK,size);
     ctx.chunkAt(off,0);
     sendChunk('/upchunk?'+qb+'&n='+encodeURIComponent(name)+'&size='+size+'&off='+off,
               f.slice(off,end),function(loaded){ctx.chunkAt(off,loaded)})
      .then(function(r){
       if(r.aborted||t.state!=='run'){res({ok:false,error:'Paused',aborted:true});return}
       if(!r.ok){
        tries++;
        if(tries>5){res({ok:false,error:r.error});return}
        /* 409 means the server byte count does not match ours (two tabs, or an earlier drop),
           so re-align on the server have and continue */
        if(r.have>=0&&r.have!==off){off=Math.min(r.have,size);x.got=off;ctx.chunkAt(off,0);
         if(off>=size){res({ok:true,name:name});return}}
        setTimeout(step,300*tries);return}
       tries=0;off=(r.have>=0)?Math.min(r.have,size):end;
       x.got=off;ctx.chunkAt(off,0);storeSave();
       if(r.done||off>=size){x.got=size;ctx.chunkAt(size,0);res({ok:true,name:name});return}
       step()})
    })()
   })
   .catch(function(e){res({ok:false,error:'Cannot start the upload: '+((e&&e.message)||e)})})
 })}
/* progress: bytes on disk for the batch + bytes of the chunk in flight */
function makeCtx(t){
 let ctx={spd:0,hist:[],lastMove:Date.now(),tick:null,off:0,loaded:0};
 ctx.cur=function(){return Math.min(t.total,taskBytes(t)+ctx.loaded)};
 ctx.chunkAt=function(off,loaded){
  ctx.off=off;ctx.loaded=loaded||0;ctx.lastMove=Date.now();touchAct()};
 ctx.stop=function(){if(ctx.tick){clearInterval(ctx.tick);ctx.tick=null}};
 ctx.start=function(){
  ctx.hist=[];ctx.lastMove=Date.now();
  ctx.tick=setInterval(function(){
   let now=Date.now(),cur=ctx.cur();
   ctx.hist.push([now,cur]);
   while(ctx.hist.length>2&&now-ctx.hist[0][0]>2400)ctx.hist.shift();
   let dt=(now-ctx.hist[0][0])/1000;
   if(dt>1.0){
    /* speed over a 2.4 s window, and the shown value moves at most 8% per tick */
    let v=(cur-ctx.hist[0][1])/dt;if(v<0)v=0;
    if(ctx.spd<=0||v>ctx.spd*1.08||(v<ctx.spd*0.85&&now-ctx.lastMove>3000))ctx.spd=v}
   upUI({pct:t.total?cur/t.total*100:0,
        size:fmt(cur)+' / '+fmt(t.total),
        spd:ctx.spd>1024?fmt(ctx.spd)+'/s':'—',
        eta:ctx.spd>1024?('about '+Math.ceil((t.total-cur)/ctx.spd)+' s'):''});
  },500)};
 return ctx}
function runTask(t){
 let ctx=makeCtx(t),policy=t.policy;
 return (async function(){
  let skip=0;
  try{
   let dirs=[...new Set(t.files.map(function(x){return x.sub}).filter(Boolean))];
   await ensureDirs(dirs,t.root,t.path);
   /* snapshot each target folder once so conflicts are known before sending */
   let snaps={};
   for(let d of [...new Set(t.files.map(function(x){return x.sub||''}))])
    snaps[d]=await lsNames(d,t.root,t.path);
   ctx.start();
   for(let i=0;i<t.files.length;i++){
    if(t.state!=='run')break;
    let x=t.files[i];
    upUI({title:'Uploading '+(i+1)+'/'+t.files.length,fn:(x.sub?x.sub+'/':'')+x.name,
          cnt:queueNote(),eta:''});
    let mode='replace';
    /* a resumed file only has a .part, overwriting is expected, never ask again */
    let resuming=((x.got||0)>0);
    if(!resuming&&snaps[x.sub]&&snaps[x.sub].has(x.name)){
     let act=policy;
     if(!act){let r=await askConflict((x.sub?x.sub+'/':'')+x.name);
      if(r.all)policy=t.policy=r.act;act=r.act}
     if(t.state!=='run')break;
     if(act==='skip'){skip++;x.got=x.size;
      if(SUM)SUM.skip++;
      upUI({pct:t.total?taskBytes(t)/t.total*100:0,spd:'—',eta:'',
            cnt:'Skipped '+skip+' (file: '+x.name+')'});
      continue}
     mode=(act==='keep')?'keep':'replace';
    }
    let r=await upFile(x,t,ctx,mode);
    if(t.state!=='run')break;
    if(r.ok){if(r.name&&snaps[x.sub])snaps[x.sub].add(r.name)}
    else{t.fail.push(x.name);if(SUM)SUM.fail++;ctx.loaded=0;
     upUI({title:'Upload error: '+r.error,pct:t.total?taskBytes(t)/t.total*100:0});
     await new Promise(s=>setTimeout(s,800))}
   }
  }catch(e){t.fail.push('Exception: '+e)}
  ctx.stop();
  if(t.state==='pause'){
   renderActs();
   upUI({title:'Paused',fn:'',spd:'',eta:'',
        cnt:'Resume point saved ('+fmt(taskBytes(t))+') - click Resume to carry on; close the page and it asks again next time'});
   return}
  if(t.state!=='run')return;            /* cancelled: pump cleans up */
  t.state='done';
  if(SUM){SUM.tasks++;SUM.files+=t.files.length;SUM.bytes+=t.total}
 })()}

function cp(e){let t=e.textContent;if(navigator.clipboard)navigator.clipboard.writeText(t);
 let ta=document.createElement('textarea');ta.value=t;document.body.appendChild(ta);ta.select();
 try{document.execCommand('copy')}catch(x){}document.body.removeChild(ta);e.style.background='#d4f5d4';
 setTimeout(()=>e.style.background='',800)}
function st(t){document.getElementById('st').textContent=t}
function del_(p){if(!confirm('Delete '+decodeURIComponent(p)+' ?'))return;
 fetch('/del?root='+encodeURIComponent(R)+'&p='+encodeURIComponent(p)).then(r=>r.json())
  .then(j=>{st(j.ok?'Deleted':j.error);if(j.ok)setTimeout(refresh,300)})}
function rn(p){let n=prompt('New name:',decodeURIComponent(p).split('/').pop());if(!n)return;
 fetch('/rn?root='+encodeURIComponent(R)+'&p='+encodeURIComponent(p)+'&n='+encodeURIComponent(n))
  .then(r=>r.json()).then(j=>{st(j.ok?'Renamed':j.error);if(j.ok)setTimeout(refresh,300)})}
function mkdir(){let n=document.getElementById('nd').value.trim();if(!n)return;
 fetch('/mk?root='+encodeURIComponent(R)+'&p='+encodeURIComponent(P)+'&n='+encodeURIComponent(n))
  .then(r=>r.json()).then(j=>{st(j.ok?'Created':j.error);if(j.ok)setTimeout(refresh,300)})}
/* ---------- sorting: the rows are already here, so it happens in the page, folders on top ---------- */
const SORTKEY='bfm_sort';
let SORT='name:asc';
function sortLoad(){try{let v=localStorage.getItem(SORTKEY);
 if(v&&/^(name|size|time):(asc|desc)$/.test(v))SORT=v}catch(e){}}
function sortSave(){try{localStorage.setItem(SORTKEY,SORT)}catch(e){}}
function sortName(tr){let v=tr.getAttribute('data-n')||'';try{return decodeURIComponent(v)}catch(e){return v}}
function sortRows(){
 let tb=document.querySelector('main>table tbody');if(!tb)return;
 let rows=[],all=tb.rows,i;
 for(i=0;i<all.length;i++)if(all[i].getAttribute('data-p'))rows.push(all[i]);
 if(!rows.length)return;
 let k=SORT.split(':')[0],d=SORT.split(':')[1];
 rows.sort(function(a,b){
  let da=a.getAttribute('data-d')==='1',db=b.getAttribute('data-d')==='1';
  if(da!==db)return da?-1:1;                      /* folders first, whatever the key */
  let r=0;
  if(k==='size')r=(+a.getAttribute('data-s'))-(+b.getAttribute('data-s'));
  else if(k==='time')r=(+a.getAttribute('data-t'))-(+b.getAttribute('data-t'));
  if(!r)r=String(sortName(a)).localeCompare(String(sortName(b)),undefined,{numeric:true,sensitivity:'base'});
  return d==='desc'?-r:r});
 for(i=0;i<rows.length;i++)tb.appendChild(rows[i]);   /* ".." is not in the list, so it stays above */
 sortMark();
}
function sortMark(){
 let ths=document.querySelectorAll('main>table th.sort'),i;
 for(i=0;i<ths.length;i++){
  let th=ths[i],on=(SORT.split(':')[0]===th.getAttribute('data-k'));
  th.className=on?'sort on':'sort';
  th.setAttribute('data-dir',on?SORT.split(':')[1]:'');
 }
 let sel=document.getElementById('sortsel');if(sel)sel.value=SORT;
}
function sortBy(k){let d=(SORT.split(':')[0]===k&&SORT.split(':')[1]==='asc')?'desc':'asc';
 SORT=k+':'+d;sortSave();sortRows()}
function sortPick(v){SORT=v;sortSave();sortRows()}

/* ---------- multi-select: tick several, then one ZIP / copy / move / delete ---------- */
let PICK={};
function pickList(){let out=[];for(let k in PICK)if(PICK[k])out.push(k);return out}
function pickN(){return pickList().length}
function pick(el){
 let tr=el.closest('tr');if(!tr)return;
 let p=tr.getAttribute('data-p');
 if(el.checked)PICK[p]=1;else delete PICK[p];
 tr.classList.toggle('picked',el.checked);
 renderSel();
}
function pickAll(el){
 let rows=document.querySelectorAll('main>table tbody tr[data-p]'),i;
 for(i=0;i<rows.length;i++){
  let b=rows[i].querySelector('td.s input.ck'),p=rows[i].getAttribute('data-p');
  if(!b)continue;
  b.checked=!!el.checked;
  if(el.checked)PICK[p]=1;else delete PICK[p];
  rows[i].classList.toggle('picked',!!el.checked);
 }
 renderSel();
}
function selClear(){
 PICK={};
 let rows=document.querySelectorAll('main>table tbody tr[data-p]'),i;
 for(i=0;i<rows.length;i++){
  let b=rows[i].querySelector('td.s input.ck');
  if(b)b.checked=false;
  rows[i].classList.remove('picked');
 }
 let a=document.getElementById('ckall');if(a)a.checked=false;
 renderSel();
}
function renderSel(){
 let n=pickN(),bar=document.getElementById('selbar'),inf=document.getElementById('selinfo'),
     a=document.getElementById('ckall'),rows=document.querySelectorAll('main>table tbody tr[data-p]').length;
 if(bar)bar.classList.toggle('on',n>0);
 document.body.classList.toggle('selmode',n>0);
 if(inf)inf.textContent=(n===1?'1 item selected':n+' items selected');
 if(a)a.checked=(n>0&&n===rows);
}
function selZip(){
 let l=pickList();if(!l.length)return;
 touchAct();
 st('Zipping '+l.length+(l.length===1?' item':' items')+' … (the device builds it, the download starts on its own)');
 let f=document.getElementById('zipform');
 if(f&&f.parentNode)f.parentNode.removeChild(f);
 f=document.createElement('form');
 f.id='zipform';f.method='POST';f.action='/dlzip?root='+encodeURIComponent(R);
 f.target='zipframe';f.style.display='none';
 for(let i=0;i<l.length;i++){
  let h=document.createElement('input');
  h.type='hidden';h.name='p';h.value=l[i];f.appendChild(h);
 }
 document.body.appendChild(f);f.submit();
}
function selDel(){
 let l=pickList();if(!l.length)return;
 if(!confirm('Delete '+l.length+(l.length===1?' item':' items')+'? This cannot be undone.'))return;
 touchAct();
 let i=0,bad=[];
 function step(){
  if(i>=l.length){
   let n=l.length;
   selClear();
   if(bad.length)st('Deleted '+(n-bad.length)+' of '+n+'; failed: '+bad.slice(0,3).join(', ')
     +(bad.length>3?' …':''));
   else st('Deleted '+n+(n===1?' item':' items'));
   setTimeout(refresh,600);
   return;
  }
  let p=l[i++];
  if(l.length>1)st('Deleting '+i+' / '+l.length+' …');
  fetch('/del?root='+encodeURIComponent(R)+'&p='+encodeURIComponent(p))
   .then(r=>r.json()).then(function(j){
    if(!j||!j.ok)bad.push(decodeURIComponent(p));
    step()})
   .catch(function(){bad.push(decodeURIComponent(p));step()});
 }
 step();
}
function clipMany(mode){
 let l=pickList();if(!l.length)return;
 let n=l.length;
 clipStore(CLIP={mode:mode,root:R,paths:l,ts:Date.now(),name:n+(n===1?' item':' items')});
 renderPaste();selClear();
 st((mode==='move'?'Cut ':'Copied ')+n+(n===1?' item':' items')+' -> open the target folder and click Paste');
}
function selCopy(){clipMany('copy')}
function selMove(){clipMany('move')}
sortLoad();sortRows();renderPaste();renderSel();

/* ---------- search: the server walks names, results stay on this page ---------- */
let SREQ=0;
function hlName(s,q){
 let i=s.toLowerCase().indexOf(q.toLowerCase());
 if(i<0)return esc(s);
 return esc(s.slice(0,i))+'<mark>'+esc(s.slice(i,i+q.length))+'</mark>'+esc(s.slice(i+q.length))}
function srUrl(p){return '/?root='+encodeURIComponent(R)+'&p='+encodeURIComponent(p)}
function srGo(url){if(UPLOADING)navTo(url);else location.href=url}
function parentOf(p){let i=p.lastIndexOf('/');return i<0?'':p.slice(0,i)}
function sresHideList(on){
 let tb=document.querySelector('main>table'),cr=document.querySelector('main .crumb');
 if(tb)tb.style.display=on?'none':'';
 if(cr)cr.style.display=on?'none':''}
function sresClose(){
 let el=document.getElementById('sres');
 if(el){el.classList.remove('on');el.innerHTML=''}
 sresHideList(false);
 let s=document.getElementById('sst');if(s)s.textContent=''}
function doSearch(){
 let inp=document.getElementById('sq'),el=document.getElementById('sres');
 if(!inp||!el)return;
 let q=inp.value.trim();
 if(!q){sresClose();st('Type part of a name first (a half-name is fine)');inp.focus();return}
 let all=!!(document.getElementById('sall')||{}).checked;
 let stt=document.getElementById('sst'),myid=++SREQ,t0=Date.now();
 el.classList.add('on');
 el.innerHTML='<div class="sres-hd">Searching for "'+esc(q)+'"…</div>';
 sresHideList(true);
 if(stt)stt.textContent='Searching…';
 fetch('/search?root='+encodeURIComponent(R)+'&p='+encodeURIComponent(all?'':P)
   +'&q='+encodeURIComponent(q),{cache:'no-store'})
  .then(function(r){return r.json()})
  .then(function(j){
   if(myid!==SREQ||!document.body.contains(el))return;
   if(stt)stt.textContent='';
   if(!j.ok){el.innerHTML='<div class="sres-hd">'+esc(j.error||'search failed')+'</div>';return}
   sresRender(j,q,Date.now()-t0)})
  .catch(function(e){
   if(myid!==SREQ||!document.body.contains(el))return;
   if(stt)stt.textContent='';
   el.innerHTML='<div class="sres-hd">Search failed: '+esc(e&&e.message||e)+'</div>'})}
function sresRender(j,q,ms){
 let el=document.getElementById('sres');if(!el)return;
 sresHideList(true);
 let scope=j.base?('/'+esc(j.base)):'whole card';
 let hd='<div class="sres-hd"><b>"'+esc(q)+'"</b> found <b>'+j.items.length+'</b>'
  +(j.truncated?' (too many, first '+j.items.length+' shown)':'')
  +' · scanned '+j.scanned+' entries in '+(j.ms!=null?j.ms:ms)+' ms · scope: '+scope
  +'<a class="x" href="#" data-act="close">✕ Close and go back to the file list</a></div>';
 if(!j.items.length){
  el.innerHTML=hd+'<div class="sres-hd">Nothing found. Try another keyword, or tick Whole card to search from the top.</div>';
  return}
 let rows=j.items.map(function(x){
  let full=x.p?x.p+'/'+x.n:x.n;
  return '<tr data-p="'+esc(full)+'" data-d="'+(x.d?1:0)+'">'
   +'<td><span class="ico">'+(x.d?'📁':'📄')+'</span><a href="#" data-act="open">'+hlName(x.n,q)+'</a></td>'
   +'<td class="path" title="/'+esc(x.p)+'">/'+esc(x.p)+'</td>'
   +'<td class="size">'+(x.d?'—':fmt(x.s))+'</td><td class="date">'+esc(x.t)+'</td>'
   +'<td class="ops"><button data-act="open">'+(x.d?'Open':'📂 Show folder')+'</button>'
   +(x.d?'':'<a class="btn" href="#" data-act="dl">⬇ Download</a>')
   +'<button class="opc" data-act="copy" title="Copy, then open the target folder and click Paste">Copy</button>'
   +'<button class="opc" data-act="move" title="Move (cut), then open the target folder and click Paste">Move</button>'
   +'</td></tr>'}).join('');
 el.innerHTML=hd+'<table><thead><tr><th>Name</th><th>Location</th><th>Size</th><th>Modified</th>'
  +'<th style="text-align:right">Actions</th></tr></thead><tbody>'+rows+'</tbody></table>'}
document.addEventListener('click',function(e){
 if(!(e.target&&e.target.closest))return;
 if(e.target.closest('#sres .sres-hd .x')||e.target.closest('#sres [data-act="close"]')){
  e.preventDefault();sresClose();return}
 let t=e.target.closest('#sres [data-act]');if(!t)return;
 e.preventDefault();
 let tr=t.closest('tr');if(!tr)return;
 let p=tr.getAttribute('data-p')||'',isDir=tr.getAttribute('data-d')==='1';
 let act=t.getAttribute('data-act');
 if(act==='open'){srGo(srUrl(isDir?p:parentOf(p)));return}
 if(act==='dl'){location.href='/dl?root='+encodeURIComponent(R)+'&p='+encodeURIComponent(p);return}
 if(act==='copy'||act==='move'){clipSel(act,encodeURIComponent(p));sresClose()}
});
/* ---------- drag and drop upload ---------- */
document.getElementById('dropdir').textContent=P?'/'+P:'Root';
function hasFiles(e){return !!(e.dataTransfer&&[...(e.dataTransfer.types||[])].indexOf('Files')>=0)}
let _dz=0;
function ov_(on){let o=document.getElementById('dropov');if(on)o.classList.add('on');else o.classList.remove('on')}
document.addEventListener('dragenter',function(e){if(!hasFiles(e))return;e.preventDefault();_dz++;ov_(true)});
document.addEventListener('dragover',function(e){if(!hasFiles(e))return;e.preventDefault();
 e.dataTransfer.dropEffect='copy';ov_(true)});
document.addEventListener('dragleave',function(e){if(!hasFiles(e))return;_dz--;if(_dz<=0){_dz=0;ov_(false)}});
document.addEventListener('drop',function(e){
 if(!hasFiles(e))return;
 e.preventDefault();e.stopPropagation();_dz=0;ov_(false);
 let dt=e.dataTransfer;
 collectDrop(dt).then(function(list){
  if(!list.length){st('Nothing to upload');return}
  enqueue(list)});
});
/* ---------- browse while uploading: swap header/main only, XHR keeps running ---------- */
function navTo(url,replace){
 fetch(url,{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.text()})
  .then(function(t){
   let d=new DOMParser().parseFromString(t,'text/html');
   let nh=d.querySelector('header'),nm=d.querySelector('main');
   let ch=document.querySelector('header'),cm=document.querySelector('main');
   if(!nh||!nm||!ch||!cm){location.href=url;return}
   ch.innerHTML=nh.innerHTML;cm.innerHTML=nm.innerHTML;
   /* fresh header/main: repaint the clipboard button and sleep guard from current state */
   renderPaste();renderAwake();renderTheme();renderQ();renderActs();touchAct();
   try{let u=new URL(url,location.href);
    R=u.searchParams.get('root')||R;P=u.searchParams.get('p')||'';
    document.getElementById('dropdir').textContent=P?'/'+P:'Root';
    if(replace)history.replaceState(null,'',u.href);else history.pushState(null,'',u.href);
   }catch(e){}
   window.scrollTo(0,0);
  }).catch(function(){location.href=url});
}
function refresh(){if(UPLOADING)navTo(location.href,true);else location.reload()}
document.addEventListener('click',function(e){
 /* only take over during uploads; plain clicks still navigate exactly as before */
 if(!UPLOADING||e.defaultPrevented)return;
 if(e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
 let a=e.target&&e.target.closest?e.target.closest('a'):null;if(!a)return;
 let h=a.getAttribute('href')||'';
 if(h.indexOf('/?root=')!==0)return;      /* never intercept /dl, the browser downloads directly */
 e.preventDefault();navTo(a.href);
});
window.addEventListener('popstate',function(){
 if(UPLOADING)navTo(location.href,true);else location.reload();
});
function collectDrop(dt){
 let items=dt.items?[...dt.items]:[],entries=[],plain=[];
 items.forEach(function(it){
  if(it.kind!=='file')return;
  if(it.webkitGetAsEntry){let en=it.webkitGetAsEntry();if(en){entries.push(en);return}}
  let f=it.getAsFile?it.getAsFile():null;if(f)plain.push({f:f,sub:''});
 });
 if(entries.length){
  return Promise.all(entries.map(function(en){return walkEntry(en,'')})).then(function(a){
   return a.reduce(function(x,y){return x.concat(y)},[]).concat(plain)})
 }
 if(plain.length)return Promise.resolve(plain);
 return Promise.resolve([...(dt.files||[])].map(function(f){return {f:f,sub:''}}))
}
function walkEntry(en,base){
 return new Promise(function(res){
  if(en.isFile){en.file(function(f){res([{f:f,sub:base}])},function(){res([])});return}
  if(!en.isDirectory){res([]);return}
  let rd=en.createReader(),all=[];
  (function step(){
   rd.readEntries(function(batch){
    if(!batch.length){
     Promise.all(all.map(function(x){return walkEntry(x,base+en.name+'/')})).then(function(a){
      res(a.reduce(function(p,q){return p.concat(q)},[]))});
     return
    }
    all=all.concat([...batch]);step()
   },function(){res([])})
  })()
 })
}
/* on every load: restore clipboard, theme and sleep guard, then check for unfinished tasks */
CLIP=clipLoad();renderPaste();
renderTheme();
AW.last=Date.now();
if(navigator.wakeLock&&localStorage.getItem(AWKEY)==='1'){AW.on=true;awakeHold()}
renderAwake();
rsMaybe();
</script></body></html>"""
    return (tpl.replace("@@ROOTS@@", roots_html)
               .replace("@@ROOTS2@@", roots_html)
               .replace("@@CRUMBS@@", crumbs)
               .replace("@@MSG@@", msg_html)
               .replace("@@ROWS@@", rows)
               .replace("@@MAXUP@@", human_size(MAX_UPLOAD))
               .replace("@@ADDRS@@", addr_html)
               .replace("@@SHARE@@", "" if app else share_html)
               .replace("@@ROOTJS@@", json.dumps(root_key))
               .replace("@@PATHJS@@", json.dumps(rel)))


class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "BananaFileManager/2.1.1"
    # read timeout: when a client claims more bytes than it sends, do not hang the thread
    timeout = 120

    def handle_one_request(self):
        """A cancelled upload just drops the TLS connection: close quietly, no traceback spam."""
        try:
            return super().handle_one_request()
        except (ssl.SSLError, ConnectionError, OSError):
            self.close_connection = True
        except Exception:
            self.close_connection = True

    def log_message(self, fmt, *args):
        sys.stderr.write("[web] %s %s\n" % (self.address_string(), fmt % args))

    def _json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        if not check_auth(self):
            return ask_auth(self)
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        root_key = (q.get("root") or ["card1"])[0]
        rel = (q.get("p") or [""])[0]

        if u.path == "/dlzip":
            # batch download: the page posts one p= per selected file or folder (a list of
            # paths would be too long for a URL), and gets back one archive of them
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                length = 0
            if length <= 0 or length > 1 << 20:
                return self._json({"ok": False, "error": "nothing selected"}, 400)
            raw = self.rfile.read(length).decode("utf-8", "replace")
            picked = urllib.parse.parse_qs(raw, keep_blank_values=True).get("p") or []
            bases = []
            for one in picked[:2000]:         # a cap, so one request cannot pin the device
                full = real_path(root_key, one)
                if full and os.path.exists(full):
                    bases.append(full)
            if not bases:
                return self._json({"ok": False, "error": "nothing selected"}, 404)
            items, total = zip_plan_many(bases)
            if len(bases) == 1:
                name = (os.path.basename(bases[0].rstrip("/")) or "selection") + ".zip"
            else:
                name = "selection-%d.zip" % len(bases)
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Disposition", 'attachment; filename*=UTF-8\'\'%s'
                             % urllib.parse.quote(name))
            self.send_header("Content-Length", str(total))
            self.end_headers()
            try:
                zip_write(self.wfile, items)
            except (BrokenPipeError, ConnectionResetError):
                pass
            return

        if u.path == "/up":
            p = real_path(root_key, rel)
            if not p or not os.path.isdir(p):
                return self._json({"ok": False, "error": "folder not found"}, 404)
            ctype = self.headers.get("Content-Type", "")
            if "multipart/form-data" not in ctype:
                return self._json({"ok": False, "error": "multipart required"}, 400)
            length = int(self.headers.get("Content-Length", 0))
            if length > MAX_UPLOAD:
                return self._json({"ok": False, "error": "file too large"}, 413)
            # cgi is deprecated, so multipart is parsed by hand here (the file field only)
            boundary = None
            for part in ctype.split(";"):
                part = part.strip()
                if part.startswith("boundary="):
                    boundary = part.split("=", 1)[1].strip('"')
            if not boundary:
                return self._json({"ok": False, "error": "no boundary"}, 400)
            mode = (q.get("mode") or ["replace"])[0]
            if mode not in ("replace", "keep"):
                mode = "replace"
            try:
                saved = stream_multipart(self.rfile, length, boundary.encode(), p, mode)
            except Exception as e:
                return self._json({"ok": False, "error": "write failed: %s" % e}, 500)
            if not saved:
                return self._json({"ok": False, "error": "no file content received"}, 400)
            return self._json({"ok": True, "saved": saved})

        # ---------- chunked upload (the foundation of resume) ----------
        if u.path == "/upstart":
            p = real_path(root_key, rel)
            if not p or not os.path.isdir(p):
                return self._json({"ok": False, "error": "folder not found"}, 404)
            name = _safe_basename((q.get("n") or [""])[0])
            if not name:
                return self._json({"ok": False, "error": "invalid file name"}, 400)
            try:
                size = int((q.get("size") or ["0"])[0])
            except ValueError:
                return self._json({"ok": False, "error": "invalid file size"}, 400)
            if size < 0 or size > MAX_UPLOAD:
                return self._json({"ok": False, "error": "file too large"}, 413)
            mode = (q.get("mode") or ["replace"])[0]
            if mode not in ("replace", "keep"):
                mode = "replace"
            resume = (q.get("resume") or ["0"])[0] == "1"
            try:
                if size == 0:                 # empty file: create the shell right away, no chunks needed
                    dest = os.path.join(p, name)
                    if os.path.isdir(dest):
                        name = _unique_name(p, name)
                        dest = os.path.join(p, name)
                    with open(dest, "wb"):
                        pass
                    return self._json({"ok": True, "name": name, "have": 0,
                                       "size": 0, "done": True})
                name, have = up_begin(p, name, size, mode, resume)
            except OSError as e:
                return self._json({"ok": False, "error": "cannot write: %s" % e}, 500)
            return self._json({"ok": True, "name": name, "have": have, "size": size})

        if u.path == "/upchunk":
            p = real_path(root_key, rel)
            if not p or not os.path.isdir(p):
                return self._json({"ok": False, "error": "folder not found"}, 404)
            name = _safe_basename((q.get("n") or [""])[0])
            try:
                off = int((q.get("off") or ["0"])[0])
                size = int((q.get("size") or ["0"])[0])
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                return self._json({"ok": False, "error": "invalid chunk parameters"}, 400)
            if (not name or size <= 0 or size > MAX_UPLOAD or off < 0
                    or length <= 0 or length > CHUNK_MAX or off + length > size):
                return self._json({"ok": False, "error": "invalid chunk parameters"}, 400)
            part = os.path.join(p, name + ".part")
            dest = os.path.join(p, name)
            try:
                have, full = up_chunk(part, self.rfile, length, off)
            except OSError as e:
                self.close_connection = True
                return self._json({"ok": False, "error": "write failed: %s" % e}, 500)
            if not full:
                # short read: the client may have dropped, or the offset is off. Report have honestly
                self.close_connection = True
                return self._json({"ok": False, "error": "chunk incomplete", "have": have}, 409)
            if have >= size:
                try:
                    os.replace(part, dest)
                except OSError as e:
                    return self._json({"ok": False, "error": "finalize failed: %s" % e}, 500)
                return self._json({"ok": True, "have": have, "done": True})
            return self._json({"ok": True, "have": have, "done": False})

        self.send_error(404)

    # GET also handles delete / rename / mkdir (the front end just uses fetch GET)
    def do_GET(self):
        if not check_auth(self):
            return ask_auth(self)
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        root_key = (q.get("root") or ["card1"])[0]
        rel = (q.get("p") or [""])[0]

        if u.path == "/logout":
            cookie = self.headers.get("Cookie", "")
            for part in cookie.split(";"):
                if part.strip().startswith("session="):
                    SESSIONS.pop(part.strip().split("=", 1)[1], None)
            self.send_response(302)
            self.send_header("Location", "/")
            self.send_header("Set-Cookie", "session=; Max-Age=0; Path=/")
            self.end_headers()
            return

        if u.path == "/search":
            # name search: walk the current folder (p is empty when Whole card is ticked)
            kw = (q.get("q") or [""])[0].strip()
            if not kw:
                return self._json({"ok": False, "error": "type a keyword to search for"}, 400)
            if len(kw) > 100:
                kw = kw[:100]
            res = search_tree(root_key, rel, kw)
            if res is None:
                return self._json({"ok": False, "error": "folder not found"}, 404)
            return self._json(res)

        if u.path == "/ls":
            # snapshot the folder before uploading so the front end can detect conflicts
            p = real_path(root_key, rel)
            if not p or not os.path.isdir(p):
                return self._json({"ok": False, "error": "folder not found"}, 404)
            try:
                names = os.listdir(p)
            except OSError as e:
                return self._json({"ok": False, "error": str(e)}, 500)
            return self._json({"ok": True, "names": names})

        if u.path in ("/del", "/rn", "/mk"):
            p = real_path(root_key, rel)
            base = root_path(root_key)
            if p is None:
                return self._json({"ok": False, "error": "invalid path"}, 400)
            try:
                if u.path == "/mk":
                    n = os.path.basename((q.get("n") or [""])[0])
                    target = p if os.path.isdir(p) else os.path.dirname(p)
                    if not n:
                        return self._json({"ok": False, "error": "invalid name"}, 400)
                    os.mkdir(os.path.join(target, n))
                else:
                    if p == base:
                        return self._json({"ok": False, "error": "cannot act on the root folder"}, 400)
                    if u.path == "/del":
                        if os.path.isdir(p):
                            shutil.rmtree(p)
                        else:
                            os.remove(p)
                    elif u.path == "/rn":
                        n = os.path.basename((q.get("n") or [""])[0])
                        dest = os.path.join(os.path.dirname(p), n)
                        if not n or os.path.exists(dest):
                            return self._json({"ok": False, "error": "invalid name, or it already exists"}, 400)
                        os.rename(p, dest)
                return self._json({"ok": True})
            except Exception as e:
                return self._json({"ok": False, "error": str(e)}, 500)

        if u.path in ("/cp", "/mv"):
            # copy / move on the device: both ends live on its cards, the browser sends one request.
            # args: root/p is the source, toRoot/to the target folder (toRoot omitted = same root)
            src = real_path(root_key, rel)
            if src is None:
                return self._json({"ok": False, "error": "invalid path"}, 400)
            src_base = root_path(root_key)
            if not os.path.exists(src):
                return self._json({"ok": False, "error": "source not found"}, 404)
            if src == src_base:
                return self._json({"ok": False, "error": "cannot copy or move the root folder"}, 400)
            to_root = (q.get("toRoot") or [root_key])[0]
            dst_dir = real_path(to_root, (q.get("to") or [""])[0])
            if not dst_dir or not os.path.isdir(dst_dir):
                return self._json({"ok": False, "error": "target folder not found"}, 404)
            if os.path.isdir(src) and (dst_dir == src or dst_dir.startswith(src + os.sep)):
                return self._json({"ok": False, "error": "cannot put a folder inside itself"}, 400)
            moving = (u.path == "/mv")
            if moving and os.path.dirname(src) == dst_dir:
                return self._json({"ok": False, "error": "it is already in this folder"}, 400)
            try:
                got = transfer(src, dst_dir, move=moving)
            except Exception as e:
                return self._json({"ok": False, "error": str(e)}, 500)
            return self._json({"ok": True, "name": got})

        if u.path == "/upart":
            # resume probe: return bytes on disk so the front end knows where to continue
            p = real_path(root_key, rel)
            if not p or not os.path.isdir(p):
                return self._json({"ok": False, "error": "folder not found"}, 404)
            name = _safe_basename((q.get("n") or [""])[0])
            if not name:
                return self._json({"ok": False, "error": "invalid file name"}, 400)
            part = os.path.join(p, name + ".part")
            return self._json({"ok": True, "have": _part_size(part),
                               "exists": os.path.exists(part),
                               "done": os.path.exists(os.path.join(p, name))})

        if u.path == "/updrop":
            # delete a resume cache file (the user picked Not needed on an old task)
            p = real_path(root_key, rel)
            if not p or not os.path.isdir(p):
                return self._json({"ok": False, "error": "folder not found"}, 404)
            name = _safe_basename((q.get("n") or [""])[0])
            if not name:
                return self._json({"ok": False, "error": "invalid file name"}, 400)
            part = os.path.join(p, name + ".part")
            removed = _part_size(part)
            try:
                if os.path.exists(part):
                    os.remove(part)
            except OSError as e:
                return self._json({"ok": False, "error": str(e)}, 500)
            return self._json({"ok": True, "removed": removed})

        if u.path == "/dl":
            p = real_path(root_key, rel)
            if not p:
                return self.send_error(404, "Not found")
            if os.path.isdir(p):
                # zip the whole folder and stream it while building
                items, total = zip_plan(p)
                name = (os.path.basename(p.rstrip("/")) or "root") + ".zip"
                self.send_response(200)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Disposition", 'attachment; filename*=UTF-8\'\'%s'
                                 % urllib.parse.quote(name))
                self.send_header("Content-Length", str(total))
                self.end_headers()
                try:
                    zip_write(self.wfile, items)
                except (BrokenPipeError, ConnectionResetError):
                    pass
                return
            if not os.path.isfile(p):
                return self.send_error(404, "File not found")
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Disposition", 'attachment; filename*=UTF-8\'\'%s'
                             % urllib.parse.quote(os.path.basename(p)))
            self.send_header("Content-Length", str(os.path.getsize(p)))
            self.end_headers()
            try:
                with open(p, "rb") as f:
                    while True:
                        b = f.read(1024 * 1024)
                        if not b:
                            break
                        self.wfile.write(b)
            except (BrokenPipeError, ConnectionResetError):
                pass
            return

        if u.path in ("/", "/index.html"):
            p = real_path(root_key, rel)
            if p is None:
                root_key, rel = "card1", ""
                p = real_path(root_key, rel)
            if p is None or not os.path.isdir(p):
                return self.send_error(404, "Directory not found")
            try:
                # .part is a resume cache and must never show up in a listing
                names = [x for x in os.listdir(p) if not x.endswith(".part")]
                names.sort(key=lambda x: (not os.path.isdir(os.path.join(p, x)), x.lower()))
            except OSError:
                names = []
            entries = []
            for n in names:
                fp = os.path.join(p, n)
                try:
                    stt = os.stat(fp)
                    entries.append((n, os.path.isdir(fp), stt.st_size,
                                    __import__("time").strftime("%m-%d %H:%M",
                                                                __import__("time").localtime(stt.st_mtime)),
                                    stt.st_mtime))
                except OSError:
                    pass
            cookie = self.headers.get("Cookie", "") or ""
            is_app = ("bfm_app=1" in cookie) or (q.get("app", [""])[0] == "1")
            body = render_index(root_key, rel, entries, q.get("msg", [""])[0], app=is_app).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        self.send_error(404)


def daemonize():
    """Double fork into a daemon: leave the terminal, session and process group so the launcher cannot reap us."""
    try:
        pid = os.fork()
        if pid > 0:
            os._exit(0)
    except OSError:
        os._exit(1)
    os.setsid()
    try:
        pid = os.fork()
        if pid > 0:
            os._exit(0)
    except OSError:
        os._exit(1)
    # redirect the standard streams
    devnull = os.open(os.devnull, os.O_RDWR)
    os.dup2(devnull, 0)
    os.makedirs(STATE_DIR, exist_ok=True)
    log = open(os.path.join(STATE_DIR, "BananaFileManager.log"), "a")
    os.dup2(log.fileno(), 1)
    os.dup2(log.fileno(), 2)
    # write the pid file
    with open(os.path.join(STATE_DIR, "BananaFileManager.pid"), "w") as f:
        f.write(str(os.getpid()))


def make_certificate():
    """Make the self-signed certificate once, into data/cert, so no private key ships.

    BananaOS carries openssl; a machine without it runs the plain port only, which is
    the faster one on a LAN anyway. Returns True when a certificate is there.
    """
    if os.path.exists(CERT) and os.path.exists(KEY):
        return True
    openssl = shutil.which("openssl")
    if not openssl:
        return False
    try:
        os.makedirs(CERT_DIR, exist_ok=True)
        ips = [ip for ip in local_addresses() if ip != "127.0.0.1"] or ["127.0.0.1"]
        san = ",".join(["DNS:bananafilemanager"] + ["IP:" + ip for ip in ips])
        base = [openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                "-days", "3650", "-subj", "/CN=BananaFileManager",
                "-keyout", KEY, "-out", CERT]
        # -addext came with openssl 1.1.1: the certificate names the address the
        # handheld has now, so a browser is warned about the self-signing only
        r = subprocess.run(base + ["-addext", "subjectAltName=" + san],
                           capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(CERT):
            for p in (CERT, KEY):
                try:
                    os.remove(p)
                except OSError:
                    pass
            r = subprocess.run(base, capture_output=True, text=True)
        if r.returncode != 0:
            print("[warn] openssl could not make a certificate: %s"
                  % (r.stderr or "").strip()[:200], flush=True)
    except Exception:
        traceback.print_exc()
    return os.path.exists(CERT) and os.path.exists(KEY)


def serve_forever_once():
    # the plain port comes up first: it always works and it is the faster one
    plain = http.server.ThreadingHTTPServer(("0.0.0.0", HTTP_PORT), Handler)
    plain.daemon_threads = True
    https = None
    # BFM_HTTPS_PORT=0 opens no TLS port, just the plain one
    if PORT and make_certificate():
        try:
            ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            ctx.load_cert_chain(CERT, KEY)
            https = http.server.ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
            https.daemon_threads = True
            https.socket = ctx.wrap_socket(https.socket, server_side=True)
        except Exception:
            traceback.print_exc()
            https = None
    elif PORT:
        print("[warn] no certificate: only http://<ip>:%d/ is listening" % HTTP_PORT, flush=True)
    if https:
        # the handheld CPU is weak and TLS eats ~30% of the bandwidth, so both stay open
        threading.Thread(target=https.serve_forever, daemon=True).start()
    plain.serve_forever()


def supervise():
    """Supervisor loop: restart the server if it ever dies (OOM, crash), no Ports menu needed."""
    stop = {"v": False}
    cur = {"pid": 0}

    def on_term(signum, frame):
        stop["v"] = True
        p = cur["pid"]
        if p:
            try:
                os.kill(p, signal.SIGTERM)
            except OSError:
                pass

    signal.signal(signal.SIGTERM, on_term)
    signal.signal(signal.SIGINT, on_term)

    while not stop["v"]:
        pid = os.fork()
        if pid == 0:
            # the child runs the real server; signals go back to default, the parent forwards them
            try:
                signal.signal(signal.SIGTERM, signal.SIG_DFL)
                signal.signal(signal.SIGINT, signal.SIG_DFL)
            except Exception:
                pass
            try:
                serve_forever_once()
            except BaseException:
                traceback.print_exc()
            os._exit(0)
        cur["pid"] = pid
        try:
            os.waitpid(pid, 0)
        except OSError:
            pass
        cur["pid"] = 0
        if stop["v"]:
            break
        print("[supervisor] server exited, restarting in 2 seconds", flush=True)
        time.sleep(2)


def main():
    if "--daemon" in sys.argv:
        daemonize()
    os.makedirs(STATE_DIR, exist_ok=True)
    tls = bool(PORT) and make_certificate()
    ips = local_addresses() or ["<handheld-ip>"]
    print("BananaFileManager is up:")
    for ip in ips:
        if ip != "127.0.0.1":
            print("  http://%s:%d/   (plain HTTP, faster)" % (ip, HTTP_PORT))
            if tls:
                print("  https://%s:%d/" % (ip, PORT))
    if not tls:
        print("  no https: %s, use the http one"
              % ("BFM_HTTPS_PORT=0" if not PORT else "no openssl here"))
    if USER:
        print("Login: %s / %s" % (USER, PASSWORD))
    else:
        print("No user or password set: just open it in a browser")
    print("Ctrl+C to stop", flush=True)
    if "--no-supervise" in sys.argv:
        try:
            serve_forever_once()
        except KeyboardInterrupt:
            print("\nStopped")
        return
    supervise()


if __name__ == "__main__":
    main()
