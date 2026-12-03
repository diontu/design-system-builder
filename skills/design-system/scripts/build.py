#!/usr/bin/env python3
"""One-command pipeline for a design system: setup, docs, check.

  python3 build.py setup <dir> --name Tidewell --prefix tw --namespace Tidewell \\
      --display "Source Serif 4" --display-kind serif --body Inter [--mono "JetBrains Mono"] \\
      --radius 4,8,12 --duration 120,180,260 --icons calendar,clock [--stroke 1.75] \\
      --primary "#1f5fa8" [--secondary …] [--accent …] [--neutral-hue …] [--neutral-chroma …] \\
      [--success …] [--warning …] [--danger …] [--info …]
  python3 build.py docs <dir> [--allow word,word]
  python3 build.py check <dir> [--full] [--only Button,Select] [--allow word,word]

setup   scaffolds src/ (all 38 components), makes the palette, downloads fonts and
        Lucide icons, writes project/tokens.json (palette + foundation defaults + type)
        and build/contrast-pairs.json, copies the docs templates to build/docs/ and
        writes build/copy.json (every piece of example wording, keyed by component or
        doc) and build/copy-guide.md (each string in context). Status colors that
        clash with the brand are shifted automatically and reported.
        Re-running setup keeps src/, build/docs/ and the values already in copy.json.
docs    fills build/docs/ with build/copy.json → project/components/<Comp>/README.md
        and preview.html, project/accessibility.md and layout.md (with a contrast
        table measured from the tokens), and the type samples in tokens.json. Fails if a key has no
        value or the sample brand's wording is left over.
check   docs + assemble + contrast + lint + render, with one short summary.
        Renders only previews whose inputs changed since they last rendered
        cleanly; --full renders all of them (required before publishing).
        Exit 0 only when everything passes.

Edit build/copy.json and build/docs/<Comp>/* — not project/components/<Comp>/*,
which docs overwrites. The Cover is yours: docs never touches it.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
TEMPLATES = os.path.join(SKILL, "templates")
PALETTE_FLAGS = ["primary", "secondary", "accent", "neutral-hue", "neutral-chroma", "success", "warning", "danger", "info"]
MARK = re.compile(r"\{\{([^=}][^}]*)\}\}")
VAR = re.compile(r"\{\{=([A-Z0-9_]+)\}\}")
# Wording from the sample brand the templates were made from (a trip planner).
# Any of it left in the output means a value in copy.json wasn't rewritten.
SAMPLE_STRONG = re.compile(r"\b(trips?|itinerar\w*|fernway|sintra|lisbon|bel[ée]m|maya|jonas|priya|cabin|big sur|hikes?|past[ée]is|porto)\b", re.I)
SAMPLE_WEAK = re.compile(r"\b(votes?|voted|voting|packing|budgets?|split|places?|expenses?|costs?|cities|destinations?|flights?|friends?|itinerary)\b", re.I)


def run(cmd, quiet=False):
    r = subprocess.run([sys.executable] + cmd if cmd[0].endswith(".py") else cmd, capture_output=True, text=True)
    if not quiet:
        out = (r.stdout + r.stderr).strip()
        if out:
            print(out)
    return r


def script(name):
    return os.path.join(HERE, name)


def load(p, default=None):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def save(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        f.write("\n")


def subst_vars(text, env):
    return VAR.sub(lambda m: env.get(m.group(1), m.group(0)), text)


def rename_prefix(text, prefix):
    return re.sub(r"(?<![A-Za-z0-9])fw(?=-|\")", prefix, text)


def stack(family, kind):
    q = f'"{family}"'
    return {
        "serif": f'{q}, Georgia, "Times New Roman", serif',
        "sans": f'{q}, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif',
        "mono": f'{q}, ui-monospace, "SFMono-Regular", Menlo, monospace',
    }[kind]


def fetch_font(root, family, weights):
    r = run([script("fetch_fonts.py"), root, family, "--weights", weights], quiet=True)
    if r.returncode:
        sys.exit(f"setup: font {family!r} failed:\n{r.stdout}{r.stderr}")
    out = r.stdout
    return json.loads(out[out.index("["): out.rindex("]") + 1])


# ---------------------------------------------------------------- setup
def setup(a):
    root = os.path.abspath(a.root)
    build = os.path.join(root, "build")
    cfg = {"name": a.name, "prefix": a.prefix, "namespace": a.namespace,
           "display": a.display, "body": a.body, "mono": a.mono}
    # 1. scaffold (skipped when src/ exists, so setup can be re-run)
    if not (os.path.isdir(os.path.join(root, "src")) and os.listdir(os.path.join(root, "src"))):
        if run([script("scaffold.py"), root, "--prefix", a.prefix], quiet=True).returncode:
            sys.exit("setup: scaffold failed")
    os.makedirs(build, exist_ok=True)
    if not os.path.exists(os.path.join(build, "libraries.json")):
        sys.path.insert(0, HERE)
        from scaffold import copy_libraries
        copy_libraries(root)
    save(os.path.join(build, "setup.json"), cfg)
    # 2. palette
    pal_args = []
    for f in PALETTE_FLAGS:
        v = getattr(a, f.replace("-", "_"))
        if v is not None:
            pal_args += [f"--{f}", str(v)]
    pal_path = os.path.join(build, "palette.json")
    r = run([script("make_palette.py")] + pal_args + ["--out", pal_path], quiet=True)
    if r.returncode:
        sys.exit("setup: make_palette failed:\n" + r.stdout + r.stderr)
    warnings = [l.strip() for l in r.stdout.splitlines() if "WARNING" in l]
    shifted = [l.strip() for l in r.stdout.splitlines() if "SHIFTED" in l]
    pal = load(pal_path)
    # 3. fonts
    fonts = []
    for fam in [a.display, a.body] + ([a.mono] if a.mono else []):
        if fam and fam not in [x["family"] for x in fonts]:
            fonts += fetch_font(root, fam, a.weights)
    # 4. icons
    icon_cmd = [script("fetch_icons.py"), root, "--core"] + [n for n in (a.icons or "").split(",") if n]
    if a.stroke:
        icon_cmd += ["--stroke", str(a.stroke)]
    r = run(icon_cmd, quiet=True)
    icon_note = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    if r.returncode:
        print(r.stdout + r.stderr)
    # 5. tokens.json
    base_text = open(os.path.join(TEMPLATES, "tokens-base.json"), encoding="utf-8").read()
    ink = next((t["value"] for t in pal["color"]["tokens"] if t["name"] == "neutral-950"), "#0a0a0a")
    ink = ink if isinstance(ink, str) else "#0a0a0a"
    r1, r2, r3 = (a.radius or "6,10,16").split(",")
    d1, d2, d3 = (a.duration or "120,180,260").split(",")
    env = {"R1": px(r1), "R2": px(r2), "R3": px(r3), "D1": ms(d1), "D2": ms(d2), "D3": ms(d3),
           "INK": ink[:7], "DISPLAY": a.display, "BODY": a.body}
    base_text = subst_vars(base_text, env).replace("--PFX-", f"--{a.prefix}-")
    base = json.loads(base_text)
    for t in base["shadow"]["tokens"]:
        if t["name"] == "focus-ring":
            t["value"] = pal["focusRing"]
    families = {"display": stack(a.display, a.display_kind), "sans": stack(a.body, "sans")}
    if a.mono:
        families["mono"] = stack(a.mono, "mono")
    role = {a.display: "display", a.body: "sans", a.mono: "mono"}
    files_group = {"name": "Font files", "note": "The font files this system ships, listed first. Each sample is set in its own face.", "styles": []}
    for f in fonts:
        lo, hi = (f["weight"].split() + [f["weight"]])[:2]
        files_group["styles"].append({
            "name": re.sub(r"[^a-z0-9]+", "-", f["family"].lower()).strip("-"), "family": role.get(f["family"], "sans"), "fontSize": "24px", "lineHeight": "32px",
            "fontWeight": f["weight"], "sample": f'{f["family"]} · {f["file"]} · {lo}–{hi}',
            "usage": "Font file for " + ("display, h1 and h2." if role.get(f["family"]) == "display" else "code." if role.get(f["family"]) == "mono" else "every other style.") + " Latin subset, SIL Open Font License.",
        })
    tokens_path = os.path.join(root, "project", "tokens.json")
    old = load(tokens_path)
    tokens = {
        "name": a.name, "version": 1, "color": pal["color"],
        "type": {"fonts": fonts, "families": families, "groups": [files_group] + base.pop("typeGroups")},
    }
    tokens.update(base)
    if old and not a.reset_tokens:
        print("setup: project/tokens.json exists; left as is (pass --reset-tokens to rewrite it)")
    else:
        save(tokens_path, tokens)
    save(os.path.join(build, "contrast-pairs.json"), pal["pairs"])
    # 6. docs templates + copy.json
    docs = os.path.join(build, "docs")
    if not os.path.isdir(docs):
        shutil.copytree(os.path.join(TEMPLATES, "docs"), docs)
    copy_path = os.path.join(build, "copy.json")
    copy = load(copy_path, {})
    fresh = collect_marks(docs, tokens_path)
    for comp, keys in fresh.items():
        prev = copy.get(comp, {})
        copy[comp] = {k: prev.get(k, k) for k in keys}
    save(copy_path, copy)
    write_copy_guide(docs, os.path.join(build, "copy-guide.md"))
    n = sum(len(v) for v in copy.values())
    print(f"setup: src/ scaffolded (prefix {a.prefix}); palette {len(pal['color']['tokens'])} tokens; "
          f"{len(fonts)} font files; {icon_note or 'icons fetched'}")
    print(f"setup: wrote project/tokens.json, build/contrast-pairs.json, build/docs/ and build/copy.json ({n} strings in {len(copy)} groups)")
    for s in shifted:
        print("  " + s)
    for w in warnings:
        print("  " + w + "  ← no automatic fix: decide it (re-run setup with the status flag) or say why in the README")
    print("next: set the brand dials in src/styles/00-base.css, rewrite build/copy.json for the brand, "
          "edit tokens.json usage notes, then build.py check")


def px(v):
    v = v.strip()
    return v if v.endswith("px") or v == "0" else v + "px"


def ms(v):
    v = v.strip()
    return v if v.endswith("ms") else v + "ms"


def collect_marks(docs, tokens_path):
    out = {}
    for comp_dir in sorted(glob.glob(os.path.join(docs, "components", "*/"))):
        comp = os.path.basename(os.path.normpath(comp_dir))
        keys = []
        for fn in ("README.md", "preview.html"):
            p = os.path.join(comp_dir, fn)
            if os.path.exists(p):
                for k in MARK.findall(open(p, encoding="utf-8").read()):
                    if k not in keys:
                        keys.append(k)
        if keys:
            out[comp] = keys
    for p in sorted(glob.glob(os.path.join(docs, "project", "*.md"))):
        keys = []
        for k in MARK.findall(open(p, encoding="utf-8").read()):
            if k not in keys:
                keys.append(k)
        if keys:
            out[os.path.basename(p)] = keys
    if os.path.exists(tokens_path):
        keys = []
        for k in MARK.findall(open(tokens_path, encoding="utf-8").read()):
            if k not in keys:
                keys.append(k)
        if keys:
            out["tokens"] = keys
    return out


CONTRAST_ROWS = [  # (foreground, backgrounds, floor, note)
    ("text", ["bg", "surface"], 4.5, ""),
    ("text-muted", ["surface", "surface-sunken"], 4.5, ""),
    ("on-primary", ["primary"], 4.5, ""),
    ("primary-text", ["surface", "primary-soft"], 4.5, ""),
    ("secondary-text", ["secondary-soft"], 4.5, ""),
    ("accent-text", ["accent-soft"], 4.5, ""),
    ("success-text", ["success-soft"], 4.5, ""),
    ("warning-text", ["warning-soft"], 4.5, ""),
    ("danger-text", ["danger-soft"], 4.5, ""),
    ("info-text", ["info-soft"], 4.5, ""),
    ("text-inverse", ["surface-inverse"], 4.5, " (toasts, tooltips)"),
    ("border-strong", ["surface"], 3, " (control edges)"),
    ("focus", ["bg", "surface-raised"], 3, ""),
]


def contrast_table(root):
    """Markdown table of the key pairs, measured from project/tokens.json."""
    sys.path.insert(0, HERE)
    from colorlib import ColorTokens, contrast
    tokens = load(os.path.join(root, "project", "tokens.json"))
    if not tokens:
        return ""
    ct = ColorTokens(tokens)
    themes = ct.themes[:2]
    rows = ["| Pair | Floor | " + " | ".join(t.capitalize() for t in themes) + " |",
            "|---|---|" + "---|" * len(themes)]
    for fg, bgs, floor, note in CONTRAST_ROWS:
        bgs = [b for b in bgs if b in ct.raw]
        if fg not in ct.raw or not bgs:
            continue
        cells = []
        for t in themes:
            vals = []
            for b in bgs:
                f, g = ct.rgba(fg, t), ct.rgba(b, t)
                vals.append(f"{contrast(f, g):.1f}" if f and g else "n/a")
            cells.append(" / ".join(vals))
        rows.append(f"| `{fg}` on " + " / ".join(f"`{b}`" for b in bgs) + f"{note} | {floor:g}:1 | " + " | ".join(cells) + " |")
    return "\n".join(rows)


def write_copy_guide(docs_dir, guide_path):
    """Each copy.json key with the line it sits on, so the copy can be rewritten in one read."""
    out = ["# Where each copy.json string appears",
           "",
           "Rewrite the values in build/copy.json, not this file. Keys starting with `WRITE:` are",
           "instructions: replace them with real text. `icon:` keys take a Lucide name that is in",
           "assets/Icons (add more with setup --icons). Strings shown together must stay consistent.",
           ""]
    groups = [(os.path.basename(os.path.normpath(d)), [os.path.join(d, "README.md"), os.path.join(d, "preview.html")])
              for d in sorted(glob.glob(os.path.join(docs_dir, "components", "*/")))]
    groups += [(os.path.basename(p), [p]) for p in sorted(glob.glob(os.path.join(docs_dir, "project", "*.md")))]
    for name, files in groups:
        lines = []
        for p in files:
            if not os.path.exists(p):
                continue
            for line in open(p, encoding="utf-8").read().split("\n"):
                if MARK.search(line):
                    s = re.sub(r"\s+", " ", line.strip())
                    lines.append(f"- {os.path.basename(p)}: `{s[:300]}`")
        if lines:
            out += [f"## {name}", ""] + lines + [""]
    with open(guide_path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))


# ---------------------------------------------------------------- docs
def js_escape(s):
    return s.replace("\\", "\\\\").replace("'", "\\'")


def docs(a):
    root = os.path.abspath(a.root)
    cfg = load(os.path.join(root, "build", "setup.json"))
    if not cfg:
        sys.exit("docs: run build.py setup first")
    copy = load(os.path.join(root, "build", "copy.json"), {})
    allow = {w.lower() for w in (a.allow or "").split(",") if w}
    env = {"NS": cfg["namespace"], "NAME": cfg["name"], "DISPLAY": cfg["display"], "BODY": cfg["body"],
           "PFX": cfg["prefix"], "CONTRAST_TABLE": contrast_table(root)}
    icons_dir = os.path.join(root, "project", "assets", "Icons")
    problems, written = [], 0

    def fill(text, comp, js):
        table = copy.get(comp, {})

        def rep(m):
            k = m.group(1)
            v = table.get(k)
            if v is None or not str(v).strip():
                problems.append(f"{comp}: no value for {k!r} in copy.json")
                return k
            v = str(v)
            if k.startswith("WRITE:") and (v == k or v.startswith("WRITE:")):
                problems.append(f"{comp}: write this one for the brand: {k[6:].strip()!r}")
            if k.startswith("icon:") and not os.path.exists(os.path.join(icons_dir, v + ".svg")):
                problems.append(f"{comp}: icon {v!r} isn't in assets/Icons; pick a fetched one or add it with setup --icons")
            if v == k and SAMPLE_WEAK.search(k) and not any(w in k.lower() for w in allow):
                problems.append(f"{comp}: {k!r} is still the sample brand's wording; rewrite it (or --allow the word if it fits this brand)")
            return js_escape(v) if js else v
        return MARK.sub(rep, text)

    for comp_dir in sorted(glob.glob(os.path.join(root, "build", "docs", "components", "*/"))):
        comp = os.path.basename(os.path.normpath(comp_dir))
        dest = os.path.join(root, "project", "components", comp)
        os.makedirs(dest, exist_ok=True)
        for fn in ("README.md", "preview.html"):
            src = os.path.join(comp_dir, fn)
            if not os.path.exists(src):
                continue
            text = open(src, encoding="utf-8").read()
            text = rename_prefix(subst_vars(text, env), cfg["prefix"])
            if fn == "preview.html":
                head, sep, body = text.partition("<script>")
                text = fill(head, comp, False) + sep + fill(body, comp, True)
            else:
                text = fill(text, comp, False)
            for m in SAMPLE_STRONG.finditer(text):
                if m.group(0).lower() not in allow:
                    problems.append(f"{comp}/{fn}: sample wording {m.group(0)!r} left in")
            with open(os.path.join(dest, fn), "w", encoding="utf-8") as f:
                f.write(text)
            written += 1
    for src in sorted(glob.glob(os.path.join(root, "build", "docs", "project", "*.md"))):
        fn = os.path.basename(src)
        text = fill(subst_vars(open(src, encoding="utf-8").read(), env), fn, False)
        for m in SAMPLE_STRONG.finditer(text):
            if m.group(0).lower() not in allow:
                problems.append(f"{fn}: sample wording {m.group(0)!r} left in")
        with open(os.path.join(root, "project", fn), "w", encoding="utf-8") as f:
            f.write(text)
        written += 1
    tokens_path = os.path.join(root, "project", "tokens.json")
    if os.path.exists(tokens_path):
        t = open(tokens_path, encoding="utf-8").read()
        if MARK.search(t):
            t = fill(t, "tokens", False)
            json.loads(t)
            with open(tokens_path, "w", encoding="utf-8") as f:
                f.write(t)
    if problems:
        print(f"docs: {written} files written, {len(problems)} problems:")
        for p in dict.fromkeys(problems):
            print("  " + p)
        return False
    print(f"docs: {written} files written from build/docs + build/copy.json")
    return True


# ---------------------------------------------------------------- check
def check(a):
    root = os.path.abspath(a.root)
    cfg = load(os.path.join(root, "build", "setup.json"))
    if not cfg:
        sys.exit("check: run build.py setup first")
    results = {}
    results["docs"] = docs(a)
    r = run([script("assemble.py"), root, "--namespace", cfg["namespace"]], quiet=True)
    results["assemble"] = r.returncode == 0
    print(("assemble: ok" if r.returncode == 0 else "assemble: FAILED\n" + r.stdout + r.stderr).strip())
    for name, cmd in (("contrast", [script("check_contrast.py"), root]),
                      ("lint", [script("lint_system.py"), root, "--prefix", cfg["prefix"]])):
        r = run(cmd, quiet=True)
        results[name] = r.returncode == 0
        lines = (r.stdout + r.stderr).strip().splitlines()
        print("\n".join(lines if r.returncode else lines[:1]))
    if results["assemble"]:
        cmd = [script("render_check.py"), root, "--per-page", "20"] + (["--only", a.only] if a.only else []) + ([] if a.full else ["--changed"])
        r = run(cmd, quiet=True)
        results["render"] = r.returncode == 0
        print((r.stdout + r.stderr).strip())
    bad = [k for k, v in results.items() if not v]
    print("check: " + ("ALL PASS" if not bad else "FAILED: " + ", ".join(bad)))
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup")
    s.add_argument("root")
    s.add_argument("--name", required=True)
    s.add_argument("--prefix", required=True)
    s.add_argument("--namespace", required=True)
    s.add_argument("--display", required=True)
    s.add_argument("--display-kind", choices=["serif", "sans"], default="sans")
    s.add_argument("--body", required=True)
    s.add_argument("--mono")
    s.add_argument("--weights", default="400..700")
    s.add_argument("--radius", help="sm,md,lg in px, e.g. 4,8,12")
    s.add_argument("--duration", help="fast,base,slow in ms, e.g. 120,180,260")
    s.add_argument("--icons", help="extra Lucide names for the domain, comma-separated")
    s.add_argument("--stroke", type=float)
    s.add_argument("--reset-tokens", action="store_true")
    for f in PALETTE_FLAGS:
        s.add_argument(f"--{f}", type=float if f.startswith("neutral-") else str, required=f == "primary")
    for name in ("docs", "check"):
        p = sub.add_parser(name)
        p.add_argument("root")
        p.add_argument("--allow", help="comma-separated sample words that genuinely fit this brand")
        if name == "check":
            p.add_argument("--only")
            p.add_argument("--full", action="store_true", help="render every preview (required before publishing)")
    a = ap.parse_args()
    if a.cmd == "setup":
        setup(a)
    elif a.cmd == "docs":
        sys.exit(0 if docs(a) else 1)
    else:
        sys.exit(0 if check(a) else 1)


if __name__ == "__main__":
    if sys.platform == "win32" and not sys.flags.utf8_mode:  # Windows: read and write every file as UTF-8
        import subprocess
        sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv, env=dict(os.environ, PYTHONUTF8="1")))
    main()
