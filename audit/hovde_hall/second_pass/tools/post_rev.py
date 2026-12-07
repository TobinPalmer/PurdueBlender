"""Post-revision bookkeeping for the Hovde Hall second pass (system Python; never opens Blender, never edits the asset).

python audit/hovde_hall/second_pass/tools/post_rev.py --rev r01 --chain-log <spec.json.log.json>
       [--close 1-17,20-23] [--sheets] [--status]
1. Checks: chain log finished with every step ok; the 13 sp_render PNGs exist in <rev>/; <rev>/views/render_meta.json
   exists, every listed view file exists and its asset_sha256 equals the current asset hash; build_summary.json
   is for <rev>.
2. Only if every check passes: copies the asset to cache/hovde_hall/assets/<rev>_<sha12>.blend (never overwrites
   a different file), fills PENDING_SHA / <rev>_PENDING12 in change_log.md, marks the --close checklist rows
   "fixed in <rev>", runs make_sheets.py (--sheets) and sets status.json to the revision (--status).
Prints a JSON summary; exits 1 if a check fails.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\hovde_hall"
SP = os.path.join(WC, "audit", "hovde_hall", "second_pass")
ASSET = os.path.join(WC, "modular", "buildings", "hovde_hall.blend")
SPV = ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "roof",
       "eye_south", "eye_north", "eye_east", "eye_west"]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rowset(spec):
    out = set()
    for part in filter(None, (spec or "").split(",")):
        a, _, b = part.partition("-")
        out.update(range(int(a), int(b or a) + 1))
    return out


def rd_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def wr_text(p, s):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", required=True)
    ap.add_argument("--chain-log", required=True)
    ap.add_argument("--close", default="")
    ap.add_argument("--sheets", action="store_true")
    ap.add_argument("--status", action="store_true")
    o = ap.parse_args()
    rd = os.path.join(SP, o.rev)
    out = {"rev": o.rev, "problems": []}
    P = out["problems"]
    # 1. checks
    log = rd_json(o.chain_log) if os.path.isfile(o.chain_log) else {}
    if not log or log.get("running") or not log.get("ok"):
        P.append("chain log not finished ok: %s" % {k: log.get(k) for k in ("ok", "running")})
    out["steps"] = [(s["name"], s["status"], s.get("seconds")) for s in log.get("steps", [])]
    P += ["step %s: %s" % (s["name"], s["status"]) for s in log.get("steps", []) if s["status"] != "ok"]
    h = sha256(ASSET)
    out["asset_sha256"] = h
    out["asset_mb"] = round(os.path.getsize(ASSET) / 1e6, 2)
    miss = [n for n in SPV if not os.path.isfile(os.path.join(rd, n + ".png"))]
    if miss:
        P.append("missing sp_render PNGs: %s" % miss)
    out["sp_png_kb"] = {n: round(os.path.getsize(os.path.join(rd, n + ".png")) / 1e3) for n in SPV if n not in miss}
    mp = os.path.join(rd, "views", "render_meta.json")
    if os.path.isfile(mp):
        meta = rd_json(mp)
        out["views"] = len(meta["views"])
        if meta.get("asset_sha256") != h:
            P.append("render_meta asset_sha256 %s != asset %s" % (meta.get("asset_sha256"), h))
        vm = [v["name"] for v in meta["views"] if not os.path.isfile(os.path.join(rd, "views", v["file"]))]
        if vm:
            P.append("missing view files: %s" % vm)
    else:
        P.append("no views/render_meta.json")
    bs = rd_json(os.path.join(rd, "build_summary.json"))
    if bs.get("revision") != o.rev:
        P.append("build_summary revision %s" % bs.get("revision"))
    out["build"] = {k: bs.get(k) for k in ("object_count", "polygons", "materials", "unparented", "z_ok",
                                           "root_is_identity", "objects_without_material", "size_mb")}
    out["place"] = {k: v for k, v in bs.get("place", {}).items() if k.startswith(("seal", "chandelier"))}
    for name in ("inspection.json", "render_settings.json", "fresh_open_check.json", "inspect_bounds_%s.json" % o.rev):
        p = os.path.join(rd, name)
        out.setdefault("files", {})[name] = os.path.isfile(p)
        if not os.path.isfile(p):
            P.append("missing %s" % name)
    if P:
        print(json.dumps(out, indent=1))
        sys.exit(1)
    # 2. bookkeeping
    dst = os.path.join(CACHE, "assets", "%s_%s.blend" % (o.rev, h[:12]))
    if not os.path.isfile(dst):
        shutil.copy2(ASSET, dst)
    if sha256(dst) != h:
        print(json.dumps(out, indent=1))
        sys.exit("cache copy differs: " + dst)
    out["cache_copy"] = dst
    cl = os.path.join(SP, "change_log.md")
    s = open(cl, encoding="utf-8").read()
    s2 = s.replace("PENDING_SHA", h).replace("%s_PENDING12" % o.rev, "%s_%s" % (o.rev, h[:12]))
    if s2 != s:
        wr_text(cl, s2)
    out["change_log_filled"] = s2 != s
    rows = rowset(o.close)
    if rows:
        dc = os.path.join(SP, "discrepancy_checklist.md")
        lines = open(dc, encoding="utf-8").read().split("\n")
        n = 0
        for i, ln in enumerate(lines):
            m = re.match(r"\| (\d+) \|", ln)
            if m and int(m.group(1)) in rows and ln.rstrip().endswith("| open |"):
                lines[i] = ln.rstrip()[:-len("| open |")] + "| fixed in %s |" % o.rev
                n += 1
        wr_text(dc, "\n".join(lines))
        out["checklist_closed"] = n
    if o.sheets:
        r = subprocess.run([sys.executable, os.path.join(SP, "tools", "make_sheets.py"), "--rev", o.rev],
                           capture_output=True, text=True)
        out["sheets"] = (r.stdout + r.stderr).strip().splitlines()[-40:]
    if o.status:
        sp = os.path.join(SP, "status.json")
        st = rd_json(sp)
        st.update(phase="in_review", current_revision=o.rev, current_asset_sha256=h,
                  updated_at=datetime.datetime.now(datetime.timezone.utc).astimezone().isoformat(timespec="seconds"))
        with open(sp, "w", encoding="utf-8", newline="\n") as f:
            json.dump(st, f, indent=2)
            f.write("\n")
        out["status"] = {k: st.get(k) for k in ("phase", "current_revision", "current_asset_sha256")}
    print(json.dumps(out, indent=1))


main()
