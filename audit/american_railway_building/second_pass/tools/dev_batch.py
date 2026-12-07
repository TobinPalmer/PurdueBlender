# Dev-iteration batch for american_railway_building (plain Python driver; Blender only via run_blender.py).
#   python dev_batch.py <tag> [--no-build] [--s03-scale 1.0] [--views close_sw_entrance,...] [--scale 0.5]
# Steps: build (builder saves the asset) -> fresh_open_check -> matched renders into cache/dev/<tag>
#        -> S03 crop comparisons, spoint02 overlay pair, close-up sheet, S03 colour statistics.
import subprocess, sys, os, glob, json
import numpy as np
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
tag = args[0]


def opt(name, default):
    return args[args.index(name) + 1] if name in args else default


OUT = os.path.join(C, "dev", tag)
os.makedirs(OUT, exist_ok=True)
DEVOUT = opt("--out", None)   # build into this cache path instead of the committed asset (review running)
if DEVOUT:
    ASSET = DEVOUT
    os.environ["ARB_OUT"] = DEVOUT
    os.environ["ARB_SUMMARY"] = os.path.join(OUT, "build_summary.json")


def run(cmd, tail=5):
    p = subprocess.run(cmd, cwd=WC, capture_output=True, text=True)
    out = (p.stdout or "") + (p.stderr or "")
    short = " ".join(os.path.basename(c) if (os.sep in c and len(c) > 60) else c for c in cmd)
    print("$", short[:220])
    print("\n".join(out.strip().splitlines()[-tail:]))
    print("exit", p.returncode, flush=True)
    return p.returncode, out


if "--no-build" not in args:
    rc, out = run(RB + ["--python", BUILDER], tail=3)
    if rc != 0:
        sys.exit("build failed")
    rev = "r01"
    for ln in open(BUILDER, encoding="utf-8"):
        if ln.startswith("REV = "):
            rev = ln.split('"')[1]
            break
    foc_json = os.path.join(OUT, "fresh_open_check.json") if DEVOUT else os.path.join(SP, rev, "fresh_open_check.json")
    run(RB + [ASSET, "--python", os.path.join(WC, "audit", "second_pass_rossen_next30", "tools", "fresh_open_check.py"), "--",
              "Asset_american_railway_building", "Building_american_railway_building", "AssetRoot", foc_json], tail=2)
    try:
        fo = json.load(open(foc_json, encoding="utf-8"))
        keep = {k: fo[k] for k in fo if k in ("sha256", "asset_sha256", "objects", "object_count", "meshes", "mesh_count",
                                              "linked_libraries", "libraries", "external_images", "missing_material_objects",
                                              "objects_without_materials", "root_identity", "passed", "ok", "size_bytes")}
        print("FOC", json.dumps(keep)[:900])
    except Exception as ex:
        print("FOC read failed", ex)

s03json = os.path.join(SP, "research_s03_fit.json")
rm = os.path.join(T, "render_matched.py")
s03_scale = opt("--s03-scale", "1.0")
if s03_scale != "0":
    run(RB + [ASSET, "--python", rm, "--", OUT, "--views", "s03_emergency", "--scale", s03_scale, "--samples", "16", "--s03", s03json], tail=2)
views = opt("--views", "spoint02_fit,close_sw_entrance,close_sw_tablet,close_se_arches,close_glazing_nw,close_glazing_se_ground")
if views != "none":
    run(RB + [ASSET, "--python", rm, "--", OUT, "--views", views, "--scale", opt("--scale", "0.5"), "--samples", "16"], tail=2)


# ------------------------------------------------------------------ references (found by name and size)
def find(words, size=None):
    hits = []
    for root in (os.path.join(C, "sources"), os.path.join(SP, "sources"), os.path.join(C, "scratch")):
        for p in glob.glob(os.path.join(root, "**", "*"), recursive=True):
            nm = os.path.basename(p).lower()
            if not nm.endswith((".jpg", ".jpeg", ".png")) or not all(w in nm for w in words):
                continue
            try:
                s = Image.open(p).size
            except Exception:
                continue
            if size is None or s == size:
                hits.append((os.path.getsize(p), p, s))
    hits.sort(reverse=True)
    return hits


s03_refs = find(["emerg_rail-building-1.jpg"], (1396, 930))   # S03 original (cache/sources)
print("S03 refs:", [(h[1][-70:], h[2]) for h in s03_refs[:3]])
sp_refs = find(["spoint"]) + find(["s05"])
print("spoint refs:", [(h[1][-70:], h[2]) for h in sp_refs[:4]])
png = lambda v: os.path.join(OUT, v + ".png")
py = sys.executable
if s03_refs and os.path.exists(png("s03_emergency")):
    ref = s03_refs[0][1]
    run([py, os.path.join(T, "crop_compare.py"), ref, png("s03_emergency"), os.path.join(OUT, "crop_s03_upper.jpg"), "240,20,820,520", "1.0", "S03-upper"], tail=1)
    run([py, os.path.join(T, "crop_compare.py"), ref, png("s03_emergency"), os.path.join(OUT, "crop_s03_door.jpg"), "290,520,630,900", "1.3", "S03-door"], tail=1)
    # colour statistics in linear RGB, photo / render, boxes in S03 pixels (plain sunlit/shaded brick and the C corner block)
    A = np.asarray(Image.open(ref).convert("RGB"), dtype=np.float64) / 255.0
    Rr = np.asarray(Image.open(png("s03_emergency")).convert("RGB").resize((1396, 930)), dtype=np.float64) / 255.0
    lin = lambda a: np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    boxes = {"brick_between_arch_rect": (520, 320, 570, 400), "brick_right_of_1926": (690, 170, 760, 260),
             "brick_lower_left_of_door": (330, 560, 380, 640), "stone_cornerC": (775, 90, 808, 124)}
    vis = Image.open(ref).convert("RGB")
    dr = ImageDraw.Draw(vis)
    for k, (x0, y0, x1, y1) in boxes.items():
        pa, pr = A[y0:y1, x0:x1].reshape(-1, 3), Rr[y0:y1, x0:x1].reshape(-1, 3)
        mp, mr = lin(pa).mean(0), lin(pr).mean(0)
        print("COLOUR %-26s photo sRGB %s render sRGB %s lin-ratio %s" % (
            k, tuple(int(v) for v in pa.mean(0) * 255), tuple(int(v) for v in pr.mean(0) * 255), tuple(round(v, 2) for v in mp / np.maximum(mr, 1e-6))))
        dr.rectangle((x0, y0, x1, y1), outline=(0, 255, 0), width=3)
    vis.resize((698, 465)).save(os.path.join(OUT, "colour_boxes_s03.jpg"), quality=85)
if sp_refs and os.path.exists(png("spoint02_fit")):
    ren = Image.open(png("spoint02_fit")).size
    pick = [h for h in sp_refs if abs(h[2][0] / h[2][1] - ren[0] / ren[1]) < 0.02] or sp_refs
    run([py, os.path.join(T, "compare_sheets.py"), "pair", os.path.join(OUT, "cmp_spoint02.jpg"), pick[0][1], png("spoint02_fit"), "spoint02", "--overlay"], tail=1)
closes = [png(v) for v in ("close_sw_entrance", "close_sw_tablet", "close_se_arches", "close_glazing_nw", "close_glazing_se_ground") if os.path.exists(png(v))]
if closes:
    run([py, os.path.join(T, "compare_sheets.py"), "sheet", os.path.join(OUT, "closeups.jpg"), "3"] + closes, tail=1)
print("DEV_BATCH_DONE", OUT)
