#!/usr/bin/env python3
"""Build BananaFileManager-<version>-直接放根目录.zip (drop into /data package; Release asset: -rootdir.zip)."""
import os
import stat
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(HERE)
PKG = "BananaFileManager"
SKIP_DIRS = {"__pycache__", ".git"}
DATE = (2026, 12, 27, 0, 0, 0)


def collect(src_dir):
    out = []
    for base, dirs, files in os.walk(src_dir):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if name.endswith(".miora") or name in ("README-FIRST.txt", "VERSION"):
                continue
            path = os.path.join(base, name)
            rel = os.path.relpath(path, src_dir).replace(os.sep, "/")
            mode = 0o755 if name.endswith(".sh") else 0o644
            out.append((path, PKG + "/" + rel, mode))
    return out


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else "3.0"
    src_dir = os.path.join(ROOT_DIR, PKG)
    out_dir = os.path.join(ROOT_DIR, "dist")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "BananaFileManager-%s-直接放根目录.zip" % version)
    entries = collect(src_dir)
    extras = [
        (os.path.join(src_dir, "README-FIRST.txt"), "README-FIRST.txt", 0o644),
        (os.path.join(src_dir, "ports", "BananaFileManager.sh"), "roms/ports/BananaFileManager.sh", 0o755),
        (os.path.join(src_dir, "images", "BananaFileManager.png"), "roms/ports/images/BananaFileManager.png", 0o644),
    ]
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path, name, mode in entries + extras:
            info = zipfile.ZipInfo(name, date_time=DATE)
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            with open(path, "rb") as f:
                z.writestr(info, f.read())
        # include VERSION too for rootdir installs that want version display
        info = zipfile.ZipInfo(PKG + "/VERSION", date_time=DATE)
        info.external_attr = (stat.S_IFREG | 0o644) << 16
        z.writestr(info, version + "\n")
    print("%s  %d bytes" % (os.path.relpath(out, ROOT_DIR), os.path.getsize(out)))


if __name__ == "__main__":
    main()
