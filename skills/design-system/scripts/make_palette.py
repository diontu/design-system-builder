#!/usr/bin/env python3
"""Generate the color family of tokens.json from 1-3 brand colors.

Produces, for each role (primary, secondary, accent, neutral, success,
warning, danger, info), an 11-step scale (50..950) in OKLCH, keeps each
brand hex EXACT at its nearest step, then maps semantic tokens for a light
and a dark theme, choosing steps by contrast so every text/background pair
it creates passes WCAG AA.

Usage:
  python3 make_palette.py --primary "#2f6b4f" [--secondary HEX] [--accent HEX]
      [--neutral-hue DEG] [--neutral-chroma 0.012]
      [--success HEX] [--warning HEX] [--danger HEX] [--info HEX]
      --out build/palette.json

Output JSON: {"color": <tokens.json color object>, "focusRing": {theme: shadow},
"pairs": [...], "anchors": {...}, "warnings": [...]}
Merge "color" into project/tokens.json and "pairs" into build/contrast-pairs.json.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from colorlib import contrast_hex, oklch_to_hex, parse_color, rgb_to_oklch  # noqa: E402

STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
BRAND_L = [0.975, 0.94, 0.885, 0.80, 0.71, 0.62, 0.53, 0.45, 0.37, 0.29, 0.22]
NEUTRAL_L = [0.985, 0.965, 0.92, 0.87, 0.71, 0.555, 0.45, 0.37, 0.27, 0.21, 0.165]
STATUS_DEFAULT = {  # (L, C, H) of the base; deliberately not red/green-only
    "success": (0.55, 0.13, 155),
    "warning": (0.78, 0.15, 75),
    "danger": (0.56, 0.19, 27),
    "info": (0.56, 0.13, 250),
}
# Hue range each status may move within and still read as itself.
STATUS_RANGE = {"success": (120, 185), "warning": (42, 105), "danger": (12, 40), "info": (190, 285)}
MIN_GAP = 30          # from brand hues
MIN_STATUS_GAP = 20   # between status hues (they also differ in lightness and always carry an icon or word)


def pick_status_hue(s, default_h, avoid_brand, avoid_status):
    """Smallest move from the default hue, inside the status's range, that clears the brand and other status hues."""
    lo, hi = STATUS_RANGE[s]
    for step in range(0, 181):
        for h in (default_h + step, default_h - step):
            if lo <= h <= hi and all(hue_dist(h, x) >= MIN_GAP for x in avoid_brand) \
                    and all(hue_dist(h, x) >= MIN_STATUS_GAP for x in avoid_status):
                return h
    return None


ROLE_PURPOSE = {
    "primary": "the main brand color: the one primary action per view, selected and active states",
    "secondary": "supporting brand color: secondary emphasis, illustrations, charts, selected chips",
    "accent": "sparing highlight: new-feature callouts, data highlights; never for actions",
    "success": "confirmations and completed states, always with an icon or word",
    "warning": "caution states that still let the person continue, always with an icon or word",
    "danger": "errors and destructive actions, always with an icon or word",
    "info": "neutral, informative messages, always with an icon or word",
}


def hue_dist(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def make_scale(base_hex=None, lch=None, lightness=BRAND_L, chroma_floor=0.25):
    """Return ({step: hex}, anchor_step or None)."""
    if base_hex:
        Lb, Cb, Hb = rgb_to_oklch(parse_color(base_hex))
    else:
        Lb, Cb, Hb = lch
    scale = {}
    for step, L in zip(STEPS, lightness):
        f = max(chroma_floor, 1 - abs(L - Lb) / 0.75)
        if L < 0.33:  # deep steps back dark-theme soft fills: keep them quiet, not glaring
            f *= 0.6
        scale[step] = oklch_to_hex(L, Cb * f, Hb)
    anchor = None
    if base_hex:
        idx = min(range(len(STEPS)), key=lambda i: abs(lightness[i] - Lb))
        anchor = STEPS[idx]
        scale[anchor] = base_hex.lower()
    return scale, anchor, (Lb, Cb, Hb)


def neutral_scale(hue, chroma):
    return {s: oklch_to_hex(L, chroma * (0.6 if L > 0.95 else 1), hue) for s, L in zip(STEPS, NEUTRAL_L)}


class Builder:
    def __init__(self):
        self.tokens = []
        self.pairs = []
        self.hex = {}  # name -> {theme: hex}

    def add(self, name, value, usage, hexes):
        self.tokens.append({"name": name, "value": value, "usage": usage})
        self.hex[name] = hexes

    def pair(self, fg, bg, kind="text"):
        self.pairs.append({"fg": fg, "bg": bg, "kind": kind})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--primary", required=True)
    ap.add_argument("--secondary")
    ap.add_argument("--accent")
    ap.add_argument("--neutral-hue", type=float)
    ap.add_argument("--neutral-chroma", type=float, default=0.012)
    for s in STATUS_DEFAULT:
        ap.add_argument(f"--{s}")
    ap.add_argument("--no-auto-status", action="store_true", help="keep default status hues even when they clash")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    warnings = []
    scales, anchors, lch = {}, {}, {}

    scales["primary"], anchors["primary"], lch["primary"] = make_scale(a.primary)
    Lp, Cp, Hp = lch["primary"]
    if a.secondary:
        scales["secondary"], anchors["secondary"], lch["secondary"] = make_scale(a.secondary)
    else:
        scales["secondary"], anchors["secondary"], lch["secondary"] = make_scale(lch=(0.50, Cp * 0.6, (Hp - 35) % 360))
        warnings.append("secondary was derived (primary hue -35deg, 60% chroma): pass --secondary to choose it")
    if a.accent:
        scales["accent"], anchors["accent"], lch["accent"] = make_scale(a.accent)
    else:
        scales["accent"], anchors["accent"], lch["accent"] = make_scale(lch=(0.70, max(0.12, Cp), (Hp + 180) % 360))
        warnings.append("accent was derived (complement of primary): pass --accent to choose it")

    nh = a.neutral_hue if a.neutral_hue is not None else Hp
    scales["neutral"] = neutral_scale(nh, a.neutral_chroma)
    scales["neutral"][0] = "#ffffff"

    shifted = []
    for s, default in STATUS_DEFAULT.items():
        given = getattr(a, s)
        if given:
            scales[s], anchors[s], lch[s] = make_scale(given)
        else:
            avoid = [lch[b][2] for b in ("primary", "secondary", "accent") if lch[b][1] > 0.06]
            others = [lch[x][2] if x in lch else STATUS_DEFAULT[x][2] for x in STATUS_DEFAULT if x != s]
            h = default[2] if a.no_auto_status else pick_status_hue(s, default[2], avoid, others)
            if h is not None and h != default[2]:
                shifted.append(f"{s} moved from hue {default[2]} to {h:.0f} to stay {MIN_GAP}deg+ from the brand colors "
                               f"(pass --{s} to choose it yourself)")
                default = (default[0], default[1], h)
            scales[s], _, lch[s] = make_scale(lch=default)
            anchors[s] = None
        for brand in ("primary", "secondary", "accent"):
            Lb, Cb, Hb = lch[brand]
            Ls, Cs, Hs = lch[s]
            if Cb > 0.06 and hue_dist(Hb, Hs) < 25:
                warnings.append(
                    f"{brand} (hue {Hb:.0f}) is within 25deg of {s} (hue {Hs:.0f}): either share the hue on purpose "
                    f"(state it in the README) or pass --{s} with a hue 30deg+ away"
                )

    b = Builder()
    themes = ["light", "dark"]
    N = scales["neutral"]

    def ref(role, step):
        return f"{{{role}-{step}}}" if step != 0 else "{neutral-0}"

    def hx(role, step):
        return scales[role][step]

    # --- raw scales ---
    b.add("neutral-0", "#ffffff", "Pure white: the light theme's surface; on-color for dark fills.", {"light": "#ffffff", "dark": "#ffffff"})
    for role in ["primary", "secondary", "accent", "neutral", "success", "warning", "danger", "info"]:
        for step in STEPS:
            note = "Palette step. Components use the semantic tokens; use steps directly only for illustration and data visualization."
            if anchors.get(role) == step:
                note = "The exact brand color. " + note
            b.add(f"{role}-{step}", scales[role][step], note, {"light": scales[role][step], "dark": scales[role][step]})

    # --- neutrals: surfaces ---
    surf = {
        "bg": ((("neutral", 50)), ("neutral", 950), "Page background behind everything."),
        "surface": (("neutral", 0), ("neutral", 900), "Cards, panels, inputs: the default container fill."),
        "surface-raised": (("neutral", 0), ("neutral", 800), "Menus, popovers, dialogs: anything floating above surface (pair with a shadow token)."),
        "surface-sunken": (("neutral", 100), ("neutral", 950), "Wells, skeletons, disabled fields and table headers: recessed below surface."),
        "surface-inverse": (("neutral", 900), ("neutral", 100), "Tooltips and the toast: the inverted surface."),
    }
    sunken_dark = oklch_to_hex(NEUTRAL_L[-1] - 0.045, a.neutral_chroma, nh)
    for name, (lt, dk, usage) in surf.items():
        if name == "surface-sunken":
            b.add(name, {"light": ref(*lt), "dark": sunken_dark}, usage, {"light": hx(*lt), "dark": sunken_dark})
            continue
        b.add(name, {"light": ref(*lt), "dark": ref(*dk)}, usage, {"light": hx(*lt) if lt[1] else "#ffffff", "dark": hx(*dk)})
    grounds = ["bg", "surface", "surface-raised", "surface-sunken"]
    G = {t: [b.hex[g][t] for g in grounds] for t in themes}

    def first_passing(role, start, direction, test):
        idx = STEPS.index(start)
        order = list(range(idx, len(STEPS))) if direction > 0 else list(range(idx, -1, -1))
        for i in order:
            if test(scales[role][STEPS[i]]):
                return STEPS[i]
        return STEPS[order[-1]]

    def text_token(name, role, start, usage, extra_grounds=None, min_ratio=4.5, kind="text"):
        vals, hexes = {}, {}
        for t in themes:
            gs = G[t] + [b.hex[g][t] for g in (extra_grounds or [])]
            direction = 1 if t == "light" else -1
            st = start[t]
            step = first_passing(role, st, direction, lambda c: all(contrast_hex(c, g) >= min_ratio for g in gs))
            vals[t] = ref(role, step)
            hexes[t] = hx(role, step)
        b.add(name, vals, usage, hexes)
        for g in grounds + (extra_grounds or []):
            b.pair(name, g, kind)

    on_light, on_dark = "#ffffff", N[950]

    text_token("text", "neutral", {"light": 900, "dark": 50}, "Body text and headings, on bg, surface, surface-raised and surface-sunken.")
    text_token("text-muted", "neutral", {"light": 600, "dark": 400}, "Secondary text, helper text, metadata, placeholders; on bg and every surface.")
    b.add("text-disabled", {"light": "{neutral-400}", "dark": "{neutral-600}"},
          "Disabled labels only (exempt from contrast minimums); never for content people need to read.",
          {"light": N[400], "dark": N[600]})
    b.add("text-inverse", {"light": "{neutral-50}", "dark": "{neutral-950}"}, "Text on surface-inverse (tooltips, toasts).",
          {"light": N[50], "dark": N[950]})
    b.pair("text-inverse", "surface-inverse")
    b.add("border", {"light": "{neutral-200}", "dark": "{neutral-700}"},
          "Decorative dividers and card outlines that carry no meaning.", {"light": N[200], "dark": N[700]})
    text_token("border-strong", "neutral", {"light": 500, "dark": 500},
               "Control borders (inputs, checkboxes, radios, switch tracks): 3:1 on every surface.", min_ratio=3, kind="ui")
    b.add("overlay", {"light": N[950] + "80", "dark": "#000000b3"}, "Scrim behind dialogs and drawers.",
          {"light": N[950] + "80", "dark": "#000000b3"})

    # --- roles ---
    for role in ["primary", "secondary", "accent", "success", "warning", "danger", "info"]:
        purpose = ROLE_PURPOSE[role]
        anchor = anchors.get(role) or (400 if role == "warning" else 600)
        fills, ons, hexes_fill, hexes_on = {}, {}, {}, {}
        hover, active, hover_hex, active_hex = {}, {}, {}, {}
        for t in themes:
            start = anchor if t == "light" else min(STEPS, key=lambda s: abs(s - 400)) if anchor >= 400 else anchor
            if t == "dark" and role == "warning":
                start = 400
            # nearest step (searching outward) whose best on-color reaches 4.5
            idx = STEPS.index(start)
            chosen = None
            for k in range(len(STEPS)):
                for i in ([idx + k, idx - k] if t == "light" else [idx - k, idx + k]):
                    if 0 <= i < len(STEPS):
                        c = scales[role][STEPS[i]]
                        if max(contrast_hex(on_light, c), contrast_hex(on_dark, c)) >= 4.5:
                            chosen = STEPS[i]
                            break
                if chosen:
                    break
            chosen = chosen or start
            fill = scales[role][chosen]
            on = on_light if contrast_hex(on_light, fill) >= contrast_hex(on_dark, fill) else on_dark
            ons[t] = "{neutral-0}" if on == on_light else "{neutral-950}"
            hexes_on[t] = on
            fills[t] = ref(role, chosen)
            hexes_fill[t] = fill
            # hover/active move AWAY from the on-color so the label keeps its contrast
            d = 1 if on == on_light else -1
            ci = STEPS.index(chosen)
            hi_ = STEPS[max(0, min(len(STEPS) - 1, ci + d))]
            ai_ = STEPS[max(0, min(len(STEPS) - 1, ci + 2 * d))]
            hover[t], active[t] = ref(role, hi_), ref(role, ai_)
            hover_hex[t], active_hex[t] = scales[role][hi_], scales[role][ai_]
        b.add(role, fills, f"Fill for {purpose}. Label it with on-{role}.", hexes_fill)
        b.add(f"{role}-hover", hover, f"Hover fill for {role} controls.", hover_hex)
        b.add(f"{role}-active", active, f"Pressed fill for {role} controls.", active_hex)
        b.add(f"on-{role}", ons, f"Text and icons on a {role}, {role}-hover or {role}-active fill.", hexes_on)
        for fill_name in (role, f"{role}-hover", f"{role}-active"):
            b.pair(f"on-{role}", fill_name)
        b.add(f"{role}-soft", {"light": ref(role, 100), "dark": ref(role, 900)},
              f"Tinted background for {role} badges, alerts and selected rows; text on it is {role}-text.",
              {"light": hx(role, 100), "dark": hx(role, 900)})
        text_token(f"{role}-text", role, {"light": anchor if anchor >= 500 else 600, "dark": 300},
                   f"{role.capitalize()} as text and icons, on bg, every surface and {role}-soft.",
                   extra_grounds=[f"{role}-soft"])

    text_token("focus", "primary", {"light": anchors["primary"] if anchors["primary"] >= 500 else 600, "dark": 400},
               "Keyboard focus ring color: 3:1 on bg and every surface.", min_ratio=3, kind="ui")
    b.add("link", "{primary-text}", "Inline links: an alias of primary-text, always underlined.", {t: b.hex["primary-text"][t] for t in themes})
    for g in grounds:
        b.pair("link", g)

    focus_ring = {t: f"0 0 0 2px {b.hex['bg'][t]}, 0 0 0 4px {b.hex['focus'][t]}" for t in themes}

    out = {
        "color": {
            "note": "Raw scales (50–950) for each role, then semantic tokens per theme. Components use semantic tokens only.",
            "themes": [{"id": "light", "name": "Light"}, {"id": "dark", "name": "Dark"}],
            "tokens": b.tokens,
        },
        "focusRing": focus_ring,
        "pairs": b.pairs,
        "anchors": {k: v for k, v in anchors.items() if v},
        "warnings": warnings,
        "shifted": shifted,
    }
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w") as f:
        json.dump(out, f, indent=2)
    print(f"wrote {a.out}: {len(b.tokens)} color tokens, {len(b.pairs)} contrast pairs")
    for k, v in out["anchors"].items():
        print(f"  {k}: brand hex kept exact at {k}-{v}")
    for s in shifted:
        print("  SHIFTED:", s)
    for w in warnings:
        print("  WARNING:", w)


if __name__ == "__main__":
    if sys.platform == "win32" and not sys.flags.utf8_mode:  # Windows: read and write every file as UTF-8
        import subprocess
        sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv, env=dict(os.environ, PYTHONUTF8="1")))
    main()
