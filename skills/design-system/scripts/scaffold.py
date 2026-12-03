#!/usr/bin/env python3
"""Start a system's source from the tested starter kit.

Usage:
  python3 scaffold.py <system-dir> --prefix ac

Creates <dir>/project, <dir>/src, <dir>/build and copies into src/:
  runtime.js                      shared helpers
  components/01-actions.js … 06-data.js   all 38 components (+ Radio, AvatarGroup)
  styles/00-base.css … 06-data.css        token-only styles
  types/01-actions.d.ts … 06-data.d.ts    prop docs
with the CSS class prefix renamed from "fw" to --prefix.

The starter is a STARTING POINT, not the result: restyle styles/*.css to the
brand's personality (foundations.md: resting style, radius use, density,
button shape, motion) and keep every state. build.py setup calls this and also
copies the README/preview templates. Refuses to overwrite an existing src/.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(os.path.dirname(HERE), "templates")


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
    print(f"scaffolded {count} files into {src} with prefix '{a.prefix}'")
    print("next: restyle src/styles/*.css for the brand, then assemble.py")


if __name__ == "__main__":
    main()
