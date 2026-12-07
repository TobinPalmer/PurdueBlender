"""Post-revision bookkeeping for the Hovde Hall second pass (system Python; never opens Blender, never edits the asset).

python audit/hovde_hall/second_pass/tools/post_rev.py --rev r01 --chain-log <spec.json.log.json> [--chain-log <more>]
       [--close 1-17,20-23] [--sheets] [--status] [--allow-partial-views] [--expect-views 27]
1. Checks: every recorded step of every chain log is ok; the last log finished (an earlier log may have been killed
   while running); the ok steps include build_<rev>, inspect_bounds, fresh_open_check, sp_render and render_views;
   the 13 sp_render PNGs exist in <rev>/; <rev>/views/render_meta.json exists, its asset_sha256 equals the current
   asset hash and every listed view file exists; build_summary.json is for <rev>.
   --allow-partial-views: the last log may still be running, render_views need not be finished and render_meta.json
   may be missing (the jpgs newer than the asset are listed instead).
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


def jpg_ok(p, after):
    if not os.path.isfile(p) or os.path.getsize(p) < 2000 or os.path.getmtime(p) <= after:
        return False
    with open(p, "rb") as f:
        head = f.read(2)
        f.seek(-2, 2)
        return head == b"\xff\xd8" and f.read(2) == b"\xff\xd9"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", required=True)
    ap.add_argument("--chain-log", action="append", required=True)
    ap.add_argument("--close", default="")
    ap.add_argument("--sheets", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--allow-partial-views", action="store_true")
    ap.add_argument("--expect-views", type=int, default=0)
    o = ap.parse_args()
    rd = os.path.join(SP, o.rev)
    out = {"rev": o.rev, "problems": [], "steps": []}
    P = out["problems"]
    partial = o.allow_partial_views
    # 1. checks
    okset = set()
    for i, lp in enumerate(o.chain_log):
        log = rd_json(lp) if os.path.isfile(lp) else {}
        last = i == len(o.chain_log) - 1
        if not log:
            P.append("missing chain log %s" % lp)
            continue
        if last and not partial and (log.get("running") or not log.get("ok")):
            P.append("last chain log not finished ok: %s" % {k: log.get(k) for k in ("ok", "running")})
        for s in log.get("steps", []):
            out["steps"].append((os.path.basename(lp), s["name"], s["status"], s.get("seconds")))
            if s["status"] == "ok":
                okset.add(s["name"])
            else:
                P.append("step %s in %s: %s" % (s["name"], os.path.basename(lp), s["status"]))
    need = ["build_" + o.rev, "inspect_bounds", "fresh_open_check", "sp_render"] + ([] if partial else ["render_views"])
    P += ["no ok step %s in the chain logs" % n for n in need if n not in okset]
    h = sha256(ASSET)
    out["asset_sha256"] = h
    out["asset_mb"] = round(os.path.getsize(ASSET) / 1e6, 2)
    amt = os.path.getmtime(ASSET)
    miss = [n for n in SPV if not os.path.isfile(os.path.join(rd, n + ".png"))]
    if miss:
        P.append("missing sp_render PNGs: %s" % miss)
    old = [n for n in SPV if n not in miss and os.path.getmtime(os.path.join(rd, n + ".png")) <= amt]
    if old:
        P.append("sp_render PNGs older than the asset: %s" % old)
    out["sp_png_kb"] = {n: round(os.path.getsize(os.path.join(rd, n + ".png")) / 1e3) for n in SPV if n not in miss}
    vd = os.path.join(rd, "views")
    mp = os.path.join(vd, "render_meta.json")
    if os.path.isfile(mp):
        meta = rd_json(mp)
        out["views"] = len(meta["views"])
        if meta.get("asset_sha256") != h:
            P.append("render_meta asset_sha256 %s != asset %s" % (meta.get("asset_sha256"), h))
        vm = [v["name"] for v in meta["views"] if not jpg_ok(os.path.join(vd, v["file"]), amt)]
        if vm:
            P.append("missing, incomplete or stale view files: %s" % vm)
        if o.expect_views and len(meta["views"]) != o.expect_views and not partial:
            P.append("render_meta lists %d views, expected %d" % (len(meta["views"]), o.expect_views))
    elif partial:
        jp = sorted(f for f in os.listdir(vd) if f.endswith(".jpg")) if os.path.isdir(vd) else []
        out["views_without_meta"] = [f for f in jp if jpg_ok(os.path.join(vd, f), amt)]
    else:
        P.append("no views/render_meta.json")
    bs = rd_json(os.path.join(rd, "build_summary.json"))
    if bs.get("revision") != o.rev:
        P.append("build_summary revision %s" % bs.get("revision"))
    out["build"] = {k: bs.get(k) for k in ("object_count", "polygons", "materials", "unparented", "z_ok",
                                           "root_is_identity", "objects_without_material", "size_mb")}
    out["place"] = {k: v for k, v in bs.get("place", {}).items() if k.startswith(("seal", "chandelier"))}
    for name in ("inspection.json", "fresh_open_check.json", "inspect_bounds_%s.json" % o.rev, "render_settings.json"):
        p = os.path.join(rd, name)
        out.setdefault("files", {})[name] = os.path.isfile(p)
        if not os.path.isfile(p) and name != "render_settings.json":
            P.append("missing %s" % name)
    fo = os.path.join(rd, "fresh_open_check.json")
    if os.path.isfile(fo):
        fj = rd_json(fo)
        fsha = fj.get("sha256") or fj.get("asset_sha256")
        out["fresh_open_sha256"] = fsha
        if fsha and fsha != h:
            P.append("fresh_open_check sha %s != asset %s" % (fsha, h))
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
