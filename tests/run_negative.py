#!/usr/bin/env python3
"""Prove the checks still catch what they exist to catch. Each case copies a built fixture
(tests/build_fixture.py), breaks ONE thing, runs the check that guards it and expects it to
FAIL, naming the rule. A pull request that weakens a check turns this red.

  python3 tests/run_negative.py <built-fixture-dir> [--skip-render]
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(os.path.dirname(HERE), "skills", "design-system", "scripts")


def append(path, text):
    with open(path, "a", encoding="utf-8") as f:
        f.write(text)


def edit(path, fn):
    with open(path, encoding="utf-8") as f:
        s = f.read()
    with open(path, "w", encoding="utf-8") as f:
        f.write(fn(s))


def css(d):
    return os.path.join(d, "project", "components", "bundle.css")


def set_token(d, name, theme, value):
    p = os.path.join(d, "project", "tokens.json")
    t = json.load(open(p, encoding="utf-8"))
    for tok in t["color"]["tokens"]:
        if tok["name"] == name:
            tok["value"][theme] = value
    json.dump(t, open(p, "w", encoding="utf-8"), indent=1)


def drop_library(d):
    p = os.path.join(d, "build", "libraries.json")
    libs = json.load(open(p, encoding="utf-8"))
    json.dump([l for l in libs if l["global"] != "RadixTooltip"], open(p, "w", encoding="utf-8"))


# (name, check, expected text in its output, how to break the system)
CASES = [
    ("decorative gradient", "lint", "AP-VIS-01", lambda d: append(css(d), "\n.fw-zz { background: linear-gradient(90deg, var(--primary), var(--accent)); }\n")),
    ("hard-coded color", "lint", "AP-COLOR-01", lambda d: append(css(d), "\n.fw-zz { color: #ff0000; }\n")),
    ("raw palette step", "lint", "AP-COLOR-02", lambda d: append(css(d), "\n.fw-zz { color: var(--primary-600); }\n")),
    ("focus outline removed", "lint", "AP-A11Y-02", lambda d: append(css(d), "\n.fw-zz { outline: none; }\n")),
    ("off-scale spacing", "lint", "AP-SYS-01", lambda d: append(css(d), "\n.fw-zz { padding: 13px; }\n")),
    ("off-scale radius", "lint", "AP-VIS-06", lambda d: append(css(d), "\n.fw-zz { border-radius: 7px; }\n")),
    ("README section missing", "lint", "AP-SYS-05",
     lambda d: edit(os.path.join(d, "project", "components", "Button", "README.md"), lambda s: s.replace("## Accessibility", "## Notes"))),
    ("emoji in a preview", "lint", "AP-VIS-03",
     lambda d: edit(os.path.join(d, "project", "components", "Badge", "preview.html"), lambda s: s.replace("</body>", "<p>\U0001F389</p></body>"))),
    ("vague button label", "lint", "AP-COPY-01",
     lambda d: edit(os.path.join(d, "project", "components", "Button", "preview.html"), lambda s: s.replace("</body>", "<button>Submit</button></body>"))),
    ("undeclared library", "lint", "RadixTooltip", drop_library),
    ("missing Agent rules", "lint", "Agent rules",
     lambda d: edit(os.path.join(d, "project", "README.md"), lambda s: s.replace("## Agent rules", "## Rules"))),
    ("low-contrast muted text", "contrast", "text-muted", lambda d: set_token(d, "text-muted", "light", "#c8c8c8")),
    ("broken preview", "render", "FAIL Badge",
     lambda d: edit(os.path.join(d, "project", "components", "Badge", "preview.html"), lambda s: re.sub(r"F\.Badge\b", "F.NoSuchComponent", s))),
]


def run_check(kind, d):
    cmd = {"lint": ["lint_system.py", d, "--prefix", "fw"], "contrast": ["check_contrast.py", d],
           "render": ["render_check.py", d, "--only", "Badge"]}[kind]
    r = subprocess.run([sys.executable, os.path.join(SCRIPTS, cmd[0])] + cmd[1:], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("built")
    ap.add_argument("--skip-render", action="store_true")
    a = ap.parse_args()
    base = os.path.abspath(a.built)
    for kind in ("lint", "contrast"):
        code, out = run_check(kind, base)
        if code:
            sys.exit(f"negative: the unbroken fixture already fails {kind}; build it first:\n{out}")
    bad = 0
    for name, kind, expect, breaker in CASES:
        if kind == "render" and a.skip_render:
            continue
        with tempfile.TemporaryDirectory(prefix="ds-neg-") as tmp:
            d = os.path.join(tmp, "sys")
            shutil.copytree(base, d, ignore=shutil.ignore_patterns("render"))
            breaker(d)
            code, out = run_check(kind, d)
        if code and expect in out:
            print(f"  ok    {name}: {kind} caught it")
        else:
            bad += 1
            print(f"  MISSED {name}: {kind} exited {code}" + ("" if expect in out else f", output doesn't mention {expect!r}"))
            print("        " + out.strip().replace("\n", "\n        ")[:800])
    if bad:
        sys.exit(f"negative: {bad} broken systems got through")
    print("negative: every broken system was caught")


if __name__ == "__main__":
    main()
