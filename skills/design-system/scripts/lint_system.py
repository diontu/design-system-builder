#!/usr/bin/env python3
"""Lint a design system build against references/anti-patterns.md and the type's format.

Usage:
  python3 lint_system.py <system-dir> --prefix fw

<dir>/project/ holds the files to publish; --prefix is the CSS class prefix the
components use (".fw-button"). Violations listed in <dir>/build/exceptions.json
(rule + scope, user-requested only) are reported as intentional, not failures.
Exit code 1 when anything fails: fix, re-run, then publish.
"""
import argparse
import glob
import json
import os
import re
import sys

NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
ALIAS_RE = re.compile(r"^\{([A-Za-z0-9][A-Za-z0-9_.-]{0,63})\}$")
COLOR_OK_RE = re.compile(r"^(#([0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})|(rgba?|hsla?|oklch|oklab|lab|lch|color)\([^()]*\))$")
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF☀-⛿✀-➿]")
RAW_STEP_RE = re.compile(r"var\(--(primary|secondary|accent|neutral|success|warning|danger|info)-\d+")
HARD_COLOR_RE = re.compile(r"(#[0-9a-fA-F]{3,8}\b|\b(rgba?|hsla?|oklch)\()")
NAMED = ("white", "black", "red", "green", "blue", "gray", "grey", "orange", "purple", "yellow", "pink", "silver", "navy", "teal")
NAMED_RE = re.compile(r"(?<![\w-])(" + "|".join(NAMED) + r")(?![\w-])", re.I)
COLOR_PROPS = ("color", "background", "background-color", "border", "border-color", "border-top", "border-bottom",
               "border-left", "border-right", "outline", "outline-color", "fill", "stroke", "box-shadow", "text-decoration-color",
               "caret-color", "accent-color")
VAGUE = ["Submit", "OK", "Ok", "Click here", "Learn more", "Yes", "No", "Click me", "Button"]
FILLER_RE = re.compile(r"\b(lorem|ipsum|dolor sit|text here|john doe|jane doe|foo|asdf|placeholder text)\b|['\"](Label|Title|Item \d|Option \d|Tab \d|Heading)['\"]", re.I)
README_HEADINGS = ["When to use", "When not to use", "Props", "States", "Accessibility", "Content"]
FORBIDDEN_TAGS_RE = re.compile(r"<(iframe|frame|object|embed|portal|noscript)\b", re.I)

# component -> required state selectors (any one of each tuple must appear for the component's classes)
STATES = {
    "default": [("hover", (":hover",)), ("focus", (":focus-visible", ":focus-within")),
                ("disabled", (":disabled", "[disabled]", "[aria-disabled", "is-disabled", "--disabled"))],
    "pressable": [("active", (":active", "[aria-pressed", "[aria-current", "[aria-selected", "is-active", "--active"))],
    "input": [("error", ("[aria-invalid", "--error", "is-invalid", "is-error"))],
    "check": [("checked", (":checked", "[aria-checked", "[data-state=\"checked\"", "is-checked", "--checked"))],
}
KIND = {
    "Button": ["default", "pressable"], "IconButton": ["default", "pressable"], "Link": ["default", "pressable"],
    "TextField": ["default", "input"], "TextArea": ["default", "input"], "Select": ["default", "input"],
    "Combobox": ["default", "input"], "DatePicker": ["default", "input"], "FileUpload": ["default"],
    "Checkbox": ["default", "check"], "Radio": ["default", "check"], "RadioGroup": ["default", "check"],
    "Switch": ["default", "check"], "Slider": ["default"], "Tabs": ["default", "pressable"],
    "Pagination": ["default", "pressable"], "Tag": ["default"], "Accordion": ["default"],
    "Menu": ["default"], "SideNav": ["default", "pressable"],
}


CLASS_ALIAS = {"RadioGroup": "radio"}  # states live on the part's own classes


def kebab(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "-", name).lower()


def lines_of(text, pattern):
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        if re.search(pattern, line):
            out.append(i)
    return out


class Report:
    def __init__(self, exceptions):
        self.fails, self.intentional = [], []
        self.exc = exceptions

    def add(self, rule, scope, where, msg):
        for e in self.exc:
            if e.get("rule") == rule and e.get("scope") in (scope, "*"):
                self.intentional.append(f"{rule} {where}: {msg} (user-requested: {e.get('reason', '')})")
                return
        self.fails.append(f"{rule} {where}: {msg}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--prefix", required=True)
    a = ap.parse_args()
    root = a.root
    proj = os.path.join(root, "project")
    exc_path = os.path.join(root, "build", "exceptions.json")
    exceptions = json.load(open(exc_path)) if os.path.exists(exc_path) else []
    R = Report(exceptions)
    pfx = a.prefix

    def read(p):
        return open(p, encoding="utf-8").read() if os.path.exists(p) else None

    # ---------- tokens.json ----------
    tokens = json.loads(read(os.path.join(proj, "tokens.json")) or "{}")
    names, spacing_vals, radius_vals, font_sizes = set(), set(), set(), set()
    color_names = {t["name"] for t in tokens.get("color", {}).get("tokens", [])}
    for fam, body in tokens.items():
        if fam == "type" or not isinstance(body, dict) or "tokens" not in body:
            continue
        if not isinstance(body["tokens"], list):
            R.add("FORMAT", fam, "tokens.json", f"family {fam!r} must be a LIST of {{name,value,usage}} (not a map)")
            continue
        for t in body["tokens"]:
            n = t.get("name", "")
            if not NAME_RE.match(n):
                R.add("FORMAT", n, "tokens.json", f"bad token name {n!r}")
            if n in names:
                R.add("FORMAT", n, "tokens.json", f"duplicate token name {n!r} (it will be dropped)")
            names.add(n)
            usage = (t.get("usage") or "").strip()
            if len(usage.split()) < 3:
                R.add("AP-SYS-04", n, "tokens.json", f"token {n!r} needs a usage note saying where and on what it is used")
            if fam == "color":
                vals = t["value"].values() if isinstance(t.get("value"), dict) else [t.get("value")]
                for v in vals:
                    if not isinstance(v, str):
                        R.add("FORMAT", n, "tokens.json", f"color {n!r} has a non-string value")
                        continue
                    m = ALIAS_RE.match(v.strip())
                    if m and m.group(1) not in color_names:
                        R.add("FORMAT", n, "tokens.json", f"{n!r} aliases missing token {m.group(1)!r}")
                    elif not m and not COLOR_OK_RE.match(v.strip()):
                        R.add("FORMAT", n, "tokens.json", f"{n!r} value {v!r} will be dropped (no named colors, var(), color-mix())")
            if fam == "spacing":
                spacing_vals.add(str(t.get("value")))
            if fam == "radius":
                radius_vals.add(str(t.get("value")))
    themes = [t["id"] for t in tokens.get("color", {}).get("themes", [])]
    if len(themes) < 2:
        R.add("FORMAT", "*", "tokens.json", "both a light and a dark theme are required")
    for t in tokens.get("color", {}).get("tokens", []):
        n = t["name"]
        if n + "-hover" in color_names and "on-" + n not in color_names:
            R.add("AP-COLOR-07", n, "tokens.json", f"fill {n!r} has no on-{n} token for text on it")
    for g in tokens.get("type", {}).get("groups", []):
        for s in g.get("styles", []):
            font_sizes.add(str(s.get("fontSize")))
            if s.get("name") and not NAME_RE.match(s["name"]):
                R.add("FORMAT", s["name"], "tokens.json", f"bad type style name {s['name']!r}")
    fonts = tokens.get("type", {}).get("fonts", [])
    groups0 = tokens.get("type", {}).get("groups", [])
    if fonts:
        first = groups0[0] if groups0 else {}
        listed = {s.get("name") for s in first.get("styles", [])}
        if first.get("name") != "Font files":
            R.add("FORMAT", "*", "tokens.json", 'the first type group must be "Font files" so the font files show at the top of Typography')
        else:
            slug = lambda s: re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")
            listed |= {slug(n) for n in listed if n}
            for fam in sorted(f.get("family") for f in fonts if f.get("family") not in listed and slug(f.get("family")) not in listed):
                R.add("FORMAT", "*", "tokens.json", f'"Font files" group has no style for {fam!r}')
    if len(font_sizes) > 12:
        R.add("AP-SYS-03", "*", "tokens.json", f"{len(font_sizes)} distinct font sizes; keep the scale tight")

    # ---------- bundle.css ----------
    css_path = os.path.join(proj, "components", "bundle.css")
    css = read(css_path) or ""
    if not css:
        R.add("FORMAT", "*", "components/bundle.css", "missing")
    clean_css = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), css, flags=re.S)
    css_lines = clean_css.splitlines()
    for i, line in enumerate(css_lines, 1):
        where = f"bundle.css:{i}"
        if re.search(r"(linear|radial|conic)-gradient\(|background-clip:\s*text", line):
            R.add("AP-VIS-01", "*", where, "decorative gradient")
        if re.search(r"border-(left|inline-start)\s*:\s*([3-9]|\d{2,})px", line):
            R.add("AP-VIS-04", "*", where, "thick colored left border accent")
        m = re.search(r"border(-[a-z-]+)?-radius\s*:\s*([^;]+)", line)
        if m:
            for v in re.split(r"\s+", m.group(2).strip()):
                if v and not (v.startswith("var(--radius") or v.startswith(f"var(--{pfx}-radius-") or v in ("0", "50%", "inherit", "999px", "9999px") or v.startswith("calc(var(--radius")):
                    R.add("AP-VIS-06", "*", where, f"radius {v!r} is not a radius token or dial")
        # brand dials (00-base.css :root) must resolve to tokens
        m = re.search(rf"--{pfx}-radius-[a-z]+\s*:\s*([^;]+)", line)
        if m and not re.match(rf"var\(--(radius-|{pfx}-radius-)|0\b", m.group(1).strip()):
            R.add("AP-VIS-06", "*", where, f"dial {m.group(0).strip()!r} must be a radius token")
        m = re.search(rf"--{pfx}-resting-shadow\s*:\s*([^;]+)", line)
        if m and not re.match(r"none\b|var\(--shadow-", m.group(1).strip()):
            R.add("AP-VIS-05", "*", where, f"dial {m.group(0).strip()!r} must be none or a shadow token")
        if RAW_STEP_RE.search(line):
            R.add("AP-COLOR-02", "*", where, "raw palette step in a component; use a semantic token")
        # every declaration on the line (rules are often written on one line), selectors stripped
        for prop, val in re.findall(r"(?:^|[;\s])([a-z-]+)\s*:\s*([^;{}]+)", line.split("{")[-1]):
            if prop in COLOR_PROPS:
                bare = re.sub(r"var\([^()]*\)", "", val)
                if HARD_COLOR_RE.search(bare) or NAMED_RE.search(bare):
                    R.add("AP-COLOR-01", "*", where, f"hard-coded color in `{prop}: {val.strip()}`")
            if re.match(r"(padding|margin|gap|row-gap|column-gap)(-[a-z-]+)?$", prop):
                for v in re.findall(r"(?<![\w.(-])(-?\d+(?:\.\d+)?px)", re.sub(r"var\([^()]*\)|calc\([^;]*\)", "", val)):
                    if v.lstrip("-") not in spacing_vals and v.lstrip("-") not in ("0px", "1px", "2px"):
                        R.add("AP-SYS-01", "*", where, f"spacing {v} is off the spacing scale")
            if prop == "font-size":
                v = val.strip()
                if not (v.startswith("var(") or v in font_sizes or v in ("inherit", "100%", "1em")):
                    R.add("AP-SYS-02", "*", where, f"font-size {v} is not in the type scale")
        if EMOJI_RE.search(line):
            R.add("AP-VIS-03", "*", where, "emoji")
    # focus outlines
    # an outline removed (none / 0 / transparent) needs a visible replacement: a :focus-visible rule
    # on the same element that paints something, or a :focus-within ring on its component block
    for m in re.finditer(r"([^{}]+)\{([^{}]*outline\s*:\s*(none|0|[^;{}]*transparent)[^{}]*)\}", clean_css):
        body = m.group(2)
        for sel in m.group(1).split(","):
            sel = sel.strip()
            # explicit, verified hand-off: /* @focus-ring-on .fw-x__box */ inside the rule
            rule_src = re.search(re.escape(sel) + r"[^{]*\{[^}]*\}", css)
            a = re.search(r"@focus-ring-on\s+(\S+)", rule_src.group(0)) if rule_src else None
            if a and re.search(re.escape(a.group(1)) + r"[^{,]*:(focus-within|focus-visible)[^{]*\{[^}]*(box-shadow\s*:\s*(?!none)|border-color)", clean_css):
                continue
            if ":focus-visible" in sel and re.search(r"box-shadow\s*:\s*(?!none)|border-color|background", body):
                continue
            base = re.sub(r":(focus|focus-visible|hover|active)\b.*$", "", sel)
            block = re.match(r"\.[a-z0-9]+-[a-z0-9-]+?(?=__|--|:|\.|\[|\s|$)", base)
            ok = re.search(re.escape(base) + r"[^{,]*:focus-visible[^{]*\{[^}]*(box-shadow\s*:\s*(?!none)|border-color|background)", clean_css)
            if not ok and block:
                ok = re.search(re.escape(block.group(0)) + r"[^{,]*:(focus-within|focus-visible)[^{]*\{[^}]*(box-shadow\s*:\s*(?!none)|border-color)", clean_css)
            if not ok:
                R.add("AP-A11Y-02", "*", "bundle.css", f"`{sel}` removes the outline with no visible :focus-visible / :focus-within replacement")
    if re.search(r"\b(transition|animation)\s*:", clean_css) and "prefers-reduced-motion" not in clean_css:
        R.add("AP-A11Y-04", "*", "bundle.css", "motion with no prefers-reduced-motion handling")

    # ---------- components ----------
    bundle = read(os.path.join(proj, "components", "bundle.js")) or ""
    hm = re.match(r"/\*\s*@ds-bundle:\s*(\{.*?\})\s*\*/", bundle)
    exported = [c["name"] for c in json.loads(hm.group(1))["components"]] if hm else []
    if not hm:
        R.add("FORMAT", "*", "components/bundle.js", "missing or has no @ds-bundle header (run assemble.py)")
    for bad in ("</script", "<!--"):
        if bad in bundle.lower():
            R.add("FORMAT", "*", "components/bundle.js", f"contains literal {bad}")
    if EMOJI_RE.search(bundle):
        R.add("AP-VIS-03", "*", "components/bundle.js", "emoji in component code")
    # libraries: every lib("Global") the bundle uses is declared and shipped in components/lib/
    used_libs = set(re.findall(r'\blib\("([A-Za-z_$][\w$]*)"\)', bundle))
    lib_decl = {}
    for lp in (os.path.join(root, "build", "libraries.json"), os.path.join(proj, "design-system.json")):
        if os.path.exists(lp):
            data = json.load(open(lp, encoding="utf-8"))
            for lib in data if isinstance(data, list) else data.get("libraries", []):
                if isinstance(lib, dict) and lib.get("global") and lib.get("file"):
                    lib_decl[lib["global"]] = lib["file"]
            break
    for g in sorted(used_libs - set(lib_decl)):
        R.add("FORMAT", "*", "components/bundle.js", f"uses library window.{g} but build/libraries.json doesn't declare it")
    for g, f in sorted(lib_decl.items()):
        text = read(os.path.join(proj, f))
        if text is None:
            R.add("FORMAT", "*", f, f"library window.{g} is declared but its file is missing (re-run build.py setup)")
        elif re.search(r"</script|<!--", text, re.I):
            R.add("FORMAT", "*", f, "contains a literal </script or <!--")

    comp_dirs = {os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(proj, "components", "*", "*"))}
    comp_dirs.discard("lib")
    for comp in sorted(set(exported) | comp_dirs):
        if comp == "Cover":
            continue
        cdir = os.path.join(proj, "components", comp)
        readme, preview = read(os.path.join(cdir, "README.md")), read(os.path.join(cdir, "preview.html"))
        if comp not in exported:
            R.add("FORMAT", comp, f"components/{comp}/", "folder exists but the bundle does not export it")
        if readme is None:
            R.add("AP-SYS-05", comp, f"components/{comp}/README.md", "missing")
        else:
            for hd in README_HEADINGS:
                if not re.search(rf"^#+\s*{re.escape(hd)}\b", readme, re.M | re.I):
                    R.add("AP-SYS-05", comp, f"components/{comp}/README.md", f"missing section '{hd}'")
            if EMOJI_RE.search(readme):
                R.add("AP-VIS-03", comp, f"components/{comp}/README.md", "emoji")
        if preview is None:
            R.add("AP-SYS-05", comp, f"components/{comp}/preview.html", "missing")
            continue
        where = f"components/{comp}/preview.html"
        if not re.match(r"<!--\s*@dsCard\b[^>]*group=\"[^\"]+\"[^>]*-->", preview.splitlines()[0] if preview else ""):
            R.add("FORMAT", comp, where, 'line 1 must be <!-- @dsCard group="…" height=N -->')
        if FORBIDDEN_TAGS_RE.search(preview):
            R.add("FORMAT", comp, where, "iframe/object/embed/noscript are not allowed in previews")
        if EMOJI_RE.search(preview):
            R.add("AP-VIS-03", comp, where, "emoji")
        if re.search(r"(linear|radial|conic)-gradient\(", preview):
            R.add("AP-VIS-01", comp, where, "decorative gradient")
        for i in lines_of(preview, FILLER_RE.pattern):
            R.add("AP-COPY-03", comp, f"{where}:{i}", "filler content; use realistic brand-domain copy")
        for v in VAGUE:
            for i in lines_of(preview, rf"[\"'>]{re.escape(v)}[\"'<]"):
                R.add("AP-COPY-01", comp, f"{where}:{i}", f"vague label {v!r}; use verb + object")
        for style in re.findall(r"<style[^>]*>(.*?)</style>", preview, re.S) + re.findall(r'style="([^"]*)"', preview):
            s = re.sub(r"var\([^()]*\)", "", style)
            if HARD_COLOR_RE.search(s):
                R.add("AP-COLOR-01", comp, where, "hard-coded color in the preview's styles")
            if RAW_STEP_RE.search(style):
                R.add("AP-COLOR-02", comp, where, "raw palette step in a preview")
        for m in re.finditer(r"IconButton\s*,\s*\{([^}]*)\}", preview):
            if "label" not in m.group(1):
                R.add("AP-COMP-05", comp, where, "IconButton without a label prop")
        # states
        kebab_name = CLASS_ALIAS.get(comp, kebab(comp))
        sels = " ".join(sel for sel in re.findall(r"([^{}]+)\{", clean_css) if f".{pfx}-{kebab_name}" in sel)
        for kind in KIND.get(comp, []):
            for state, needles in STATES[kind]:
                if not any(n in sels for n in needles):
                    R.add("AP-COMP-01", comp, "bundle.css", f"no {state} state styled for .{pfx}-{kebab_name}")
    cover_dir = os.path.join(proj, "components", "Cover")
    if not os.path.exists(os.path.join(cover_dir, "preview.html")):
        R.add("FORMAT", "Cover", "components/Cover/preview.html", "missing (write it last, per the type's cover.md)")
    elif os.path.exists(os.path.join(cover_dir, "README.md")):
        R.add("FORMAT", "Cover", "components/Cover/", "must be bare: a README.md there turns the cover into a component")
    if "IconButton" in exported and "aria-label" not in bundle:
        R.add("AP-COMP-05", "IconButton", "bundle.js", "IconButton never sets aria-label")

    # ---------- docs ----------
    readme = read(os.path.join(proj, "README.md"))
    if readme is None:
        R.add("FORMAT", "*", "README.md", "missing: every system needs one")
    else:
        if not re.search(r"^##\s*Agent rules", readme, re.M):
            R.add("AP-SYS-05", "*", "README.md", "missing the '## Agent rules' section")
        for e in exceptions:
            if e.get("rule") and e["rule"] not in readme:
                R.add("FORMAT", "*", "README.md", f"exception {e['rule']} ({e.get('scope')}) is not listed under Agent rules → Intentional exceptions")
    for md in glob.glob(os.path.join(proj, "*.md")):
        text = read(md)
        if EMOJI_RE.search(text):
            R.add("AP-VIS-03", "*", os.path.relpath(md, proj), "emoji")
        if re.search(r"\blorem ipsum\b", text, re.I):
            R.add("AP-COPY-03", "*", os.path.relpath(md, proj), "lorem ipsum")

    # ---------- report ----------
    print(f"lint: {len(exported)} components exported, {len(names)} tokens")
    for i in R.intentional:
        print("  INTENTIONAL", i)
    for f in R.fails:
        print("  FAIL", f)
    if R.fails:
        print(f"{len(R.fails)} violations: fix them (see references/anti-patterns.md), then re-run.")
        sys.exit(1)
    print("no violations.")


if __name__ == "__main__":
    if sys.platform == "win32" and not sys.flags.utf8_mode:  # Windows: read and write every file as UTF-8
        import subprocess
        sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv, env=dict(os.environ, PYTHONUTF8="1")))
    main()
