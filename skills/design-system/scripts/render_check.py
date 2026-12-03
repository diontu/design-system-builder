#!/usr/bin/env python3
"""Render every components/*/preview.html locally in light and dark, headless.

Usage:
  python3 render_check.py <system-dir> [--only Button,Card] [--per-page 8] [--changed]

  --changed  render only previews whose inputs changed since they last rendered
             cleanly (their preview, their group's src JS/CSS, groups they use,
             tokens, runtime, base CSS) or that failed last time. State lives in
             build/render-state.json. Use a full run (no --changed) before publishing.

  --browser  auto (default: a Chromium browser, else Firefox), chromium or firefox.
             DS_RENDER_BROWSER sets the default; DS_BROWSER=<path> overrides the search.

Compiles tokens.css from project/tokens.json (as the page does), serves the system
from a local web server (127.0.0.1 only), loads React 18.3.1 from jsDelivr, the
libraries in components/lib/ (build/libraries.json order), bundle.css and bundle.js,
then renders each preview headless in Chrome, Chromium, Edge, Brave or Firefox.
Reports script errors and blank previews (exit 1), and saves screenshots to
<dir>/build/render/<theme>-<n>.png so you can LOOK at them. No supported browser is a
failure, never a pass: Safari can't run headless, so it prints how to install one.
Nothing here is published.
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
import threading
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor

REACT = "https://cdn.jsdelivr.net/npm/react@18.3.1/umd/react.production.min.js"
REACT_DOM = "https://cdn.jsdelivr.net/npm/react-dom@18.3.1/umd/react-dom.production.min.js"
MARK_RE = re.compile(r"^\s*<!--\s*@dsCard([^>]*)-->")
ALIAS_RE = re.compile(r"\{([A-Za-z0-9][A-Za-z0-9_.-]{0,63})\}")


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
                   _read(os.path.join(root, "build", "libraries.json")),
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
  var rep = { id: __ID__, errors: window.__errs, height: Math.ceil(document.documentElement.scrollHeight), blank: !visible };
  try { parent.postMessage(rep, '*'); } catch (e) {}
  var x = new XMLHttpRequest(); x.open('POST', '/__report', true); x.setRequestHeader('Content-Type', 'application/json'); x.send(JSON.stringify(rep));
}, 400); });
</script>"""

# ---------------------------------------------------------------- browsers
# Chromium-family first (Chrome, Chromium, Edge, Brave), then Firefox. Safari has no headless mode.
_PF = os.environ.get("ProgramFiles", r"C:\Program Files")
_PF86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
_LAD = os.environ.get("LOCALAPPDATA", "")
_HOME = os.path.expanduser("~")
CANDIDATES = {
    "chromium": {
        "darwin": [f"{d}/{app}" for d in ("/Applications", _HOME + "/Applications") for app in (
            "Google Chrome.app/Contents/MacOS/Google Chrome", "Chromium.app/Contents/MacOS/Chromium",
            "Microsoft Edge.app/Contents/MacOS/Microsoft Edge", "Brave Browser.app/Contents/MacOS/Brave Browser")],
        "win32": [os.path.join(b, p) for b in (_PF, _PF86, _LAD) if b for p in (
            r"Google\Chrome\Application\chrome.exe", r"Chromium\Application\chrome.exe",
            r"Microsoft\Edge\Application\msedge.exe", r"BraveSoftware\Brave-Browser\Application\brave.exe")],
        "path": ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge",
                 "microsoft-edge-stable", "brave-browser", "chrome", "msedge"],
    },
    "firefox": {
        "darwin": ["/Applications/Firefox.app/Contents/MacOS/firefox", _HOME + "/Applications/Firefox.app/Contents/MacOS/firefox"],
        "win32": [os.path.join(b, r"Mozilla Firefox\firefox.exe") for b in (_PF, _PF86) if b],
        "path": ["firefox", "firefox-esr"],
    },
}

INSTALL_HINT = {
    "darwin": "Install Google Chrome (a Chromium browser): brew install --cask google-chrome, or download it from https://www.google.com/chrome/",
    "win32": "Install Google Chrome: winget install -e --id Google.Chrome (Microsoft Edge also works and ships with Windows)",
    "linux": "Install Chromium: sudo apt install chromium (Debian), sudo snap install chromium (Ubuntu), sudo dnf install chromium (Fedora) or sudo pacman -S chromium (Arch)",
}


def find_browser(pref="auto"):
    """(engine, path) of the first supported browser, or (None, None)."""
    env = os.environ.get("DS_BROWSER")
    if env and os.path.exists(env):
        return ("firefox" if "firefox" in os.path.basename(env).lower() else "chromium"), env
    plat = "darwin" if sys.platform == "darwin" else "win32" if sys.platform == "win32" else "linux"
    for engine in (["chromium", "firefox"] if pref == "auto" else [pref]):
        for p in CANDIDATES[engine].get(plat, []):
            if os.path.exists(p):
                return engine, p
        for n in CANDIDATES[engine]["path"]:
            if shutil.which(n):
                return engine, shutil.which(n)
    return None, None


def browser_cmd(engine, path, prof, url, shot, height):
    if engine == "firefox":
        with open(os.path.join(prof, "user.js"), "w", encoding="utf-8") as f:
            f.write('user_pref("browser.shell.checkDefaultBrowser", false);\n'
                    'user_pref("datareporting.policy.dataSubmissionEnabled", false);\n'
                    'user_pref("toolkit.telemetry.reportingpolicy.firstRun", false);\n'
                    'user_pref("browser.aboutwelcome.enabled", false);\n'
                    'user_pref("layout.css.devPixelsPerPx", "1.0");\n')
        return [path, "--headless", "--no-remote", "--profile", prof, f"--window-size=1000,{height}", "--screenshot", shot, url]
    return [path, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
            "--run-all-compositor-stages-before-draw", f"--user-data-dir={prof}", f"--window-size=1000,{height}",
            f"--screenshot={shot}", url]


# ---------------------------------------------------------------- local server
class Reports:
    def __init__(self):
        self.data, self.cond = {}, threading.Condition()

    def add(self, rep):
        with self.cond:
            self.data[rep["id"]] = rep
            self.cond.notify_all()

    def wait_for(self, ids, timeout):
        with self.cond:
            self.cond.wait_for(lambda: all(i in self.data for i in ids), timeout=timeout)


def serve(root, reports):
    """Serve <root> on 127.0.0.1 (a free port). POST /__report records a preview's result;
    GET /__wait?ids=1,2 answers once those previews reported, so a gallery's load event
    (and the screenshot taken on it) waits for every preview in it."""
    class H(SimpleHTTPRequestHandler):
        # fixed types: on Windows the defaults come from the registry, which can map .js to text/plain
        extensions_map = dict(SimpleHTTPRequestHandler.extensions_map, **{
            ".js": "text/javascript", ".css": "text/css", ".html": "text/html", ".json": "application/json",
            ".svg": "image/svg+xml", ".png": "image/png", ".woff2": "font/woff2", ".woff": "font/woff"})

        def __init__(self, *args, **kw):
            super().__init__(*args, directory=root, **kw)

        def log_message(self, *args):
            pass

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def do_POST(self):
            if self.path.startswith("/__report"):
                n = int(self.headers.get("Content-Length") or 0)
                try:
                    reports.add(json.loads(self.rfile.read(n).decode("utf-8")))
                except ValueError:
                    pass
            self.send_response(204)
            self.end_headers()

        def do_GET(self):
            if self.path.startswith("/__wait"):
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                ids = [int(x) for x in (q.get("ids", [""])[0]).split(",") if x]
                reports.wait_for(ids, timeout=60)
                gif = b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\x00\x00\x00!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
                self.send_response(200)
                self.send_header("Content-Type", "image/gif")
                self.send_header("Content-Length", str(len(gif)))
                self.end_headers()
                self.wfile.write(gif)
                return
            super().do_GET()

    class Server(ThreadingHTTPServer):
        request_queue_size = 512  # the default (5) refuses connections under a burst of previews on Windows

    httpd = Server(("127.0.0.1", 0), H)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def load_libraries(root, proj):
    """Library scripts to load before bundle.js, in order: build/libraries.json, else the index."""
    for p in (os.path.join(root, "build", "libraries.json"), os.path.join(proj, "design-system.json")):
        if os.path.exists(p):
            data = json.load(open(p, encoding="utf-8"))
            libs = data if isinstance(data, list) else data.get("libraries", [])
            return [l["file"] for l in libs if isinstance(l, dict) and l.get("file")]
    return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--only")
    ap.add_argument("--per-page", type=int, default=8)
    ap.add_argument("--changed", action="store_true")
    ap.add_argument("--browser", choices=["auto", "chromium", "firefox"], default=os.environ.get("DS_RENDER_BROWSER", "auto"))
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    proj = os.path.join(root, "project")
    out = os.path.join(root, "build", "render")
    state_path = os.path.join(root, "build", "render-state.json")

    engine, browser = find_browser(a.browser)
    if not browser:
        plat = "darwin" if sys.platform == "darwin" else "win32" if sys.platform == "win32" else "linux"
        print("render: NOT RUN — no supported browser found (Chrome, Chromium, Edge, Brave or Firefox; Safari can't run headless).")
        print("  " + INSTALL_HINT[plat])
        print("  Or point DS_BROWSER at one: DS_BROWSER=/path/to/browser")
        sys.exit(1)

    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    reports = Reports()
    httpd = serve(root, reports)
    base = f"http://127.0.0.1:{httpd.server_address[1]}/"

    def url(path):
        return base + urllib.parse.quote(os.path.relpath(path, root).replace(os.sep, "/"))

    tokens = json.load(open(os.path.join(proj, "tokens.json"), encoding="utf-8"))
    tokens_css = compile_tokens_css(tokens, url(proj) + "/")
    with open(os.path.join(out, "tokens.css"), "w", encoding="utf-8") as f:
        f.write(tokens_css)
    themes = [t["id"] for t in tokens.get("color", {}).get("themes", [])] or ["light"]
    previews = sorted(glob.glob(os.path.join(proj, "components", "*", "preview.html")))
    if a.only:
        keep = {c.strip() for c in a.only.split(",")}
        previews = [p for p in previews if os.path.basename(os.path.dirname(p)) in keep]
    if not previews:
        sys.exit("render_check: no components/*/preview.html found")
    fps = fingerprints(root, proj, previews)
    state = {}
    if os.path.exists(state_path):
        try:
            state = json.load(open(state_path, encoding="utf-8"))
        except ValueError:
            state = {}
    if a.changed:
        total_n = len(previews)
        previews = [p for p in previews if state.get(os.path.basename(os.path.dirname(p))) != fps[os.path.basename(os.path.dirname(p))]]
        if not previews:
            print(f"render: nothing changed since the last clean render ({total_n} previews)")
            return
        print(f"render: {len(previews)} of {total_n} previews changed since the last clean render")

    libs = "".join(f'<script src="{url(os.path.join(proj, f))}"></script>' for f in load_libraries(root, proj))
    head_common = (
        f'<link rel="stylesheet" href="{url(os.path.join(out, "tokens.css"))}">'
        f'<link rel="stylesheet" href="{url(os.path.join(proj, "components", "bundle.css"))}">'
        f'<script src="{REACT}"></script><script src="{REACT_DOM}"></script>'
        + libs +
        f'<script src="{url(os.path.join(proj, "components", "bundle.js"))}"></script>'
    )

    cards = []  # (comp, theme, page_path, height, width)
    for p in previews:
        comp = os.path.basename(os.path.dirname(p))
        text = open(p, encoding="utf-8").read()
        m = MARK_RE.match(text)
        attrs = dict(re.findall(r'(\w+)=("[^"]*"|\S+)', m.group(1))) if m else {}
        height = int(attrs.get("height", "120").strip('"')) if attrs.get("height", "120").strip('"').isdigit() else 120
        width = 960 if comp == "Cover" else int(attrs.get("width", "720").strip('"'))
        body = MARK_RE.sub("", text, count=1)
        for t in themes:
            cid = len(cards)
            inject = (f'<base href="{url(os.path.join(proj, "components", comp))}/">'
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

    shots = []
    jobs = []  # (gallery path, screenshot path, window height)
    for t in themes:
        tcards = [c for c in cards if c[1] == t]
        for n in range(0, len(tcards), a.per_page):
            chunk = tcards[n:n + a.per_page]
            items, ids = [], []
            total = 40
            for comp, _, page_path, height, width in chunk:
                cid = cards.index((comp, t, page_path, height, width))
                ids.append(str(cid))
                items.append(
                    f'<section><h2>{html.escape(comp)} · {t}</h2>'
                    f'<iframe id="f{cid}" src="{url(page_path)}" style="width:{width}px;height:{height}px"></iframe></section>'
                )
                total += height + 70
            gallery = (
                "<!doctype html><html><head><meta charset='utf-8'><style>"
                "body{margin:0;padding:16px;font:13px system-ui;background:#888}"
                "section{margin:0 0 16px}h2{font:600 12px system-ui;margin:0 0 4px;color:#fff}"
                "iframe{display:block;border:0;background:transparent}</style></head><body>"
                + "".join(items)
                # holds the load event (and so the screenshot) until every preview here has reported
                + f"<img src='/__wait?ids={','.join(ids)}' alt='' width='1' height='1' style='position:absolute;left:0;top:0;opacity:0'>"
                + "<script>window.addEventListener('message',function(e){"
                "var f=document.getElementById('f'+e.data.id);"
                "if(f&&e.data.height>f.offsetHeight)f.style.height=e.data.height+'px';});</script></body></html>"
            )
            gpath = os.path.join(out, f"gallery-{t}-{n // a.per_page + 1}.html")
            with open(gpath, "w", encoding="utf-8") as f:
                f.write(gallery)
            jobs.append((gpath, os.path.join(out, f"{t}-{n // a.per_page + 1}.png"), min(total + 120, 16000)))

    def run_one(job):
        gpath, shot, win_h = job
        # every browser gets its own throwaway profile, so they can run side by side
        with tempfile.TemporaryDirectory(prefix="ds-render-") as prof:
            try:
                subprocess.run(browser_cmd(engine, browser, prof, url(gpath), shot, win_h),
                               capture_output=True, text=True, timeout=180)
            except subprocess.TimeoutExpired:
                pass
        return shot

    workers = max(2, min(4 if engine == "firefox" else 8, os.cpu_count() or 4))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for shot in pool.map(run_one, jobs):
            if os.path.exists(shot):
                shots.append(shot)
    reports.wait_for([i for i in range(len(cards))], timeout=5)
    httpd.shutdown()
    results = dict(reports.data)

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
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1, sort_keys=True)
    name = os.path.basename(browser)
    print(f"render: {len(cards) - bad}/{len(cards)} previews rendered cleanly ({engine}: {name})")
    if len(shots) < len(jobs):
        print(f"  FAIL {len(jobs) - len(shots)} of {len(jobs)} screenshots were not written by the browser")
        bad += 1
    print("screenshots (Read each one and look):")
    for s in shots:
        print("  " + s)
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    if sys.platform == "win32" and not sys.flags.utf8_mode:  # Windows: read and write every file as UTF-8
        sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv, env=dict(os.environ, PYTHONUTF8="1")))
    main()
