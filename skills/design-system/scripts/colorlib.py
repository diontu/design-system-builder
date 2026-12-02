"""Small color toolkit shared by the design-system scripts (no dependencies).

sRGB hex <-> OKLCH conversion, gamut mapping, WCAG 2 contrast, and
alias resolution for tokens.json color tokens.
"""
import math
import re

HEX_RE = re.compile(r"^#([0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
ALIAS_RE = re.compile(r"^\{([A-Za-z0-9][A-Za-z0-9_.-]{0,63})\}$")
FUNC_RE = re.compile(r"^(rgba?|hsla?)\(([^()]*)\)$", re.I)


# ---------- parsing ----------

def parse_color(value):
    """Return (r, g, b, a) floats 0..1 for hex / rgb() / hsl(), else None."""
    v = value.strip()
    m = HEX_RE.match(v)
    if m:
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return (r, g, b, a)
    m = FUNC_RE.match(v)
    if m:
        kind = m.group(1).lower()
        parts = [p for p in re.split(r"[\s,/]+", m.group(2).strip()) if p]
        def num(p, scale):
            return float(p[:-1]) / 100 if p.endswith("%") else float(p) / scale
        try:
            if kind.startswith("rgb"):
                r, g, b = (num(p, 255) for p in parts[:3])
                a = num(parts[3], 1) if len(parts) > 3 else 1.0
                return (r, g, b, a)
            hue = float(parts[0].replace("deg", ""))
            s, l = num(parts[1], 100), num(parts[2], 100)
            a = num(parts[3], 1) if len(parts) > 3 else 1.0
            return (*hsl_to_rgb(hue, s, l), a)
        except (ValueError, IndexError):
            return None
    return None


def hsl_to_rgb(h, s, l):
    c = (1 - abs(2 * l - 1)) * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = l - c / 2
    seg = int(h // 60) % 6
    r, g, b = [(c, x, 0), (x, c, 0), (0, c, x), (0, x, c), (x, 0, c), (c, 0, x)][seg]
    return (r + m, g + m, b + m)


def to_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02x}" for c in rgb[:3])


# ---------- OKLCH ----------

def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


def rgb_to_oklch(rgb):
    r, g, b = (_lin(c) for c in rgb[:3])
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(x) ** (1 / 3), x) for x in (l, m, s))
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    C = math.hypot(A, B)
    H = math.degrees(math.atan2(B, A)) % 360
    return (L, C, H)


def oklch_to_rgb_unclamped(L, C, H):
    A = C * math.cos(math.radians(H))
    B = C * math.sin(math.radians(H))
    l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
    m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
    s = (L - 0.0894841775 * A - 1.2914855480 * B) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    b = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return tuple(_gam(c) if c >= 0 else -_gam(-c) for c in (r, g, b))


def oklch_to_hex(L, C, H):
    """Gamut-map by reducing chroma until the color fits sRGB."""
    lo, hi = 0.0, C
    rgb = oklch_to_rgb_unclamped(L, C, H)
    if all(-1e-4 <= c <= 1 + 1e-4 for c in rgb):
        return to_hex(rgb)
    for _ in range(30):
        mid = (lo + hi) / 2
        rgb = oklch_to_rgb_unclamped(L, mid, H)
        if all(-1e-4 <= c <= 1 + 1e-4 for c in rgb):
            lo = mid
        else:
            hi = mid
    return to_hex(oklch_to_rgb_unclamped(L, lo, H))


# ---------- contrast ----------

def luminance(rgb):
    r, g, b = (_lin(c) for c in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def composite(fg, bg):
    """Alpha-composite fg (rgba) over an opaque bg."""
    a = fg[3] if len(fg) > 3 else 1.0
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


def contrast(fg, bg):
    if len(bg) > 3 and bg[3] < 1:
        bg = composite(bg, (1, 1, 1, 1))
    if len(fg) > 3 and fg[3] < 1:
        fg = composite(fg, bg)
    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def contrast_hex(a, b):
    return contrast(parse_color(a), parse_color(b))


# ---------- tokens.json resolution ----------

class ColorTokens:
    """Resolve tokens.json color values per theme, following {alias} chains."""

    def __init__(self, tokens_json):
        color = tokens_json.get("color", {})
        self.themes = [t["id"] for t in color.get("themes", [])] or ["light"]
        self.first = self.themes[0]
        self.raw = {}
        for t in color.get("tokens", []):
            self.raw[t["name"]] = t.get("value")

    def raw_value(self, name, theme):
        v = self.raw.get(name)
        if v is None:
            return None
        if isinstance(v, str):
            return v
        if isinstance(v, dict):
            return v.get(theme, v.get(self.first))
        return None

    def resolve(self, name, theme, depth=0):
        """Return the final color string for name in theme, or None."""
        if depth > 16:
            return None
        v = self.raw_value(name, theme)
        if v is None:
            return None
        m = ALIAS_RE.match(v.strip())
        if m:
            return self.resolve(m.group(1), theme, depth + 1)
        return v

    def rgba(self, name, theme):
        v = self.resolve(name, theme)
        return parse_color(v) if v else None
