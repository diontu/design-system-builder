#!/usr/bin/env python3
"""Fast checks on the repo itself (no network, no browser):
- every script compiles on this Python;
- plugin.json and marketplace.json parse and agree on name and version;
- SKILL.md has valid frontmatter (name, description within 1024 characters);
- the pre-built libraries match vendor/package.json and the runtime's lib() table, and carry their licenses;
- every component template has a README (with an Implementation section) and a preview with its marker line.

  python3 tests/check_repo.py
"""
import glob
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(REPO, "skills", "design-system")
fails = []


def fail(msg):
    fails.append(msg)


def read(p):
    return open(p, encoding="utf-8").read()


# scripts compile
for p in sorted(glob.glob(os.path.join(REPO, "**", "*.py"), recursive=True)):
    if "node_modules" in p:
        continue
    try:
        compile(read(p), p, "exec")
    except SyntaxError as e:
        fail(f"{os.path.relpath(p, REPO)} doesn't compile on Python {sys.version.split()[0]}: line {e.lineno}: {e.msg}")

# Windows paths: a folder from glob("*/") ends in a backslash there, and relpath uses backslashes
for p in sorted(glob.glob(os.path.join(SKILL, "scripts", "*.py"))):
    for n, line in enumerate(read(p).splitlines(), 1):
        if 'rstrip("/")' in line:
            fail(f"scripts/{os.path.basename(p)}:{n}: rstrip(\"/\") misses Windows' backslash; use os.path.normpath")

# manifests
plugin = json.loads(read(os.path.join(REPO, ".claude-plugin", "plugin.json")))
market = json.loads(read(os.path.join(REPO, ".claude-plugin", "marketplace.json")))
entry = next((p for p in market.get("plugins", []) if p.get("name") == plugin.get("name")), None)
if not entry:
    fail("marketplace.json has no plugin entry named " + repr(plugin.get("name")))
elif entry.get("version") != plugin.get("version"):
    fail(f"versions differ: plugin.json {plugin.get('version')} vs marketplace.json {entry.get('version')}")
if not re.match(r"^\d+\.\d+\.\d+$", plugin.get("version", "")):
    fail("plugin.json version isn't MAJOR.MINOR.PATCH")

# SKILL.md frontmatter
skill = read(os.path.join(SKILL, "SKILL.md"))
m = re.match(r"^---\n(.*?)\n---\n", skill, re.S)
if not m:
    fail("SKILL.md has no frontmatter")
else:
    fm = dict(re.findall(r"^(\w+):\s*(.*)$", m.group(1), re.M))
    if fm.get("name") != os.path.basename(SKILL):
        fail(f"SKILL.md name {fm.get('name')!r} doesn't match its folder {os.path.basename(SKILL)!r}")
    if not fm.get("description") or len(fm["description"]) > 1024:
        fail(f"SKILL.md description is missing or over 1024 characters ({len(fm.get('description', ''))})")
if "python3 <skill>" in skill:
    fail("SKILL.md hardcodes python3; use <python> (the requirements check prints the right command)")

# libraries
libs = json.loads(read(os.path.join(SKILL, "templates", "lib", "libraries.json")))
vendor = json.loads(read(os.path.join(REPO, "vendor", "package.json")))["dependencies"]
runtime = read(os.path.join(SKILL, "templates", "runtime.js"))
table = dict(re.findall(r'(\w+): "([\w.-]+\.js)"', re.search(r"var LIB_FILES = \{(.*?)\};", runtime).group(1)))
for lib in libs:
    f = os.path.join(SKILL, "templates", "lib", os.path.basename(lib["file"]))
    if not os.path.exists(f):
        fail(f"library file missing: {lib['file']}")
        continue
    head = read(f)[:400]
    if not head.startswith("/*!") or lib["name"] not in head:
        fail(f"{lib['file']} has no license banner naming {lib['name']} (rebuild it: cd vendor && npm run build)")
    if vendor.get(lib["name"]) != lib["version"]:
        fail(f"{lib['name']}: vendor/package.json says {vendor.get(lib['name'])}, the built file is {lib['version']} (rebuild)")
    if table.get(lib["global"]) != os.path.basename(lib["file"]):
        fail(f"runtime.js LIB_FILES doesn't map {lib['global']} to {os.path.basename(lib['file'])}")
used = set(re.findall(r'\blib\("(\w+)"\)', "".join(read(p) for p in glob.glob(os.path.join(SKILL, "templates", "starter", "components", "*.js")))))
for g in sorted(used - {l["global"] for l in libs}):
    fail(f"starter components use lib({g!r}) but templates/lib/libraries.json doesn't ship it")

# component templates
for d in sorted(glob.glob(os.path.join(SKILL, "templates", "docs", "components", "*", ""))):
    comp = os.path.basename(os.path.dirname(d))
    rd, pv = os.path.join(d, "README.md"), os.path.join(d, "preview.html")
    if not os.path.exists(rd) or "## Implementation" not in read(rd):
        fail(f"templates/docs/components/{comp}/README.md is missing or has no '## Implementation' section")
    if not os.path.exists(pv) or not re.match(r"<!--\s*@dsCard\b", read(pv)):
        fail(f"templates/docs/components/{comp}/preview.html is missing or doesn't start with its @dsCard marker")

if fails:
    print("\n".join("FAIL " + f for f in fails))
    sys.exit(1)
print(f"repo: ok (Python {sys.version.split()[0]}, {len(libs)} libraries, plugin {plugin['version']})")
