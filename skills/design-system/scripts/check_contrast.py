#!/usr/bin/env python3
"""Check every declared text/UI color pair in every theme (WCAG 2).

Usage:
  python3 check_contrast.py <system-dir>

Reads <dir>/project/tokens.json and <dir>/build/contrast-pairs.json
([{"fg","bg","kind": "text"|"large"|"ui"}]), adds every on-X / X pair it
finds automatically, and checks each pair in every theme:
  text  >= 4.5:1    large (24px+, or bold 19px+) >= 3:1    ui (borders, focus, icons) >= 3:1
Pairs listed in <dir>/build/exceptions.json with rule "AP-A11Y-01" and a
matching "scope" ("fg on bg") are reported as intentional, not failures.
Exit code 1 when anything fails.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from colorlib import ColorTokens, contrast  # noqa: E402

MIN = {"text": 4.5, "large": 3.0, "ui": 3.0}


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    root = sys.argv[1]
    tokens = json.load(open(os.path.join(root, "project", "tokens.json")))
    ct = ColorTokens(tokens)
    pairs_path = os.path.join(root, "build", "contrast-pairs.json")
    pairs = json.load(open(pairs_path)) if os.path.exists(pairs_path) else []
    exc_path = os.path.join(root, "build", "exceptions.json")
    exceptions = json.load(open(exc_path)) if os.path.exists(exc_path) else []
    excepted = {e.get("scope") for e in exceptions if e.get("rule") == "AP-A11Y-01"}

    seen = {(p["fg"], p["bg"]) for p in pairs}
    for name in ct.raw:
        if name.startswith("on-"):
            base = name[3:]
            for fill in (base, base + "-hover", base + "-active"):
                if fill in ct.raw and (name, fill) not in seen:
                    pairs.append({"fg": name, "bg": fill, "kind": "text"})
                    seen.add((name, fill))

    failures, passed, intentional, missing = [], 0, [], []
    for p in pairs:
        kind = p.get("kind", "text")
        need = MIN.get(kind, 4.5)
        for theme in ct.themes:
            fg, bg = ct.rgba(p["fg"], theme), ct.rgba(p["bg"], theme)
            if fg is None or bg is None:
                missing.append(f'{p["fg"]} on {p["bg"]} [{theme}]: token missing or unparseable')
                continue
            ratio = contrast(fg, bg)
            label = f'{p["fg"]} on {p["bg"]} [{theme}] {ratio:.2f}:1 (needs {need}:1, {kind})'
            if ratio + 1e-9 >= need:
                passed += 1
            elif f'{p["fg"]} on {p["bg"]}' in excepted:
                intentional.append(label)
            else:
                failures.append(label)

    print(f"contrast: {passed} pair-checks pass across themes {', '.join(ct.themes)}")
    for m in missing:
        print("  MISSING", m)
    for i in intentional:
        print("  INTENTIONAL (user-requested exception)", i)
    for f in failures:
        print("  FAIL", f)
    if failures or missing:
        print(f"{len(failures)} failing, {len(missing)} missing: fix before publishing.")
        sys.exit(1)
    print("all pairs pass.")


if __name__ == "__main__":
    if sys.platform == "win32" and not sys.flags.utf8_mode:  # Windows: read and write every file as UTF-8
        import subprocess
        sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv, env=dict(os.environ, PYTHONUTF8="1")))
    main()
