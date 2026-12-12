#!/usr/bin/env python3
"""Build the package the BananaOS Store downloads.

    python3 tools/make-store-package.py 2.1

Writes dist/BananaFileManager-2.1-aarch64.zip: one root folder (BananaFileManager/)
holding the server, launch.sh and stop.sh, VERSION and the 256 px icon. The name is
the `asset` in BananaLinux's store/catalog.json, so the two have to agree:

    "asset": "BananaFileManager-{version}-aarch64.zip"

No certificate, no PySDL2, no font: the on-device menu is banana-ui's, and the
certificate is made on the handheld's first start (see make_certificate()).
"""
import os
import stat
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(HERE)
PKG = "BananaFileManager"

FILES = [
    ("BananaFileManager-en/BananaFileManager.py", PKG + "/BananaFileManager.py", 0o644),
    ("store/launch.sh", PKG + "/launch.sh", 0o755),
    ("store/stop.sh", PKG + "/stop.sh", 0o755),
    ("store/README.md", PKG + "/README.md", 0o644),
    ("BananaFileManager-en/images/BananaFileManager.png", PKG + "/images/icon-256.png", 0o644),
]


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else ""
    if not version:
        raise SystemExit("usage: make-store-package.py <version>   e.g. 2.1")
    out_dir = os.path.join(ROOT_DIR, "dist")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "BananaFileManager-%s-aarch64.zip" % version)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for src, name, mode in FILES:
            path = os.path.join(ROOT_DIR, src)
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 12, 0, 0, 0))
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            with open(path, "rb") as f:
                z.writestr(info, f.read())
        info = zipfile.ZipInfo(PKG + "/VERSION", date_time=(2026, 12, 12, 0, 0, 0))
        info.external_attr = (stat.S_IFREG | 0o644) << 16
        z.writestr(info, version + "\n")
    size = os.path.getsize(out)
    print("%s  %d bytes" % (os.path.relpath(out, ROOT_DIR), size))


if __name__ == "__main__":
    main()
