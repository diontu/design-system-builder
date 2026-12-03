#!/usr/bin/env python3
"""Download Lucide icons (the default icon set) into project/assets/Icons/.

Usage:
  python3 fetch_icons.py <system-dir> [--core] [name ...] [--stroke 1.75] [--version 0.460.0]

  --core      the icons the starter components use (always include it)
  name ...    extra Lucide names for the brand's domain (map-pin, plane, receipt…);
              browse https://lucide.dev/icons for names
  --stroke    rewrite stroke-width (Lucide's default is 2; see foundations.md)

Files come from the pinned lucide-static package on jsDelivr, unchanged except
for the stroke width, and keep their @license comment. The script also writes the
ISC license notice into project/assets/Icons/README.md (the license requires it
with every copy). Only icon names are sent over the network.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request

CORE = [
    "check", "x", "chevron-down", "chevron-up", "chevron-left", "chevron-right", "plus", "minus",
    "search", "calendar", "info", "triangle-alert", "circle-alert", "circle-check", "upload",
    "ellipsis", "menu", "user", "users", "eye", "eye-off", "settings", "trash-2", "pencil",
    "external-link", "arrow-left", "arrow-right",
]
LICENSE_HEAD = "## License"
LICENSE = """## License

Icons are from [Lucide](https://lucide.dev) (lucide-static v{version}), used under the ISC License:

> ISC License
>
> Copyright (c) for portions of Lucide are held by Cole Bemis 2013-2022 as part of Feather (MIT). All other copyright (c) for Lucide are held by Lucide Contributors 2022.
>
> Permission to use, copy, modify, and/or distribute this software for any purpose with or without fee is hereby granted, provided that the above copyright notice and this permission notice appear in all copies.
>
> THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
"""


def get(url, tries=3):
    """Fetch url; a timeout, a 429 or a 5xx is retried after a short pause (2s, then 5s). A 404 is not."""
    for n in range(tries):
        try:
            return _get(url)
        except Exception as e:  # noqa: BLE001
            code = getattr(e, "code", None)
            if n == tries - 1 or not (code is None or code == 429 or code >= 500):
                raise
            time.sleep((2, 5)[min(n, 1)])


def _get(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "design-system-skill"}), timeout=30) as r:
            return r.read()
    except urllib.error.HTTPError:
        raise
    except urllib.error.URLError as e:
        # python.org builds on macOS often lack CA certificates; curl uses the system store.
        if "CERTIFICATE_VERIFY_FAILED" not in str(e) or not shutil.which("curl"):
            raise
        r = subprocess.run(["curl", "-fsSL", "--max-time", "30", url], capture_output=True)
        if r.returncode:
            raise urllib.error.HTTPError(url, 404, r.stderr.decode(errors="replace"), None, None)
        return r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--core", action="store_true")
    ap.add_argument("--stroke", type=float)
    ap.add_argument("--version", default="0.460.0")
    a = ap.parse_intermixed_args()  # allows: --core map-pin plane
    names = (CORE if a.core else []) + [n for n in a.names if n not in CORE]
    if not names:
        sys.exit("fetch_icons: pass --core and/or icon names")
    out = os.path.join(a.root, "project", "assets", "Icons")
    os.makedirs(out, exist_ok=True)
    missing = []
    for n in names:
        if not re.match(r"^[a-z0-9-]+$", n):
            missing.append(n)
            continue
        try:
            svg = get(f"https://cdn.jsdelivr.net/npm/lucide-static@{a.version}/icons/{n}.svg").decode()
        except urllib.error.HTTPError:
            missing.append(n)
            continue
        if a.stroke:
            svg = re.sub(r'stroke-width="[^"]*"', f'stroke-width="{a.stroke:g}"', svg, count=1)
        with open(os.path.join(out, n + ".svg"), "w") as f:
            f.write(svg)
    readme = os.path.join(out, "README.md")
    text = open(readme).read() if os.path.exists(readme) else "# Icons\n"
    if LICENSE_HEAD in text:
        text = text[: text.index(LICENSE_HEAD)].rstrip() + "\n"
    with open(readme, "w") as f:
        f.write(text.rstrip() + "\n\n" + LICENSE.format(version=a.version))
    print(f"saved {len(names) - len(missing)} Lucide icons to {out}" + (f" (stroke {a.stroke:g})" if a.stroke else ""))
    if missing:
        sys.exit("fetch_icons: not in Lucide: " + ", ".join(missing) + ". Pick names from https://lucide.dev/icons (or draw a custom icon in Lucide's style and flag it in the README)")


if __name__ == "__main__":
    if sys.platform == "win32" and not sys.flags.utf8_mode:  # Windows: read and write every file as UTF-8
        import subprocess
        sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv, env=dict(os.environ, PYTHONUTF8="1")))
    main()
