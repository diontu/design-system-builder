#!/usr/bin/env python3
"""Start a system's source from the tested starter kit.

Usage:
  python3 scaffold.py <system-dir> --prefix ac

Creates <dir>/project, <dir>/src, <dir>/build and copies into src/:
  runtime.js                      shared helpers
  components/01-actions.js … 06-data.js   all 38 components (+ Radio, AvatarGroup)
  styles/00-base.css … 06-data.css        token-only styles
  types/01-actions.d.ts … 06-data.d.ts    prop docs
with the CSS class prefix renamed from "fw" to --prefix, and the libraries some
components are built on (NavBar, Tooltip, Drawer, Table) into
project/components/lib/, listed in order in build/libraries.json.

The starter is a STARTING POINT, not the result: restyle styles/*.css to the
brand's personality (foundations.md: resting style, radius use, density,
button shape, motion) and keep every state. build.py setup calls this and also
copies the README/preview templates. Refuses to overwrite an existing src/.
"""
import argparse
import json
import os
import shutil
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(os.path.dirname(HERE), "templates")


def copy_libraries(root):
    """Pre-built library scripts → project/components/lib/, their list → build/libraries.json."""
    lib_src = os.path.join(TEMPLATES, "lib")
    libs = json.load(open(os.path.join(lib_src, "libraries.json"), encoding="utf-8"))
    dest = os.path.join(root, "project", "components", "lib")
    os.makedirs(dest, exist_ok=True)
    for lib in libs:
        shutil.copyfile(os.path.join(lib_src, os.path.basename(lib["file"])), os.path.join(dest, os.path.basename(lib["file"])))
    os.makedirs(os.path.join(root, "build"), exist_ok=True)
    with open(os.path.join(root, "build", "libraries.json"), "w", encoding="utf-8") as f:
        json.dump(libs, f, indent=1)
        f.write("\n")
    return libs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--prefix", required=True)
    a = ap.parse_args()
    if not re.match(r"^[a-z]{2,4}$", a.prefix):
        sys.exit("scaffold: --prefix must be 2–4 lowercase letters")
    root = os.path.abspath(a.root)
    src = os.path.join(root, "src")
    if os.path.exists(src) and os.listdir(src):
        sys.exit(f"scaffold: {src} already has files; not overwriting")
    for d in ("project", "build", "src"):
        os.makedirs(os.path.join(root, d), exist_ok=True)
    count = 0
    runtime = open(os.path.join(TEMPLATES, "runtime.js"), encoding="utf-8").read()
    with open(os.path.join(src, "runtime.js"), "w", encoding="utf-8") as f:
        f.write(re.sub(r"(?<![A-Za-z0-9])fw(?=-|\")", a.prefix, runtime))
    for sub in ("components", "styles", "types"):
        os.makedirs(os.path.join(src, sub), exist_ok=True)
        for fn in sorted(os.listdir(os.path.join(TEMPLATES, "starter", sub))):
            text = open(os.path.join(TEMPLATES, "starter", sub, fn), encoding="utf-8").read()
            # class names (.fw-x / "fw-x") and generated id prefixes ("fw" + id)
            text = re.sub(r"(?<![A-Za-z0-9])fw(?=-|\")", a.prefix, text)
            with open(os.path.join(src, sub, fn), "w", encoding="utf-8") as f:
                f.write(text)
            count += 1
    libs = copy_libraries(root)
    print(f"scaffolded {count} files into {src} with prefix '{a.prefix}', and {len(libs)} libraries into project/components/lib/")
    print("next: restyle src/styles/*.css for the brand, then assemble.py")


if __name__ == "__main__":
    if sys.platform == "win32" and not sys.flags.utf8_mode:  # Windows: read and write every file as UTF-8
        import subprocess
        sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv, env=dict(os.environ, PYTHONUTF8="1")))
    main()
