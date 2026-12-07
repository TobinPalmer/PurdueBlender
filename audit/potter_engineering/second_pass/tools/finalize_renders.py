"""potter_engineering second pass: turn one revision's cache PNG render set into the committed review set.
Plain Python + PIL (no Blender).

usage: python finalize_renders.py rNN [--baseline baseline_next30] [--quality 90]

reads  cache/potter_engineering/renders/<rev>/{official,grade,details}/  (written by plans/final_renders.json)
writes audit/potter_engineering/second_pass/<rev>/
    <view>.jpg                 13 official sp_render.py views (+ render_settings.json, inspection.json)
    grade/<view>.jpg           sp_render_grade.py copy: ground plane and framing at real grade (item 17)
    details/<name>.jpg         interiors, glazing/entrance close-ups, matched cameras, plan cuts, sections (+ render_meta.json)
    comparisons/cmp_<id>.jpg   reference photo | matched render;  cmp_plan_<level>.jpg  registered 2016 plan | plan cut
    before_after/ba_<view>.jpg previous set (baseline or earlier revision) | this revision, official views
    contact_*.jpg              contact sheets, 1600 px wide
    render_meta.json           index: asset SHA-256, settings, cameras, file list
"""
import argparse
import glob
import hashlib
import json
import os
import shutil

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
CACHE = os.path.join(os.path.dirname(WC), "cache", "potter_engineering")
SP = os.path.join(WC, "audit", "potter_engineering", "second_pass")
ASSET = os.path.join(WC, "modular", "buildings", "potter_engineering.blend")
SRC = "audit/potter_engineering/second_pass/sources/"
PLAN_PAIRS = [  # (label, registered 2016 plan image, plan-cut render name)
    ("first", SRC + "plan2016_first_registered_local.jpg", "plan_F1_cut_2p0"),
    ("second", SRC + "plan2016_second_registered_local.jpg", "plan_F2_cut_6p3"),
    ("third", SRC + "plan2016_third_registered_local.jpg", "plan_F3_cut_10p6"),
]
OFFICIAL = ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "roof",
            "eye_south", "eye_north", "eye_east", "eye_west"]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def to_jpg(png, jpg, q, long_edge=2048):
    im = Image.open(png).convert("RGB")
    if max(im.size) > long_edge:
        s = long_edge / max(im.size)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    os.makedirs(os.path.dirname(jpg), exist_ok=True)
    im.save(jpg, quality=q)
    return os.path.relpath(jpg, WC).replace("\\", "/")


def pair(left, right, out, labels, q, h=720, max_w=2048):
    a = Image.open(left).convert("RGB")
    b = Image.open(right).convert("RGB")
    a = a.resize((max(1, round(a.width * h / a.height)), h), Image.LANCZOS)
    b = b.resize((max(1, round(b.width * h / b.height)), h), Image.LANCZOS)
    w = a.width + b.width + 8
    im = Image.new("RGB", (w, h + 26), (255, 255, 255))
    im.paste(a, (0, 26))
    im.paste(b, (a.width + 8, 26))
    d = ImageDraw.Draw(im)
    d.text((4, 6), labels[0], fill=(0, 0, 0))
    d.text((a.width + 12, 6), labels[1], fill=(0, 0, 0))
    if w > max_w:
        im = im.resize((max_w, round(im.height * max_w / w)), Image.LANCZOS)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, quality=q)
    return os.path.relpath(out, WC).replace("\\", "/")


def sheet(paths, out, cols, q=88, width=1600):
    if not paths:
        return None
    tw = width // cols
    tiles = []
    for p in paths:
        im = Image.open(p).convert("RGB")
        tiles.append((os.path.splitext(os.path.basename(p))[0],
                      im.resize((tw, max(1, round(im.height * tw / im.width))), Image.LANCZOS)))
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    hs = [max(t[1].height for t in r) + 18 for r in rows]
    sh = Image.new("RGB", (tw * cols, sum(hs)), (255, 255, 255))
    d = ImageDraw.Draw(sh)
    y = 0
    for r, hh in zip(rows, hs):
        for j, (name, im) in enumerate(r):
            sh.paste(im, (j * tw, y + 18))
            d.text((j * tw + 4, y + 3), name, fill=(0, 0, 0))
        y += hh
    sh.save(out, quality=q)
    return os.path.relpath(out, WC).replace("\\", "/")


def load(p):
    try:
        with open(p, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rev")
    ap.add_argument("--baseline", default="baseline_next30")
    ap.add_argument("--quality", type=int, default=90)
    a = ap.parse_args()
    q = a.quality
    src = os.path.join(CACHE, "renders", a.rev)
    dst = os.path.join(SP, a.rev)
    digest = sha256(ASSET)
    files = {"official": [], "grade": [], "details": [], "comparisons": [], "before_after": [], "contact": []}
    warn = []
    # official + grade
    for grp, sub in (("official", ""), ("grade", "grade")):
        if grp == "grade" and not os.path.isdir(os.path.join(src, grp)):
            continue  # r02+: no grade set (asset min z = grade, so the official ground is already at grade)
        os.makedirs(os.path.join(dst, sub), exist_ok=True)
        for v in OFFICIAL:
            p = os.path.join(src, grp, v + ".png")
            if os.path.exists(p):
                files[grp].append(to_jpg(p, os.path.join(dst, sub, v + ".jpg"), q))
            else:
                warn.append(f"missing {grp}/{v}.png")
        for js in ("render_settings.json", "inspection.json"):
            p = os.path.join(src, grp, js)
            if os.path.exists(p):
                shutil.copyfile(p, os.path.join(dst, sub, js))
        insp = load(os.path.join(src, grp, "inspection.json")) or {}
        if insp.get("asset_sha256") and insp["asset_sha256"] != digest:
            warn.append(f"{grp} inspection SHA {insp['asset_sha256'][:12]} != asset {digest[:12]}")
    # details
    dmeta = load(os.path.join(src, "details", "render_meta.json")) or {"views": {}}
    for p in sorted(glob.glob(os.path.join(src, "details", "*.png"))):
        files["details"].append(to_jpg(p, os.path.join(dst, "details", os.path.basename(p)[:-4] + ".jpg"), q))
    if dmeta.get("views"):
        with open(os.path.join(dst, "details", "render_meta.json"), "w", encoding="utf-8") as fh:
            json.dump(dmeta, fh, indent=1)
    # comparisons: reference | matched render
    refs = {r["id"]: r for r in (load(os.path.join(SP, "reference_index.json")) or {}).get("references", [])}
    for p in sorted(glob.glob(os.path.join(src, "details", "match_*.png"))):
        vid = os.path.basename(p)[6:-4]
        r = refs.get(vid) or {}
        lp = r.get("local_path")
        if isinstance(lp, str) and os.path.exists(os.path.join(WC, lp)):
            lab = f"reference {vid} ({r.get('provider', '?')}, {r.get('capture_date') or r.get('retrieved') or 'date ?'})"
            files["comparisons"].append(pair(os.path.join(WC, lp), p, os.path.join(dst, "comparisons", f"cmp_{vid}.jpg"),
                                             (lab, f"{a.rev} matched camera (approximate registration)"), q))
        else:
            warn.append(f"no reference image for {vid}")
    for lvl, ref, ren in PLAN_PAIRS:
        rp, pp = os.path.join(WC, ref), os.path.join(src, "details", ren + ".png")
        if os.path.exists(rp) and os.path.exists(pp):
            files["comparisons"].append(pair(rp, pp, os.path.join(dst, "comparisons", f"cmp_plan_{lvl}.jpg"),
                                             (f"2016 floor plan, {lvl} (registered to local frame)",
                                              f"{a.rev} plan cut {ren}"), q, h=900))
    # before / after
    base = os.path.join(SP, a.baseline)
    for v in OFFICIAL:
        b, n = os.path.join(base, v + ".jpg"), os.path.join(dst, v + ".jpg")
        if os.path.exists(b) and os.path.exists(n):
            files["before_after"].append(pair(b, n, os.path.join(dst, "before_after", f"ba_{v}.jpg"),
                                              (f"before: {a.baseline} {v}", f"after: {a.rev} {v} (sha {digest[:12]})"),
                                              q, h=682))
    # contact sheets
    ab = lambda rel: [os.path.join(WC, x) for x in rel]
    for name, lst, cols in (("official", files["official"], 3), ("grade", files["grade"], 3),
                            ("details", files["details"], 4), ("comparisons", files["comparisons"], 2),
                            ("before_after", files["before_after"], 2)):
        r = sheet(ab(lst), os.path.join(dst, f"contact_{name}.jpg"), cols)
        if r:
            files["contact"].append(r)
    meta = {
        "building_id": "potter_engineering", "revision": a.rev,
        "asset_path": "modular/buildings/potter_engineering.blend", "asset_sha256": digest,
        "official": load(os.path.join(src, "official", "render_settings.json")),
        "grade": load(os.path.join(src, "grade", "render_settings.json")),
        "details": {k: v for k, v in dmeta.items() if k != "views"},
        "details_views": dmeta.get("views", {}),
        "jpeg_quality": q, "source_pngs": f"cache/potter_engineering/renders/{a.rev}/ (not committed)",
        "notes": [
            "official views: scripts/second_pass/sp_render.py unchanged (ground plane at asset min z - 0.02; from r02 the asset has nothing below grade z 0, brief 1.5)",
            "grade/ (r01 only): tools/sp_render_grade.py, identical cameras/lights except ground plane and framing at real grade z=0",
            "details: tools/render_details.py; interiors use exposure +2.0 (dark interiors under the sp_render daylight rig); cutaways/plans/sections remove geometry in memory only",
            "matched cameras use viewpoint_log.json registrations (estimates); comparisons are for proportion/feature checks, not pixel overlays",
        ],
        "warnings": warn, "files": files,
    }
    with open(os.path.join(dst, "render_meta.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1)
    print("finalize_renders:", a.rev, digest[:12], {k: len(v) for k, v in files.items()})
    for w in warn:
        print("WARN", w)


if __name__ == "__main__":
    main()
