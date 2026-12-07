# Produce a review revision folder for math_sciences from the SAVED asset (never saves it).
# Blender only via run_blender.py (Cycles CPU, absolute paths). Steps: exact cache copy, builder snapshot, build report,
# fresh-open check, official 13-view set (sp_render.py), close-ups + matched views (closeups.py), contact sheets,
# before/after sheets vs the previous revision, captioned matched-view renders (repo) + photo|render sheets (cache only),
# render_meta.json.
# Usage: python audit/math_sciences/second_pass/tools/make_revision.py rNN [--prev baseline_next30] [--res 1100]
#        [--samples 24] [--skip-render] [--skip-closeups] [--build] [--coplanar ABS.json] [--cutaways]
# --build: the builder runs first in the same Blender process (required step; the run aborts if it fails) and saves
# the asset; the SHA, cache copy, builder snapshot and build report are taken AFTER the run.
import subprocess, sys, os, json, shutil, hashlib, argparse, glob, datetime, math

from PIL import Image, ImageDraw

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\math_sciences"
SP = os.path.join(WC, "audit", "math_sciences", "second_pass")
A = os.path.join(WC, "modular", "buildings", "math_sciences.blend")
RB = [sys.executable, "audit/second_pass_rossen_next30/tools/run_blender.py", "--building", "math_sciences", "--"]
VIEWS = ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "roof",
         "eye_south", "eye_north", "eye_east", "eye_west"]
SRC = os.path.join(WC, "research", "second_pass", "buildings", "math_sciences", "sources")
MATCHED = {
    "match_823_se": ("HIST823", "Purdue eArchives pbuildings item 823 (undated B&W photograph, south-east)",
                     "https://earchives.lib.purdue.edu/digital/collection/pbuildings/id/823/",
                     os.path.join(SRC, "archive", "math_sciences_archive_823.jpg")),
    "match_824_w": ("HIST824", "Purdue eArchives pbuildings item 824 (design illustration, west long face)",
                    "https://earchives.lib.purdue.edu/digital/collection/pbuildings/id/824/",
                    os.path.join(SRC, "archive", "math_sciences_archive_824.jpg")),
    "match_stats_sw": ("STATS", "Purdue Statistics department photo (colour, modern, south-west)",
                       "https://www.stat.purdue.edu/external_relations/statcom/getting_started.html",
                       os.path.join(SRC, "purdue_statistics_math_building.jpg")),
    "match_events_e": ("PURDUE_EVENTS_EAST", "Purdue Events venue page photo (colour, modern, east facade)",
                       "https://events.purdue.edu/mathematical_sciences_building",
                       os.path.join(SP, "sources", "purdue_events_math_east_facade.jpg")),
    "match_flickr_wnw": ("FLICKR_4062109632", "Flickr photo 4062109632 by ataindy (colour, west-north-west; all rights "
                         "reserved, cache only)", "https://www.flickr.com/photos/ataindy/4062109632/",
                         os.path.join(C, "refs", "flickr_4062109632_orig.jpg"), (0, 260, 2384, 1740)),
}

ap = argparse.ArgumentParser()
ap.add_argument("tag")
ap.add_argument("--prev", default="baseline_next30")
ap.add_argument("--res", type=int, default=1100)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--skip-render", action="store_true")
ap.add_argument("--skip-closeups", action="store_true")
ap.add_argument("--no-multi", action="store_true", help="one run_blender call per step (old behaviour)")
ap.add_argument("--coplanar", default="", help="ABS json path: also run coplanar_audit.py (min area 0.002)")
ap.add_argument("--cutaways", action="store_true", help="also render the interior-status cutaways into <tag>/cutaways/")
ap.add_argument("--build", action="store_true", help="run the builder first (required step) in the same Blender job")
a = ap.parse_args()
os.chdir(WC)
T0 = datetime.datetime.now(datetime.timezone.utc)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(args, log, rb=None):
    lp = os.path.join(C, log)
    with open(lp, "w", encoding="utf-8", errors="replace") as f:
        r = subprocess.run((rb or RB) + args, stdout=f, stderr=subprocess.STDOUT)
    txt = open(lp, encoding="utf-8", errors="replace").read()
    errs = [l for l in txt.splitlines() if ("Error" in l or "Traceback" in l) and "CUEW" not in l][:10]
    print("RUN", log, "rc", r.returncode, "errors", errs)
    return r.returncode, txt


def contact(out, W, cols, files, labels=None):
    cw = W // cols
    ims = []
    for f in files:
        im = Image.open(f).convert("RGB")
        ims.append(im.resize((cw, max(1, int(im.height * cw / im.width))), Image.LANCZOS))
    rows = math.ceil(len(ims) / cols)
    rh = [max(im.height for im in ims[r * cols:(r + 1) * cols]) + 16 for r in range(rows)]
    sheet = Image.new("RGB", (cw * cols, sum(rh)), "white")
    dr = ImageDraw.Draw(sheet)
    y = 0
    for r in range(rows):
        for c in range(cols):
            i = r * cols + c
            if i >= len(ims):
                break
            sheet.paste(ims[i], (c * cw, y + 16))
            lab = labels[i] if labels else os.path.basename(files[i])
            dr.text((c * cw + 4, y + 2), lab[:110], fill="black")
        y += rh[r]
    sheet.save(out, quality=88)
    return sheet.size


def caption(img_path, out, lines, width=1600):
    im = Image.open(img_path).convert("RGB")
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    hh = 16 * len(lines) + 10
    sheet = Image.new("RGB", (width, im.height + hh), "white")
    dr = ImageDraw.Draw(sheet)
    for i, l in enumerate(lines):
        dr.text((6, 5 + 16 * i), l[:230], fill="black")
    sheet.paste(im, (0, hh))
    sheet.save(out, quality=88)


out = os.path.join(SP, a.tag)
os.makedirs(out, exist_ok=True)
BSRC = sorted(glob.glob(os.path.join(WC, "modular", "buildings", "build_math_sciences*.py")))
bsha0 = {os.path.basename(f): sha(f) for f in BSRC}
print("ASSET_BEFORE_RUN", sha(A), "build", a.build)

# 3-5. fresh-open check, official 13-view set (sp_render.py), close-ups + matched views (closeups.py) and the optional
# coplanar audit: ONE Blender process via multi_run.py (one run_blender slot; fresh-open runs first on the file as
# Blender opened it, later steps reopen the saved asset). --no-multi restores one run_blender call per step.
fo = os.path.join(out, "fresh_open_%s.json" % a.tag)
cuc = os.path.join(C, "view", a.tag + "_full_cu")
cur = os.path.join(out, "closeups")
steps = []
if a.build:  # required: multi_run aborts if the builder fails; it rebuilds from the r00 base and saves A
    steps.append(("build", os.path.join(WC, "modular", "buildings", "build_math_sciences_second_pass.py"), [], False, True))
steps.append(("fresh_open", os.path.join(WC, "audit", "second_pass_rossen_next30", "tools", "fresh_open_check.py"),
              ["Asset_math_sciences", "Building_math_sciences", "AssetRoot_math_sciences", fo], a.build, False))
if not a.skip_render:
    steps.append(("sp_render", os.path.join(WC, "scripts", "second_pass", "sp_render.py"),
                  [A, out, "--res", str(a.res), "--samples", str(a.samples), "--collection", "Asset_math_sciences"],
                  True, False))
if not a.skip_closeups:
    steps.append(("closeups", os.path.join(SP, "tools", "closeups.py"), [A, cuc, str(a.res), str(a.samples)], True, False))
if a.coplanar:
    steps.append(("coplanar", os.path.join(SP, "tools", "coplanar_audit.py"), ["0.002", a.coplanar], True, False))
if a.cutaways:  # last: cutaways.py re-opens the file per cut and deletes faces in memory (never saved)
    steps.append(("cutaways", os.path.join(SP, "tools", "cutaways.py"), [A, os.path.join(out, "cutaways"), "1400", "16"],
                  True, False))
build_ok = not a.build
if a.no_multi:
    for nm, scr, argv, _, req in steps:
        rc, txt = run([A, "--python", scr, "--"] + argv, "%s_%s.log" % (nm, a.tag))
        if nm == "build":
            build_ok = rc == 0 and "MATH_SP_BUILD_OK" in txt
        if req and not build_ok:
            print("MULTI_ABORT", nm)
            break
else:
    spec = os.path.join(C, "multi_%s.json" % a.tag)
    json.dump({"asset": A, "steps": [{"name": n, "script": s, "argv": v, "reopen": r, "required": q}
                                     for n, s, v, r, q in steps]}, open(spec, "w", encoding="utf-8"), indent=1)
    blog = os.path.join(C, "multi_%s_blender.log" % a.tag)
    rbl = RB[:-1] + ["--timeout", "12000", "--log", blog, "--"]
    rc, _ = run([A, "--python", os.path.join(SP, "tools", "multi_run.py"), "--", spec], "multi_%s.log" % a.tag, rbl)
    full = open(blog, encoding="utf-8", errors="replace").read().splitlines() if os.path.exists(blog) else []
    print("\n".join(l for l in full if l.startswith("MULTI_") or l.startswith("MATH_SP_BUILD_OK")))
    print("MULTI_ERRORS", [l for l in full if ("Error" in l or "Traceback" in l) and "CUEW" not in l][:12])
    if a.build:
        build_ok = (any(l.startswith("MULTI_STEP build OK") for l in full) and
                    any(l.startswith("MATH_SP_BUILD_OK") for l in full))
if not build_ok:
    print("MAKE_REV_ABORT build failed; nothing produced from a new asset")
    sys.exit(2)
try:
    d = json.load(open(fo, encoding="utf-8"))
    print("FRESH", json.dumps(d)[:900])
except Exception as e:
    print("FRESH FAILED", e)

# asset SHA AFTER the run (the build step replaced the asset), exact cache copy, builder snapshot, build report
sha_a = sha(A)
size_a = os.path.getsize(A)
print("ASSET", sha_a, size_a)
cp = os.path.join(C, "assets", "%s_%s.blend" % (a.tag, sha_a[:12]))
if not os.path.exists(cp):
    shutil.copy2(A, cp)
print("CACHE_COPY", cp, "match", sha(cp) == sha_a)
bs = os.path.join(out, "builder_src")
os.makedirs(bs, exist_ok=True)
for f in BSRC:
    shutil.copy2(f, os.path.join(bs, os.path.basename(f)))
chg = [os.path.basename(f) for f in BSRC if sha(f) != bsha0[os.path.basename(f)]]
print("BUILDER_SNAPSHOT", len(BSRC), "files;", ("CHANGED_DURING_RUN %s" % chg) if chg else "unchanged during run")
br = {}
try:
    br = json.load(open(os.path.join(SP, "build_report.json"), encoding="utf-8"))
    shutil.copy2(os.path.join(SP, "build_report.json"), os.path.join(out, "build_report.json"))
except Exception as e:
    print("BUILD_REPORT FAILED", e)
print("BUILD_REPORT sha", br.get("sha256"), "objects", br.get("object_count_collection", br.get("object_count")),
      "within", br.get("within_manifest_bounds"), "match_asset", br.get("sha256") == sha_a)

# 4. official 13-view set (rendered in the run above)
vp = [os.path.join(out, v + ".png") for v in VIEWS]
fresh_views = [v for v, p in zip(VIEWS, vp) if os.path.exists(p) and
               datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc) >= T0]
print("VIEWS rendered this run", len(fresh_views), "of", len(VIEWS), "present", sum(os.path.exists(p) for p in vp))

# 5. close-ups + matched views (PNG in cache, JPEG in the repo)
os.makedirs(cur, exist_ok=True)
cpngs = sorted(glob.glob(os.path.join(cuc, "*.png")))
for p in cpngs:
    Image.open(p).convert("RGB").save(os.path.join(cur, os.path.basename(p)[:-4] + ".jpg"), quality=90)
if os.path.exists(os.path.join(cuc, "closeups_meta.json")):
    shutil.copy2(os.path.join(cuc, "closeups_meta.json"), os.path.join(cur, "closeups_meta.json"))
print("CLOSEUPS", len(cpngs))

# 6. contact sheets
if all(os.path.exists(p) for p in vp):
    print("CONTACT views", contact(os.path.join(out, "%s_contact.jpg" % a.tag), 1600, 4, vp))
cj = sorted(glob.glob(os.path.join(cur, "*.jpg")))
cj = [p for p in cj if not os.path.basename(p).startswith("_")]
if cj:
    print("CONTACT closeups", contact(os.path.join(out, "%s_closeups_contact.jpg" % a.tag), 1600, 3, cj))

# 7. before/after sheets vs previous revision (prev | this), 2 columns
pd = os.path.join(SP, a.prev)
groups = [VIEWS[0:4], VIEWS[4:8], VIEWS[8:11], VIEWS[11:13]]
for gi, g in enumerate(groups):
    files, labels = [], []
    for v in g:
        pp, cp_ = os.path.join(pd, v + ".png"), os.path.join(out, v + ".png")
        if os.path.exists(pp) and os.path.exists(cp_):
            files += [pp, cp_]
            labels += ["BEFORE %s / %s" % (a.prev, v), "AFTER %s %s / %s" % (a.tag, sha_a[:12], v)]
    if files:
        print("BEFORE_AFTER", gi + 1, contact(os.path.join(out, "before_after_%d.jpg" % (gi + 1)), 1600, 2, files, labels))

# 8. matched comparisons: captioned renders in the repo, photo|render sheets in the cache only
cmp_r = os.path.join(out, "comparisons")
cmp_c = os.path.join(C, "compare")
os.makedirs(cmp_r, exist_ok=True)
os.makedirs(cmp_c, exist_ok=True)
vlog = {}
try:
    vlog = json.load(open(os.path.join(SP, "viewpoint_log.json"), encoding="utf-8"))
except Exception:
    pass
cmeta = {}
try:
    cmeta = json.load(open(os.path.join(cuc, "closeups_meta.json"), encoding="utf-8")).get("cameras", {})
except Exception:
    pass
for v, mspec in MATCHED.items():
    sid, title, url, photo = mspec[:4]
    crop = mspec[4] if len(mspec) > 4 else None
    rp = os.path.join(cuc, v + ".png")
    if not os.path.exists(rp):
        continue
    cam = cmeta.get(v, {})
    caption(rp, os.path.join(cmp_r, "%s_%s.jpg" % (v, a.tag)),
            ["Matched view %s for source %s: %s" % (v, sid, title),
             "Source: %s (see reference_index.json; photo not redistributed in this folder)" % url,
             "Render %s, asset sha256 %s; camera loc %s target %s lens %s mm (approximate match; viewpoint_log.json)" %
             (a.tag, sha_a[:16], cam.get("loc"), cam.get("target"), cam.get("lens")),
             "Photo|render side-by-side kept in the cache only: %s" % os.path.join(cmp_c, "%s_%s_photo_vs_render.jpg" % (a.tag, v))])
    if os.path.exists(photo):
        ph = Image.open(photo).convert("RGB")
        if crop:
            ph = ph.crop(crop)
        rd = Image.open(rp).convert("RGB")
        H = 760
        ph = ph.resize((max(1, int(ph.width * H / ph.height)), H), Image.LANCZOS)
        rd = rd.resize((max(1, int(rd.width * H / rd.height)), H), Image.LANCZOS)
        sh = Image.new("RGB", (ph.width + rd.width + 10, H + 20), "white")
        sh.paste(ph, (0, 20))
        sh.paste(rd, (ph.width + 10, 20))
        dr = ImageDraw.Draw(sh)
        dr.text((4, 3), "%s (reference, cache only)" % sid, fill="black")
        dr.text((ph.width + 14, 3), "%s %s render" % (v, a.tag), fill="black")
        sh.save(os.path.join(cmp_c, "%s_%s_photo_vs_render.jpg" % (a.tag, v)), quality=88)
print("COMPARISONS", sorted(os.listdir(cmp_r)))

# 9. render_meta.json
rs = {}
try:
    rs = json.load(open(os.path.join(out, "render_settings.json"), encoding="utf-8"))
except Exception:
    pass
meta = {"revision": a.tag, "asset": "modular/buildings/math_sciences.blend", "asset_sha256": sha_a, "asset_bytes": size_a,
        "cache_copy": cp, "generated_utc": T0.isoformat(timespec="seconds"),
        "official_set": {"script": "scripts/second_pass/sp_render.py", "views": VIEWS, "res": a.res, "samples": a.samples,
                         "engine": rs.get("engine"), "world": rs.get("world"), "res_y": rs.get("res_y"),
                         "rendered_this_run": fresh_views, "cameras": rs.get("cameras")},
        "closeups": {"script": "audit/math_sciences/second_pass/tools/closeups.py (sp_render.setup_scene lighting)",
                     "res": a.res, "samples": a.samples, "cameras": cmeta, "repo_folder": "closeups/ (JPEG q90)"},
        "matched_views": {v: {"source_id": s[0], "source_url": s[2]} for v, s in MATCHED.items()},
        "before_after": {"previous": a.prev, "sheets": ["before_after_%d.jpg" % (i + 1) for i in range(len(groups))]},
        "builder_snapshot": "builder_src/", "fresh_open": os.path.basename(fo), "build_report": "build_report.json"}
json.dump(meta, open(os.path.join(out, "render_meta.json"), "w", encoding="utf-8"), indent=1)
print("MAKE_REV_OK", a.tag, sha_a, "views", len(fresh_views), "closeups", len(cpngs))
