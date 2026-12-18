#!/usr/bin/env python3
"""Build the add-on zip that Blender's Install from Disk takes.

    python tools/build_zip.py              # tag from bl_info, e.g. v0.1.0
    python tools/build_zip.py --tag v0.1.0 # fails unless bl_info and the
                                           # manifest both say 0.1.0

Writes dist/pd_blendtools_<tag>.zip with one top folder, pd_blendtools/,
holding the tracked files (git ls-files) minus the repo-only ones below.
The add-on imports itself as `pd_blendtools`, so that folder name is the
whole point: GitHub's Code > Download ZIP unpacks as pd_blendtools-<branch>
and carries blender_manifest.toml, and neither loads.

Standard library only; runs the same on Windows, macOS and Linux.
"""

import argparse
import ast
import fnmatch
import os
import re
import subprocess
import sys
import time
import zipfile

PACKAGE = "pd_blendtools"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Tracked, but not part of the installed add-on. The manifest stays out on
# purpose: with it, Blender 4.2+ installs the zip as an extension under
# bl_ext.<repo>.pd_blendtools, and the add-on's absolute imports break.
EXCLUDE = [
    "blender_manifest.toml",
    ".gitignore",
    ".gitattributes",
    ".github/*",
    "tools/*",
    "dist/*",
    "*.patch",
    "*/__pycache__/*",
    "__pycache__/*",
    "*.pyc",
]


def excluded(path):
    return any(fnmatch.fnmatch(path, pat) for pat in EXCLUDE)


def git(*args):
    return subprocess.run(
        ["git", *args], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout


def bl_info_version():
    tree = ast.parse(open(os.path.join(ROOT, "__init__.py"), encoding="utf-8").read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "bl_info" for t in node.targets
        ):
            info = ast.literal_eval(node.value)
            return ".".join(str(n) for n in info["version"])
    sys.exit("build_zip: no bl_info in __init__.py")


def manifest_version():
    path = os.path.join(ROOT, "blender_manifest.toml")
    if not os.path.exists(path):
        return None
    m = re.search(r'^version\s*=\s*"([^"]+)"', open(path, encoding="utf-8").read(), re.M)
    return m.group(1) if m else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--tag", help="release tag, vX.Y.Z; must match bl_info")
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"), help="output folder")
    args = ap.parse_args()

    version = bl_info_version()
    tag = args.tag or "v" + version
    if tag != "v" + version:
        sys.exit(f"build_zip: tag {tag} but bl_info version is {version}")
    mver = manifest_version()
    if mver is not None and mver != version:
        sys.exit(f"build_zip: bl_info says {version} but blender_manifest.toml says {mver}")

    files = [f for f in git("ls-files", "-z").split("\0") if f]
    files = [f for f in files if not excluded(f)]
    missing = [f for f in files if not os.path.isfile(os.path.join(ROOT, f))]
    if missing:
        sys.exit("build_zip: tracked but missing from the work tree: " + ", ".join(missing))
    if git("status", "--porcelain", "--untracked-files=no").strip():
        print("build_zip: note: work tree has uncommitted changes; they go in the zip")

    # Same timestamp on every entry (the commit's), so a rebuild of one
    # commit gives the same zip.
    stamp = int(git("log", "-1", "--format=%ct").strip() or time.time())
    date_time = time.gmtime(max(stamp, 315532800))[:6]  # zip can't go before 1980

    os.makedirs(args.out, exist_ok=True)
    out = os.path.join(args.out, f"{PACKAGE}_{tag}.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(files):
            info = zipfile.ZipInfo(f"{PACKAGE}/{f}", date_time)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            with open(os.path.join(ROOT, f), "rb") as fh:
                zf.writestr(info, fh.read())

    print(f"{out}: {len(files)} files")


if __name__ == "__main__":
    main()
