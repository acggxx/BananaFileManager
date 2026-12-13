#!/usr/bin/env python3
"""Build the "drop it in /data" package: unzip, put the folders at the root, run it.

    python3 tools/make-local-package.py 2.1.1            # Chinese edition
    python3 tools/make-local-package.py 2.1.1 en         # English edition

Writes dist/BananaFileManager-<version>-直接放根目录.zip (or ...-en-...zip). The
layout is the one the 2.1 folder edition used:

    BananaFileManager/                      the whole app: server, on-device menu,
                                            start/stop scripts, install.sh, the
                                            bundled sdl2, fonts, the shipped cert
    README-FIRST-直接放根目录.txt            what to do with it, version history
    roms/ports/BananaFileManager.sh         the Ports menu entry
    roms/ports/images/BananaFileManager.png  its tile

There is no VERSION file on purpose: that belongs to the Store package, which
reads it to pick a release. Here the version only appears in the README-FIRST
title, written from the argument below so it cannot drift.

The README travels with the package, but its screenshot section does not: the
pictures live in docs/screenshots/ at the repo root and would be dead links
inside the zip, so that block is cut. __pycache__ is machine noise and is
skipped.
"""
import os
import re
import stat
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(HERE)
PKG = "BananaFileManager"
FIRST = "README-FIRST-直接放根目录.txt"
SKIP_DIRS = {"__pycache__", ".git"}
SKIP_FILES = {FIRST}
DATE = (2026, 12, 13, 0, 0, 0)
SHOTS = re.compile(r"^## (截图|Screenshots)\s*$", re.M)
FIRST_LINE = re.compile(r"^BananaFileManager [0-9][0-9.]* —— ", re.M)


def clean_readme(text):
    """Drop the screenshot block: those images are not in the package."""
    m = SHOTS.search(text)
    if not m:
        return text
    nxt = re.compile(r"^## ", re.M).search(text, m.end())
    return text[:m.start()] + (text[nxt.start():] if nxt else "")


def collect(src_dir):
    """Every file under src_dir as (absolute path, path inside the zip, mode)."""
    out = []
    for base, dirs, files in os.walk(src_dir):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if name in SKIP_FILES:
                continue
            path = os.path.join(base, name)
            rel = os.path.relpath(path, src_dir).replace(os.sep, "/")
            mode = 0o755 if name.endswith(".sh") else 0o644
            out.append((path, PKG + "/" + rel, mode))
    return out


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: make-local-package.py <version> [en]")
    version = sys.argv[1]
    edition = "en" if len(sys.argv) > 2 and sys.argv[2] == "en" else "zh"
    src_dir = os.path.join(ROOT_DIR, "BananaFileManager-%s" % edition)
    if not os.path.isdir(src_dir):
        raise SystemExit("no such edition folder: %s" % src_dir)

    out_dir = os.path.join(ROOT_DIR, "dist")
    os.makedirs(out_dir, exist_ok=True)
    tag = "" if edition == "zh" else "-en"
    out = os.path.join(out_dir, "BananaFileManager-%s%s-直接放根目录.zip" % (version, tag))

    entries = collect(src_dir)
    extras = [
        (os.path.join(src_dir, FIRST), FIRST, 0o644),
        (os.path.join(src_dir, "ports", "BananaFileManager.sh"),
         "roms/ports/BananaFileManager.sh", 0o755),
        (os.path.join(src_dir, "images", "BananaFileManager.png"),
         "roms/ports/images/BananaFileManager.png", 0o644),
    ]
    for path, name, _ in extras:
        if not os.path.isfile(path):
            raise SystemExit("missing for the package: %s" % path)

    def put(z, info, data):
        z.writestr(info, data)

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path, name, mode in entries:
            info = zipfile.ZipInfo(name, date_time=DATE)
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            if name.endswith("README.md"):
                with open(path, encoding="utf-8") as f:
                    put(z, info, clean_readme(f.read()))
                continue
            with open(path, "rb") as f:
                put(z, info, f.read())
        for path, name, mode in extras:
            info = zipfile.ZipInfo(name, date_time=DATE)
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            if name == FIRST:
                with open(path, encoding="utf-8") as f:
                    text = f.read().replace("\r\n", "\n")
                text = FIRST_LINE.sub("BananaFileManager %s —— " % version, text, count=1)
                put(z, info, text)
                continue
            with open(path, "rb") as f:
                put(z, info, f.read())

    print("%s  %d files  %d bytes" % (os.path.relpath(out, ROOT_DIR),
                                      len(entries) + len(extras), os.path.getsize(out)))


if __name__ == "__main__":
    main()
