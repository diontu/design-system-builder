#!/usr/bin/env python3
"""Assemble components/bundle.js, bundle.css and index.d.ts from src/.

Usage:
  python3 assemble.py <system-dir> --namespace Fernway

Inputs under <dir>/src/:
  runtime.js                 shared helpers (copied from the skill's templates/)
  components/*.js            one file per component group, in name order. Each file
                             declares its exports on lines like  // @export Button, IconButton
                             and assigns each one:                NS.Button = Button;
                             Helper parts documented in a parent's README (Radio in
                             RadioGroup) use  // @export-sub Radio: on NS, no card.
  styles/*.css               concatenated in name order into bundle.css
  types/*.d.ts               concatenated in name order into index.d.ts
Icons: every <dir>/project/assets/Icons/*.svg becomes an entry of the Icon component.

Outputs (overwritten): project/components/bundle.js, bundle.css, index.d.ts.
Runs `node --check` on bundle.js when node is installed.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys

EXPORT_RE = re.compile(r"^\s*//\s*@export\s+(.+)$", re.M)
SUB_RE = re.compile(r"^\s*//\s*@export-sub\s+(.+)$", re.M)
SVG_RE = re.compile(r"<svg\b([^>]*)>(.*)</svg>", re.S)
ATTR_RE = re.compile(r'([a-zA-Z:-]+)\s*=\s*"([^"]*)"')


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def icons_js(root):
    icons = {}
    for path in sorted(glob.glob(os.path.join(root, "project", "assets", "Icons", "*.svg"))):
        name = os.path.splitext(os.path.basename(path))[0]
        m = SVG_RE.search(read(path))
        if not m:
            sys.exit(f"assemble: {path} is not an <svg> file")
        attrs = dict(ATTR_RE.findall(m.group(1)))
        keep = {k: attrs[k] for k in ("viewBox", "fill", "stroke-width", "stroke-linecap", "stroke-linejoin") if k in attrs}
        inner = re.sub(r"\s+", " ", m.group(2)).strip()
        icons[name] = {"a": keep, "d": inner}
    return icons


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--namespace", required=True)
    a = ap.parse_args()
    root, ns = a.root, a.namespace
    if not re.match(r"^[A-Za-z_$][A-Za-z0-9_$]*$", ns):
        sys.exit("assemble: namespace must be a JS identifier")
    src = os.path.join(root, "src")
    out = os.path.join(root, "project", "components")
    os.makedirs(out, exist_ok=True)

    runtime = read(os.path.join(src, "runtime.js"))
    exports = EXPORT_RE.findall(runtime)
    sub_names = []
    parts = [f"/* runtime.js */\n{runtime}"]
    for path in sorted(glob.glob(os.path.join(src, "components", "*.js"))):
        body = read(path)
        names = [n.strip() for line in EXPORT_RE.findall(body) for n in line.split(",") if n.strip()]
        subs = [n.strip() for line in SUB_RE.findall(body) for n in line.split(",") if n.strip()]
        sub_names.extend(subs)
        for n in names + subs:
            if not re.search(rf"\bNS\.{re.escape(n)}\s*=", body):
                sys.exit(f"assemble: {os.path.basename(path)} declares @export {n} but never assigns NS.{n}")
        exports.append(", ".join(names))
        parts.append(f"/* {os.path.basename(path)} */\n(function () {{\n{body}\n}})();")
    names = []
    for line in exports:
        for n in line.split(","):
            n = n.strip()
            if n and n not in names:
                names.append(n)

    header = {"format": 4, "namespace": ns, "components": [{"name": n} for n in names]}
    icons = json.dumps(icons_js(root), separators=(",", ":"))
    bundle = (
        f"/* @ds-bundle: {json.dumps(header, separators=(',', ':'))} */\n"
        "(function () {\n\"use strict\";\n"
        "var React = window.React;\n"
        f"var NS = (window.{ns} = window.{ns} || {{}});\n"
        f"var ICONS = {icons};\n"
        + "\n".join(parts)
        + "\n})();\n"
    )
    for bad in ("</script", "<!--"):
        if bad in bundle.lower():
            sys.exit(f"assemble: bundle contains the literal {bad!r}; write it as '<\\/script' or '\\x3C!--'")
    with open(os.path.join(out, "bundle.js"), "w", encoding="utf-8") as f:
        f.write(bundle)

    css = [f"/* {os.path.basename(p)} */\n{read(p)}" for p in sorted(glob.glob(os.path.join(src, "styles", "*.css")))]
    with open(os.path.join(out, "bundle.css"), "w", encoding="utf-8") as f:
        f.write("\n".join(css))

    types = [read(p) for p in sorted(glob.glob(os.path.join(src, "types", "*.d.ts")))]
    glob_decl = "; ".join(f"{n}: typeof {n}" for n in names + sub_names)
    dts = (
        "import type * as React from 'react';\n\n"
        + "\n".join(t.replace("import type * as React from 'react';", "").strip() + "\n" for t in types)
        + f"\ndeclare global {{ interface Window {{ {ns}: {{ {glob_decl} }} }} }}\n"
    )
    with open(os.path.join(out, "index.d.ts"), "w", encoding="utf-8") as f:
        f.write(dts)

    print(f"assembled {len(names)} components: {', '.join(names)}" + (f" (+ sub-exports {', '.join(sub_names)})" if sub_names else ""))
    print(f"bundle.js {len(bundle)//1024} KB, bundle.css {sum(map(len, css))//1024} KB, {len(json.loads(icons))} icons")
    if shutil.which("node"):
        r = subprocess.run(["node", "--check", os.path.join(out, "bundle.js")], capture_output=True, text=True)
        if r.returncode:
            sys.exit("assemble: bundle.js has a syntax error:\n" + r.stderr)
        print("node --check: ok")


if __name__ == "__main__":
    if sys.platform == "win32" and not sys.flags.utf8_mode:  # Windows: read and write every file as UTF-8
        import subprocess
        sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv, env=dict(os.environ, PYTHONUTF8="1")))
    main()
