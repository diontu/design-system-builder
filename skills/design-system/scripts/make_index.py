#!/usr/bin/env python3
"""Write project/design-system.json and print the publish file map.

Usage:
  python3 make_index.py <system-dir> --title "Fernway" --namespace Fernway \
      --uploads <dir>/build/uploads.json [--by "Name"] [--note "First version"] [--existing <read copy of the index>]

uploads.json maps each uploaded asset's path under project/ to what the upload
returned: {"assets/Icons/check.svg": {"id": "1a43caa8…", "size": 207}, …}
Use the size the upload REPORTED (the store may normalize SVGs); a bare id
string falls back to the local file size.
With --existing (a revision), every key of the current index is kept and only
title, namespace, libraries, assetGroups records and lastChange are updated.
Libraries: React 18, then every entry of build/libraries.json (the pre-built
scripts in project/components/lib/ that NavBar, Tooltip, Drawer and Table use).

Prints JSON with the same file list in both tool shapes:
  "file_path" + "files": {"project/x": "project/x", …}  for the Artifact tool's publish with root=<system-dir>
  "publish_files": [{"as": "project/x", "path": <abs>}, …, index last]  for publish_files Uploaded assets are left out
of "files" (they live in the asset store); generated files are never sent.
"""
import argparse
import datetime
import json
import mimetypes
import os
import re
import sys

GENERATED = {"tokens.css", "manifest.json"}
BINARY_ASSET = re.compile(r"\.(png|jpe?g|gif|webp|svg|mp4|webm|pdf)$", re.I)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--title", required=True)
    ap.add_argument("--namespace", required=True)
    ap.add_argument("--uploads", required=True)
    ap.add_argument("--by", default="Claude")
    ap.add_argument("--note", default="Created with the design-system skill")
    ap.add_argument("--existing")
    ap.add_argument("--replace-group", action="append", default=[],
                    help="with --existing: rebuild this asset group from uploads.json only (e.g. swapping the whole icon set). "
                         "Records dropped here leave their uploads in the store; never use it to remove a person's own assets unasked.")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    proj = os.path.join(root, "project")
    uploads = json.load(open(a.uploads))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # every binary under assets/ must have been uploaded
    missing = []
    for dirpath, _, files in os.walk(os.path.join(proj, "assets")):
        for fn in files:
            rel = os.path.relpath(os.path.join(dirpath, fn), proj).replace(os.sep, "/")
            if BINARY_ASSET.search(fn) and rel not in uploads:
                missing.append(rel)
    if missing:
        sys.exit("make_index: upload these first (asset: true), then add their ids to uploads.json:\n  " + "\n  ".join(missing))

    if a.existing:
        index = json.load(open(a.existing))
        if "createdOnFiles" not in index and "convertedFrom" not in index:
            sys.exit("make_index: the existing index has no createdOnFiles/convertedFrom marker; don't overwrite it")
    else:
        index = {"v": 3, "layout": "files", "createdOnFiles": {"v": 1, "at": now}, "sections": {}, "groups": [],
                 "assetGroups": {}, "blobs": {}, "docs": {"readme": "project/README.md", "sections": []}}
    for g in a.replace_group:
        if g in index.get("assetGroups", {}):
            dropped = sorted(index["assetGroups"][g].get("files", {}))
            index["assetGroups"][g]["files"], index["assetGroups"][g]["order"] = {}, []
            print(f"make_index: replacing group {g!r}: {len(dropped)} old records dropped from the index", file=sys.stderr)
    index["title"] = a.title
    index["namespace"] = a.namespace
    index["libraries"] = [{"name": "react", "version": "18"}, {"name": "react-dom", "version": "18"}]
    libs_path = os.path.join(root, "build", "libraries.json")
    if os.path.exists(libs_path):  # libraries under components/lib/, loaded in this order before bundle.js
        for lib in json.load(open(libs_path, encoding="utf-8")):
            if not os.path.exists(os.path.join(proj, lib["file"])):
                sys.exit(f"make_index: library file project/{lib['file']} is missing (re-run build.py setup)")
            index["libraries"].append({k: lib[k] for k in ("name", "version", "global", "file")})

    for rel, rec in sorted(uploads.items()):
        blob = rec["id"] if isinstance(rec, dict) else rec
        parts = rel.split("/")
        if len(parts) < 3 or parts[0] != "assets":
            sys.exit(f"make_index: {rel} is not under assets/<Group>/")
        group, name = parts[1], "/".join(parts[2:])
        key = re.sub(r"[^A-Za-z0-9_./-]", lambda m: "".join(f"~{b:02x}" for b in m.group(0).encode()), name)
        g = index["assetGroups"].setdefault(group, {"name": group, "tile": "s" if group == "Icons" else "l", "order": [], "files": {}})
        size = rec.get("size") if isinstance(rec, dict) and rec.get("size") else os.path.getsize(os.path.join(proj, rel))
        g["files"][key] = {"name": name, "blob": blob, "size": size, "type": mimetypes.guess_type(name)[0] or "application/octet-stream"}
        if name not in g["order"]:
            g["order"].append(name)
        if group not in index["groups"]:
            index["groups"].append(group)
    index["lastChange"] = {"by": a.by, "at": now, "via": "Claude Code · design-system skill", "note": a.note[:280]}

    index_path = os.path.join(proj, "design-system.json")
    with open(index_path, "w") as f:
        json.dump(index, f, indent=1)

    files = {}
    for dirpath, dirs, fns in os.walk(proj):
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for fn in fns:
            rel = os.path.relpath(os.path.join(dirpath, fn), proj).replace(os.sep, "/")
            if fn.startswith(".") or rel == "design-system.json" or rel in GENERATED or rel.startswith("api/") or rel in uploads:
                continue
            # the Artifact tool serves .ts/.tsx only with an explicit text type
            files["project/" + rel] = {"from": "project/" + rel, "contentType": "text/plain"} if re.search(r"\.tsx?$", fn) else "project/" + rel
    if len(files) + 1 > 255:
        print(f"make_index: {len(files) + 1} files: split into calls of ≤255, index in the LAST call", file=sys.stderr)
    root = os.path.abspath(os.path.dirname(proj))
    listing = [{"as": k, "path": os.path.join(root, k)} for k in sorted(files)]
    listing.append({"as": "project/design-system.json", "path": index_path})
    print(json.dumps({"file_path": index_path, "files": dict(sorted(files.items())), "publish_files": listing}, indent=1))


if __name__ == "__main__":
    if sys.platform == "win32" and not sys.flags.utf8_mode:  # Windows: read and write every file as UTF-8
        import subprocess
        sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv, env=dict(os.environ, PYTHONUTF8="1")))
    main()
