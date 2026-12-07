# Package a revision of american_railway_building: per-revision builder copy, official 13-view set (sp_render),
# matched renders (cache/dev/<rev>_final), comparison JPEGs in <rev>/comparisons/, render_meta.json.
#   python package_rev.py rNN [--skip-official] [--skip-matched] [--prev baseline_next30]
import subprocess, sys, os, glob, json, shutil, hashlib, datetime
from PIL import Image, ImageDraw

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building"
SP = os.path.join(WC, "audit", "american_railway_building", "second_pass")
T = os.path.join(SP, "tools")
ASSET = os.path.join(WC, "modular", "buildings", "american_railway_building.blend")
BUILDER = os.path.join(WC, "modular", "buildings", "second_pass", "build_american_railway_building_second_pass.py")
RB = [sys.executable, os.path.join(WC, "audit", "second_pass_rossen_next30", "tools", "run_blender.py"),
      "--building", "american_railway_building", "--"]
args = sys.argv[1:]
rev = args[0]
prev = args[args.index("--prev") + 1] if "--prev" in args else "baseline_next30"
RD = os.path.join(SP, rev)
CMP = os.path.join(RD, "comparisons")
DEV = os.path.join(C, "dev", rev + "_final")
for d in (RD, CMP, DEV):
    os.makedirs(d, exist_ok=True)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def run(cmd, tail=3):
    p = subprocess.run(cmd, cwd=WC, capture_output=True, text=True)
    out = (p.stdout or "") + (p.stderr or "")
    short = " ".join(os.path.basename(c) if (os.sep in c and len(c) > 60) else c for c in cmd)
    print("$", short[:200])
    print("\n".join(out.strip().splitlines()[-tail:]))
    print("exit", p.returncode, flush=True)
    return p.returncode


sha = sha256(ASSET)
print("ASSET", sha)
bcopy = BUILDER.replace("_second_pass.py", "_second_pass_%s.py" % rev)
shutil.copy2(BUILDER, bcopy)
print("builder copy", os.path.basename(bcopy))

if "--skip-official" not in args:
    run(RB + ["--python", os.path.join(WC, "scripts", "second_pass", "sp_render.py"), "--", ASSET, RD,
              "--collection", "Asset_american_railway_building"])
pngs = sorted(glob.glob(os.path.join(RD, "*.png")))
print("official PNGs", len(pngs), "max MB", round(max([os.path.getsize(p) for p in pngs] or [0]) / 1e6, 2))

rm = os.path.join(T, "render_matched.py")
s03json = os.path.join(SP, "research_s03_fit.json")
if "--skip-matched" not in args:
    run(RB + [ASSET, "--python", rm, "--", DEV, "--views", "s03_emergency", "--scale", "1.0", "--samples", "24", "--s03", s03json])
    shutil.copy2(os.path.join(DEV, "matched_render_meta.json"), os.path.join(DEV, "matched_render_meta_s03.json"))
    run(RB + [ASSET, "--python", rm, "--", DEV, "--views", "all", "--scale", "0.6", "--samples", "24"])

py = sys.executable
SRC = os.path.join(C, "sources")
s03ref = os.path.join(SRC, "emerg_Rail-Building-1.jpg")
spref = (glob.glob(os.path.join(SRC, "spoint_02_*.jpg")) or [""])[0]
studyref = (glob.glob(os.path.join(SRC, "study_idx104_img1*")) or [os.path.join(WC, "audit", "american_railway", "study_page104_architecture_narrative.jpg")])[0]
png = lambda v: os.path.join(DEV, v + ".png")
cs, cc = os.path.join(T, "compare_sheets.py"), os.path.join(T, "crop_compare.py")
CLOSE = ["close_sw_entrance", "close_sw_tablet", "close_se_arches", "close_se_door", "close_cornice_corner",
         "close_glazing_nw", "close_glazing_se_ground", "close_ne_yard"]
jobs = [
    [py, cs, "pair", os.path.join(CMP, "s03_pair.jpg"), s03ref, png("s03_emergency"), "S03 Purdue Emergency Preparedness photo (current) | fitted-camera render", "--overlay"],
    [py, cc, s03ref, png("s03_emergency"), os.path.join(CMP, "s03_crop_upper_sw.jpg"), "240,20,820,520", "1.0", "S03 upper SW face"],
    [py, cc, s03ref, png("s03_emergency"), os.path.join(CMP, "s03_crop_sw_entrance.jpg"), "290,520,630,900", "1.3", "S03 SW entrance"],
    [py, cc, s03ref, png("s03_emergency"), os.path.join(CMP, "s03_crop_corner_se.jpg"), "760,60,1396,760", "0.9", "S03 corner C and SE face"],
    [py, cs, "pair", os.path.join(CMP, "spoint02_pair.jpg"), spref, png("spoint02_fit"), "S05 Structurepoint spoint_02 (2017) | fitted-camera render", "--overlay"],
    [py, cs, "pair", os.path.join(CMP, "study2015_pair.jpg"), studyref, png("study2015_fit"), "S02 2015 study p.104 photo | approximate-camera render"],
    [py, cs, "sheet", os.path.join(CMP, "closeups_sheet.jpg"), "3"] + [png(v) for v in CLOSE if os.path.exists(png(v))],
]
if pngs:
    jobs.append([py, cs, "sheet", os.path.join(CMP, "official_views_sheet.jpg"), "4"] + pngs)
for j in jobs:
    run(j, tail=1)

# before/after: previous revision (or baseline) | this revision, same official views
pairs = []
for v in ("southwest", "southeast", "northwest", "northeast", "eye_west", "roof"):
    a, b = os.path.join(SP, prev, v + ".png"), os.path.join(RD, v + ".png")
    if os.path.exists(a) and os.path.exists(b):
        pairs.append((v, a, b))
if pairs:
    tw = 400
    tiles = []
    for v, a, b in pairs:
        ia, ib = Image.open(a).convert("RGB"), Image.open(b).convert("RGB")
        th = int(tw * ia.height / ia.width)
        tiles.append((v, ia.resize((tw, th)), ib.resize((tw, int(tw * ib.height / ib.width)))))
    rows = (len(tiles) + 1) // 2
    th = max(t[1].height for t in tiles)
    sheet = Image.new("RGB", (4 * tw, rows * (th + 18)), "white")
    dr = ImageDraw.Draw(sheet)
    for k, (v, ia, ib) in enumerate(tiles):
        x, y = (k % 2) * 2 * tw, (k // 2) * (th + 18)
        sheet.paste(ia, (x, y + 18))
        sheet.paste(ib, (x + tw, y + 18))
        dr.text((x + 4, y + 3), "%s  %s" % (prev, v), fill=(0, 0, 0))
        dr.text((x + tw + 4, y + 3), "%s  %s" % (rev, v), fill=(0, 0, 0))
    sheet.save(os.path.join(CMP, "before_after_%s_vs_%s.jpg" % (rev, prev)), quality=88)

meta = {"revision": rev, "asset_sha256": sha, "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "builder": "modular/buildings/second_pass/" + os.path.basename(bcopy),
        "official_set": {"script": "scripts/second_pass/sp_render.py", "args": "--collection Asset_american_railway_building (defaults: 1100 px, 24 samples)",
                         "engine": "Cycles CPU", "views": [os.path.basename(p)[:-4] for p in pngs]},
        "matched_and_closeups": {"script": "audit/american_railway_building/second_pass/tools/render_matched.py", "engine": "Cycles CPU",
                                 "renders_kept_in": "cache/american_railway_building/dev/%s_final (outside git)" % rev},
        "references": {"S03": "cache sources emerg_Rail-Building-1.jpg (see reference_index.json S03)", "S05": os.path.basename(spref),
                       "S02": os.path.basename(studyref)},
        "comparisons": {}}
for nm in ("matched_render_meta_s03.json", "matched_render_meta.json"):
    p = os.path.join(DEV, nm)
    if os.path.exists(p):
        meta["matched_and_closeups"][nm[:-5]] = json.load(open(p))
for p in sorted(glob.glob(os.path.join(CMP, "*.jpg"))):
    meta["comparisons"][os.path.basename(p)] = round(os.path.getsize(p) / 1e6, 2)
with open(os.path.join(RD, "render_meta.json"), "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=1)
print("COMPARISONS", json.dumps(meta["comparisons"]))
print("PACKAGE_DONE", rev, sha[:12])
