#!/usr/bin/env python3
"""Build the test fixture (Fernway, the sample brand the templates are written for) from
scratch with the plugin's own scripts, then run every check. No Claude involved: copy.json
keeps the sample wording, WRITE: keys get placeholder text, icon: keys their names.

  python3 tests/build_fixture.py <out-dir> [--browser auto|chromium|firefox]

Exit 0 only if setup, docs, assemble, contrast, lint and the full render pass.
The built system stays in <out-dir> (CI uploads its screenshots; run_negative.py reuses it).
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
REPO = os.path.dirname(HERE)
SKILL = os.path.join(REPO, "skills", "design-system")
SCRIPTS = os.path.join(SKILL, "scripts")
FIXTURE = os.path.join(HERE, "fixture")
# every word the docs check flags as the sample brand's: the fixture IS the sample brand
SAMPLE_WORDS = ("trip,trips,itinerary,itineraries,fernway,sintra,lisbon,belem,belém,maya,jonas,priya,cabin,big sur,"
                "hike,hikes,pasteis,pastéis,porto,vote,votes,voted,voting,packing,budget,budgets,split,place,places,"
                "expense,expenses,cost,costs,cities,destination,destinations,flight,flights,friend,friends")


def run(args, **kw):
    print("$ " + " ".join(os.path.basename(a) if a.startswith(SCRIPTS) else a for a in args), flush=True)
    r = subprocess.run([sys.executable] + args, text=True, **kw)
    return r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--browser", default="auto")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    if os.path.exists(out):
        shutil.rmtree(out)
    cfg = json.load(open(os.path.join(FIXTURE, "setup.json"), encoding="utf-8"))
    icons = sorted({m for p in glob.glob(os.path.join(SKILL, "templates", "docs", "**", "*"), recursive=True) if os.path.isfile(p)
                    for m in re.findall(r"\{\{icon:([a-z0-9-]+)\}\}", open(p, encoding="utf-8").read())})
    setup = [os.path.join(SCRIPTS, "build.py"), "setup", out, "--name", cfg["name"], "--prefix", cfg["prefix"],
             "--namespace", cfg["namespace"], "--display", cfg["display"], "--display-kind", cfg["display_kind"],
             "--body", cfg["body"], "--radius", cfg["radius"], "--duration", cfg["duration"], "--stroke", cfg["stroke"],
             "--icons", ",".join(icons), "--primary", cfg["primary"], "--accent", cfg["accent"]]
    if run(setup):
        sys.exit("fixture: setup failed")

    copy_path = os.path.join(out, "build", "copy.json")
    copy = json.load(open(copy_path, encoding="utf-8"))
    for group in copy.values():
        for k in group:
            if k.startswith("WRITE:"):
                group[k] = "Fixture text for this instruction."
            elif k.startswith("icon:"):
                group[k] = k[5:]
    with open(copy_path, "w", encoding="utf-8") as f:
        json.dump(copy, f, indent=1, ensure_ascii=False)

    proj = os.path.join(out, "project")
    shutil.copyfile(os.path.join(FIXTURE, "README.md"), os.path.join(proj, "README.md"))
    shutil.copyfile(os.path.join(FIXTURE, "content.md"), os.path.join(proj, "content.md"))
    os.makedirs(os.path.join(proj, "components", "Cover"), exist_ok=True)
    shutil.copyfile(os.path.join(FIXTURE, "Cover", "preview.html"), os.path.join(proj, "components", "Cover", "preview.html"))

    env = dict(os.environ)
    if a.browser != "auto":
        env["DS_RENDER_BROWSER"] = a.browser
    code = run([os.path.join(SCRIPTS, "build.py"), "check", out, "--full", "--allow", SAMPLE_WORDS], env=env)
    sys.exit(code)


if __name__ == "__main__":
    main()
