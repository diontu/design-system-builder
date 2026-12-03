#!/usr/bin/env python3
"""Render every components/*/preview.html locally in light and dark, headless.

Usage:
  python3 render_check.py <system-dir> [--only Button,Card] [--per-page 8] [--changed]

  --changed  render only previews whose inputs changed since they last rendered
             cleanly (their preview, their group's src JS/CSS, groups they use,
             tokens, runtime, base CSS) or that failed last time. State lives in
             build/render-state.json. Use a full run (no --changed) before publishing.

Compiles tokens.css from project/tokens.json (as the page does), loads
React 18.3.1 from jsDelivr, bundle.css and bundle.js, then renders each preview
in headless Chrome/Chromium. Reports script errors and blank previews
(exit 1), and saves screenshots to <dir>/build/render/<theme>-<n>.png
so you can LOOK at them. Nothing here is published.
"""
import argparse
import glob
import html
import json
import os
import re
import shutil
import hashlib
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

REACT = "https://cdn.jsdelivr.net/npm/react@18.3.1/umd/react.production.min.js"
REACT_DOM = "https://cdn.jsdelivr.net/npm/react-dom@18.3.1/umd/react-dom.production.min.js"
MARK_RE = re.compile(r"^\s*<!--\s*@dsCard([^>]*)-->")
ALIAS_RE = re.compile(r"\{([A-Za-z0-9][A-Za-z0-9_.-]{0,63})\}")


def find_chrome():
    for p in (
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ):
        if os.path.exists(p):
            return p
    for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"):
        if shutil.which(n):
            return shutil.which(n)
    return None


def css_value(v):
    return ALIAS_RE.sub(lambda m: f"var(--{m.group(1)})", v) if isinstance(v, str) else v


def compile_tokens_css(tokens, fonts_url_prefix):
    lines = []
    themes = [t["id"] for t in tokens.get("color", {}).get("themes", [])] or ["light"]
    first = themes[0]
    per_theme = {t: [] for t in themes}
    for fam in ("color", "shadow"):
        for tok in tokens.get(fam, {}).get("tokens", []):
            v = tok["value"]
            for t in themes:
                val = v if isinstance(v, str) else v.get(t, v.get(first))
                if val is not None:
                    per_theme[t].append(f"  --{tok['name']}: {css_value(val)};")
    lines.append(f':root, [data-theme="{first}"] {{\n' + "\n".join(per_theme[first]) + "\n}")
    for t in themes[1:]:
        lines.append(f'[data-theme="{t}"] {{\n' + "\n".join(per_theme[t]) + "\n}")
    root = []
    for fam, body in tokens.items():
        if fam in ("color", "shadow", "type") or not isinstance(body, dict) or "tokens" not in body:
            continue
        for tok in body["tokens"]:
            v = tok["value"]
            root.append(f"  --{tok['name']}: {v}{'px' if isinstance(v, (int, float)) and v else ''};")
    type_ = tokens.get("type", {})
    for key, stack in type_.get("families", {}).items():
        root.append(f"  --font-{key}: {stack};")
    lines.append(":root {\n" + "\n".join(root) + "\n}")
    for f in type_.get("fonts", []):
        path = f["file"] if "/" in f["file"] else "fonts/" + f["file"]
        desc = [f'font-family: "{f["family"]}"', f'src: url("{fonts_url_prefix}{path}") format("woff2")',
                f'font-weight: {f.get("weight", "400")}', f'font-style: {f.get("style", "normal")}', "font-display: swap"]
        if f.get("unicodeRange"):
            desc.append(f"unicode-range: {f['unicodeRange']}")
        lines.append("@font-face { " + "; ".join(desc) + "; }")
    for g in type_.get("groups", []):
        for s in g.get("styles", []):
            fam = s.get("family", g.get("family"))
            props = [f"font-family: var(--font-{fam})" if fam else None, f"font-size: {s['fontSize']}",
                     f"line-height: {s['lineHeight']}" if "lineHeight" in s else None,
                     f"font-weight: {s['fontWeight']}" if "fontWeight" in s else None,
                     f"letter-spacing: {s['letterSpacing']}" if "letterSpacing" in s else None]
            lines.append(f".{s['name']} {{ " + "; ".join(p for p in props if p) + "; }")
    return "\n".join(lines) + "\n"


def _hash(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(p.encode("utf-8", "replace") if isinstance(p, str) else p)
        h.update(b"\0")
    return h.hexdigest()[:16]


def _read(p):
    return open(p, "rb").read() if os.path.exists(p) else b""


def fingerprints(root, proj, previews):
    """comp -> hash of everything its rendered preview depends on."""
    src = os.path.join(root, "src")
    shared = _hash(_read(os.path.join(proj, "tokens.json")), _read(os.path.join(src, "runtime.js")),
                   _read(os.path.join(src, "styles", "00-base.css")), _read(os.path.abspath(__file__)))
    comp_files = sorted(glob.glob(os.path.join(src, "components", "*.js")))
    if not comp_files:  # no source (a revision from the bundle): any bundle change re-renders everything
        shared = _hash(shared, _read(os.path.join(proj, "components", "bundle.js")),
                       _read(os.path.join(proj, "components", "bundle.css")))
    group_of, group_hash, group_uses = {}, {}, {}
    for js in comp_files:
        g = os.path.splitext(os.path.basename(js))[0]
        text = open(js, encoding="utf-8").read()
        for line in re.findall(r"^\s*//\s*@export(?:-sub)?\s+(.+)$", text, re.M):
            for n in line.split(","):
                group_of[n.strip()] = g
        group_hash[g] = _hash(text, _read(os.path.join(src, "styles", g + ".css")))
        group_uses[g] = set(re.findall(r"NS\.([A-Z][A-Za-z0-9]*)", text))

    def groups_for(names, seen):
        for n in names:
            g = group_of.get(n)
            if g and g not in seen:
                seen.add(g)
                groups_for(group_uses.get(g, ()), seen)
        return seen

    out = {}
    for p in previews:
        comp = os.path.basename(os.path.dirname(p))
        text = open(p, encoding="utf-8").read()
        used = {comp} | set(re.findall(r"\b[A-Za-z_$][\w$]*\.([A-Z][A-Za-z0-9]*)\b", text))
        gs = sorted(groups_for(used, set()))
        out[comp] = _hash(shared, text, *[g + group_hash[g] for g in gs])
    return out


PROBE = """<script>
window.__errs = [];
window.addEventListener('error', function (e) { window.__errs.push(String(e.message || e)); });
window.addEventListener('unhandledrejection', function (e) { window.__errs.push('promise: ' + String(e.reason)); });
var __ce = console.error; console.error = function () { window.__errs.push('console.error: ' + Array.prototype.join.call(arguments, ' ').slice(0, 300)); __ce.apply(console, arguments); };
window.addEventListener('load', function () { setTimeout(function () {
  var b = document.body;
  var painted = function () { var els = b.querySelectorAll('#root *, body > *:not(script)'); for (var i = 0; i < els.length; i++) { var r = els[i].getBoundingClientRect(), cs = getComputedStyle(els[i]); if (r.width > 0 && r.height > 0 && (cs.backgroundColor !== 'rgba(0, 0, 0, 0)' || parseFloat(cs.borderTopWidth) > 0)) return true; } return false; };
  var visible = b && (b.innerText.trim().length > 0 || b.querySelector('svg,img,canvas,input,button,select,textarea,progress') || painted());
  parent.postMessage({ id: __ID__, errors: window.__errs, height: Math.ceil(document.documentElement.scrollHeight), blank: !visible }, '*');
}, 400); });
</script>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--only")
    ap.add_argument("--per-page", type=int, default=8)
    ap.add_argument("--changed", action="store_true")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    proj = os.path.join(root, "project")
    out = os.path.join(root, "build", "render")
    state_path = os.path.join(root, "build", "render-state.json")
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)

    chrome = find_chrome()
    if not chrome:
        print("render_check: SKIPPED — no Chrome/Chromium/Edge found. Check the previews on the published page instead.")
        return

    tokens = json.load(open(os.path.join(proj, "tokens.json")))
    tokens_css = compile_tokens_css(tokens, "file://" + proj + "/")
    with open(os.path.join(out, "tokens.css"), "w") as f:
        f.write(tokens_css)
    themes = [t["id"] for t in tokens.get("color", {}).get("themes", [])] or ["light"]

    previews = sorted(glob.glob(os.path.join(proj, "components", "*", "preview.html")))
    if a.only:
        keep = set(a.only.split(","))
        previews = [p for p in previews if os.path.basename(os.path.dirname(p)) in keep]
    cover = [p for p in previews if os.path.basename(os.path.dirname(p)) == "Cover"]
    previews = cover + [p for p in previews if p not in cover]
    if not previews:
        sys.exit("render_check: no components/*/preview.html found")
    fps = fingerprints(root, proj, previews)
    state = {}
    if os.path.exists(state_path):
        try:
            state = json.load(open(state_path))
        except ValueError:
            state = {}
    if a.changed:
        total_n = len(previews)
        previews = [p for p in previews if state.get(os.path.basename(os.path.dirname(p))) != fps[os.path.basename(os.path.dirname(p))]]
        if not previews:
            print(f"render: nothing changed since the last clean render ({total_n} previews)")
            return
        print(f"render: {len(previews)} of {total_n} previews changed since the last clean render")

    head_common = (
        f'<link rel="stylesheet" href="file://{out}/tokens.css">'
        f'<link rel="stylesheet" href="file://{proj}/components/bundle.css">'
        f'<script src="{REACT}"></script><script src="{REACT_DOM}"></script>'
        f'<script src="file://{proj}/components/bundle.js"></script>'
    )

    cards = []  # (comp, theme, page_path, height, width)
    for i, p in enumerate(previews):
        comp = os.path.basename(os.path.dirname(p))
        text = open(p, encoding="utf-8").read()
        m = MARK_RE.match(text)
        attrs = dict(re.findall(r'(\w+)=("[^"]*"|\S+)', m.group(1))) if m else {}
        height = int(attrs.get("height", "120").strip('"')) if attrs.get("height", "120").strip('"').isdigit() else 120
        width = 960 if comp == "Cover" else int(attrs.get("width", "720").strip('"'))
        body = MARK_RE.sub("", text, count=1)
        for t in themes:
            cid = len(cards)
            inject = (f'<base href="file://{proj}/components/{comp}/">'
                      + PROBE.replace("__ID__", str(cid))
                      + f'<script>document.documentElement.setAttribute("data-theme", {json.dumps(t)});</script>'
                      + head_common)
            if re.search(r"<head[^>]*>", body, re.I):
                page = re.sub(r"(<head[^>]*>)", lambda mm: mm.group(1) + inject, body, count=1, flags=re.I)
            else:
                page = inject + body
            page_path = os.path.join(out, "pages", f"{comp}-{t}.html")
            os.makedirs(os.path.dirname(page_path), exist_ok=True)
            with open(page_path, "w", encoding="utf-8") as f:
                f.write(page)
            cards.append((comp, t, page_path, height, width))

    results = {}
    shots = []
    jobs = []  # (gallery path, screenshot path, window height)
    for t in themes:
        tcards = [c for c in cards if c[1] == t]
        for n in range(0, len(tcards), a.per_page):
            chunk = tcards[n:n + a.per_page]
            items = []
            total = 40
            for comp, _, page_path, height, width in chunk:
                cid = cards.index((comp, t, page_path, height, width))
                items.append(
                    f'<section><h2>{html.escape(comp)} · {t}</h2>'
                    f'<iframe id="f{cid}" src="file://{page_path}" style="width:{width}px;height:{height}px"></iframe></section>'
                )
                total += height + 70
            gallery = (
                "<!doctype html><html><head><meta charset='utf-8'><style>"
                "body{margin:0;padding:16px;font:13px system-ui;background:#888}"
                "section{margin:0 0 16px}h2{font:600 12px system-ui;margin:0 0 4px;color:#fff}"
                "iframe{display:block;border:0;background:transparent}</style></head><body>"
                + "".join(items)
                + "<pre id='report' style='display:none'>[]</pre><script>var R=[];window.addEventListener('message',function(e){"
                "R.push(e.data);var f=document.getElementById('f'+e.data.id);"
                "if(f&&e.data.height>f.offsetHeight)f.style.height=e.data.height+'px';"
                "document.getElementById('report').textContent=JSON.stringify(R);});</script></body></html>"
            )
            gpath = os.path.join(out, f"gallery-{t}-{n // a.per_page + 1}.html")
            with open(gpath, "w") as f:
                f.write(gallery)
            jobs.append((gpath, os.path.join(out, f"{t}-{n // a.per_page + 1}.png"), min(total + 120, 16000)))

    def chrome_run(args):
        # every headless Chrome gets its own throwaway profile, so they can run side by side
        with tempfile.TemporaryDirectory(prefix="ds-render-") as prof:
            base = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files",
                    "--run-all-compositor-stages-before-draw", "--virtual-time-budget=10000",
                    f"--user-data-dir={prof}", "--no-first-run", "--no-default-browser-check"]
            return subprocess.run(base + args, capture_output=True, text=True, timeout=180).stdout

    tasks = []
    for gpath, shot, win_h in jobs:
        tasks.append(("dom", gpath, ["--dump-dom", "file://" + gpath]))
        tasks.append(("shot", shot, [f"--screenshot={shot}", f"--window-size=1000,{win_h}", "file://" + gpath]))
    with ThreadPoolExecutor(max_workers=max(2, min(8, os.cpu_count() or 4))) as pool:
        outputs = list(pool.map(lambda task: (task[0], task[1], chrome_run(task[2])), tasks))
    for kind, path, stdout in outputs:
        if kind == "dom":
            m = re.search(r"<pre id=\"report\"[^>]*>(.*?)</pre>", stdout, re.S)
            for r in json.loads(html.unescape(m.group(1))) if m else []:
                results[r["id"]] = r
        else:
            shots.append(path)

    bad = 0
    failed = set()
    for cid, (comp, t, _, height, _) in enumerate(cards):
        r = results.get(cid)
        if r is None or r["errors"] or r["blank"]:
            failed.add(comp)
        if r is None:
            print(f"  FAIL {comp} [{t}]: never finished loading (script hung or crashed)")
            bad += 1
        elif r["errors"] or r["blank"]:
            print(f"  FAIL {comp} [{t}]: " + ("blank; " if r["blank"] else "") + "; ".join(r["errors"])[:600])
            bad += 1
        elif r["height"] > height + 40:
            print(f"  NOTE {comp} [{t}]: content is {r['height']}px tall, marker says height={height}; raise the marker")
    for comp in {c[0] for c in cards}:
        if comp in failed:
            state.pop(comp, None)
        else:
            state[comp] = fps[comp]
    with open(state_path, "w") as f:
        json.dump(state, f, indent=1, sort_keys=True)
    print(f"render: {len(cards) - bad}/{len(cards)} previews rendered cleanly")
    print("screenshots (Read each one and look):")
    for s in shots:
        print("  " + s)
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
