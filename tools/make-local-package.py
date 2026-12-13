#!/usr/bin/env python3
"""Build the "drop it in /data" package: unzip, put the folder at the root, run it.

    python3 tools/make-local-package.py 2.1.1            # Chinese edition
    python3 tools/make-local-package.py 2.1.1 en         # English edition

Writes dist/BananaFileManager-<version>-直接放根目录.zip (or ...-en-...zip): one
root folder BananaFileManager/ holding the whole app -- server, on-device menu,
start/stop scripts, the Ports launcher, the bundled sdl2, the fonts and the
shipped certificate -- plus a VERSION file.

Unlike the Store package this is the complete folder, so nothing else has to be
installed: `unzip` it into /data and /data/BananaFileManager works, `sh
start.sh` brings the server up. __pycache__ and install.sh are left out: the
first is machine noise, the second is for the tar.gz flow this replaces.

The README travels with the package, but its screenshot section does not: the
pictures live in docs/screenshots/ at the repo root and would be dead links
inside the zip, so that block is cut.
"""
import os
import re
import stat
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(HERE)
PKG = "BananaFileManager"
SKIP_DIRS = {"__pycache__", ".git"}
SKIP_FILES = {"install.sh"}
DATE = (2026, 12, 13, 0, 0, 0)
SHOTS = re.compile(r"^## (截图|Screenshots)\s*$", re.M)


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
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for path, name, mode in entries:
            info = zipfile.ZipInfo(name, date_time=DATE)
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            if name.endswith("README.md"):
                with open(path, encoding="utf-8") as f:
                    z.writestr(info, clean_readme(f.read()))
                continue
            with open(path, "rb") as f:
                z.writestr(info, f.read())
        info = zipfile.ZipInfo(PKG + "/VERSION", date_time=DATE)
        info.external_attr = (stat.S_IFREG | 0o644) << 16
        z.writestr(info, version + "\n")

    print("%s  %d files  %d bytes" % (os.path.relpath(out, ROOT_DIR), len(entries) + 1,
                                      os.path.getsize(out)))


if __name__ == "__main__":
    main()
