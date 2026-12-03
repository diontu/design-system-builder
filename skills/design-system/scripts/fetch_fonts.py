#!/usr/bin/env python3
"""Download a Google Fonts family (latin subset, woff2) into project/fonts/.

Usage:
  python3 fetch_fonts.py <system-dir> "Family Name" [--weights 400..700 | --weights 400,500,600] [--italic]

Real font files make the system self-contained (the checklist asks for them).
Google Fonts are licensed under the SIL Open Font License or Apache 2.0, both
of which allow redistribution. Prints the tokens.json `type.fonts` entries to
paste in. Only the family name is sent to Google; nothing about the user.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
BLOCK_RE = re.compile(r"/\*\s*([a-z-]+)\s*\*/\s*@font-face\s*{([^}]*)}", re.S)
# The link may end in .woff2 (fonts.gstatic.com/s/...) or not (fonts.gstatic.com/l/font?kit=...),
# depending on where the request comes from; format('woff2') is what says it's a woff2.
SRC_RE = re.compile(r"""url\((https://[^)\s]+)\)\s*format\(\s*['"]woff2['"]\s*\)|url\((https://[^)\s]+\.woff2)\)""")


def get(url, tries=3):
    """Fetch url; a timeout, a 429 or a 5xx is retried after a short pause (2s, then 5s)."""
    for n in range(tries):
        try:
            return _get(url)
        except Exception as e:  # noqa: BLE001
            code = getattr(e, "code", None)
            transient = code is None or code == 429 or code >= 500
            if n == tries - 1 or not transient:
                raise
            time.sleep((2, 5)[min(n, 1)])


def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read()
    except urllib.error.URLError as e:
        # python.org builds on macOS often lack CA certificates; curl uses the system store.
        if "CERTIFICATE_VERIFY_FAILED" not in str(e) or not shutil.which("curl"):
            raise
        r = subprocess.run(["curl", "-fsSL", "--max-time", "30", "-A", UA, url], capture_output=True)
        if r.returncode:
            raise RuntimeError(f"curl failed for {url}: {r.stderr.decode(errors='replace').strip()}")
        return r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("family")
    ap.add_argument("--weights", default="400..700")
    ap.add_argument("--italic", action="store_true")
    a = ap.parse_args()

    w = a.weights
    if a.italic:
        axis = "ital,wght"
        if ".." in w:
            spec = f"0,{w};1,{w}"
        else:
            ws = w.split(",")
            spec = ";".join([f"0,{x}" for x in ws] + [f"1,{x}" for x in ws])
    else:
        axis, spec = "wght", w.replace(",", ";")
    url = "https://fonts.googleapis.com/css2?family=" + urllib.parse.quote(a.family) + f":{axis}@{spec}&display=swap"
    try:
        css = get(url).decode()
        for pause in (2, 5):  # Google Fonts now and then answers without the subset blocks; ask again
            if any(sub == "latin" for sub, _ in BLOCK_RE.findall(css)):
                break
            time.sleep(pause)
            css = get(url).decode()
    except Exception as e:  # noqa: BLE001
        if ".." in w:
            print(f"variable range failed ({e}); retrying as discrete weights", file=sys.stderr)
            lo, hi = (int(x) for x in w.split(".."))
            a.weights = ",".join(str(x) for x in range(lo, hi + 1, 100))
            sys.argv = [sys.argv[0], a.root, a.family, "--weights", a.weights] + (["--italic"] if a.italic else [])
            return main()
        sys.exit(f"fetch_fonts: could not fetch {url}: {e}")

    fonts_dir = os.path.join(a.root, "project", "fonts")
    os.makedirs(fonts_dir, exist_ok=True)
    entries, seen = [], set()
    slug = re.sub(r"[^A-Za-z0-9]+", "", a.family)
    for subset, body in BLOCK_RE.findall(css):
        if subset != "latin":
            continue
        src = SRC_RE.search(body)
        weight = re.search(r"font-weight:\s*([0-9 ]+);", body)
        style = re.search(r"font-style:\s*(\w+);", body)
        if not (src and weight):
            continue
        weight_v = weight.group(1).strip()
        style_v = style.group(1) if style else "normal"
        key = (weight_v, style_v)
        if key in seen:
            continue
        seen.add(key)
        fname = f"{slug}-{weight_v.replace(' ', '-')}{'-italic' if style_v == 'italic' else ''}.woff2"
        data = get(src.group(1) or src.group(2))
        if not data.startswith(b"wOF2"):
            sys.exit(f"fetch_fonts: {a.family!r} {weight_v} downloaded, but it isn't a woff2 file; try again")
        with open(os.path.join(fonts_dir, fname), "wb") as f:
            f.write(data)
        entry = {"family": a.family, "file": f"fonts/{fname}", "weight": weight_v, "style": style_v}
        ur = re.search(r"unicode-range:\s*([^;]+);", body)
        if ur:
            entry["unicodeRange"] = ur.group(1).strip()
        entries.append(entry)
        print(f"saved project/fonts/{fname} ({len(data)//1024} KB)", file=sys.stderr)
    if not entries:
        sys.exit(f"fetch_fonts: no latin woff2 found for {a.family!r} after 3 tries; check the family name on "
                 f"fonts.google.com, or try again if the network is unsteady. Google sent: {css[:200]!r}")
    print(json.dumps(entries, indent=2))


if __name__ == "__main__":
    if sys.platform == "win32" and not sys.flags.utf8_mode:  # Windows: read and write every file as UTF-8
        import subprocess
        sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv, env=dict(os.environ, PYTHONUTF8="1")))
    main()
