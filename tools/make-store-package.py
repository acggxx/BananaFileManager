#!/usr/bin/env python3
"""Build BananaFileManager-<version>-aarch64.zip (BananaOS Store package)."""
import os
import stat
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(HERE)
PKG = "BananaFileManager"

FILES = [
    ("BananaFileManager/BananaFileManager.py", PKG + "/BananaFileManager.py", 0o644),
    ("BananaFileManager/i18n.py", PKG + "/i18n.py", 0o644),
    ("BananaFileManager/library.py", PKG + "/library.py", 0o644),
    ("BananaFileManager/store.py", PKG + "/store.py", 0o644),
    ("BananaFileManager/store-catalog/catalog.json", PKG + "/store-catalog/catalog.json", 0o644),
    ("BananaFileManager/themes.py", PKG + "/themes.py", 0o644),
    ("BananaFileManager/awake.py", PKG + "/awake.py", 0o644),
    ("BananaFileManager/media.py", PKG + "/media.py", 0o644),
    ("BananaFileManager/media_index.json.gz", PKG + "/media_index.json.gz", 0o644),
    ("BananaFileManager/media_online.py", PKG + "/media_online.py", 0o644),
    ("BananaFileManager/menu.py", PKG + "/menu.py", 0o644),
    ("BananaFileManager/start.sh", PKG + "/start.sh", 0o755),
    ("BananaFileManager/stop.sh", PKG + "/stop.sh", 0o755),
    ("store/launch.sh", PKG + "/launch.sh", 0o755),
    ("store/README.md", PKG + "/README.md", 0o644),
    ("BananaFileManager/images/BananaFileManager.png", PKG + "/images/icon-256.png", 0o644),
    ("BananaFileManager/images/BananaFileManager.png", PKG + "/images/BananaFileManager.png", 0o644),
    ("BananaFileManager/fonts/PixelifySans-Medium.ttf", PKG + "/fonts/PixelifySans-Medium.ttf", 0o644),
    ("BananaFileManager/cert/cert.pem", PKG + "/cert/cert.pem", 0o644),
    ("BananaFileManager/cert/key.pem", PKG + "/cert/key.pem", 0o600),
]
for f in sorted(os.listdir(os.path.join(ROOT_DIR, "BananaFileManager", "default-theme"))):
    if f.lower().endswith(".zip"):
        FILES.append(("BananaFileManager/default-theme/" + f, PKG + "/default-theme/" + f, 0o644))
for dp, _, fs in os.walk(os.path.join(ROOT_DIR, "BananaFileManager", "libs", "sdl2")):
    for f in sorted(fs):
        if f.endswith(".py"):
            src = os.path.join(dp, f)
            rel = os.path.relpath(src, ROOT_DIR).replace(os.sep, "/")
            dst = rel  # BananaFileManager/libs/sdl2/...
            FILES.append((rel, dst, 0o644))


def _add_usb_net_files():
    FILES.append(("BananaFileManager/usb_net/usb_net.sh", PKG + "/usb_net/usb_net.sh", 0o755))
    FILES.append(("BananaFileManager/usb_net/usb_dhcp.py", PKG + "/usb_net/usb_dhcp.py", 0o755))
    ko_root = os.path.join(ROOT_DIR, "BananaFileManager", "usb_net", "ko")
    for dp, dns, fs in os.walk(ko_root):
        dns.sort()
        for ko in sorted(fs):
            if ko.endswith(".ko"):
                src_abs = os.path.join(dp, ko)
                src_rel = os.path.relpath(src_abs, ROOT_DIR).replace(os.sep, "/")
                dst_rel = PKG + "/usb_net/ko/" + os.path.relpath(src_abs, ko_root).replace(os.sep, "/")
                FILES.append((src_rel, dst_rel, 0o644))

_add_usb_net_files()


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else "3.0"
    out_dir = os.path.join(ROOT_DIR, "dist")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "BananaFileManager-%s-aarch64.zip" % version)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        seen = set()
        for src, name, mode in FILES:
            if name in seen:
                continue
            seen.add(name)
            path = os.path.join(ROOT_DIR, src)
            if not os.path.isfile(path):
                raise SystemExit("missing file for store package: " + src)
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 27, 0, 0, 0))
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            with open(path, "rb") as f:
                z.writestr(info, f.read())
        info = zipfile.ZipInfo(PKG + "/VERSION", date_time=(2026, 12, 27, 0, 0, 0))
        info.external_attr = (stat.S_IFREG | 0o644) << 16
        z.writestr(info, version + "\n")
    print("%s  %d bytes" % (os.path.relpath(out, ROOT_DIR), os.path.getsize(out)))


if __name__ == "__main__":
    main()
