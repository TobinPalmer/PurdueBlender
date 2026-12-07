# lawson_hall: post-process one revision's renders (plain Python, no Blender).
# python audit/lawson_hall/second_pass/tools/post_r.py <rev> [<before_dir>]
# - moves the matched/close-up PNGs (named in matched_meta.json) out of <rev>/renders into the cache and writes
#   JPEG copies (q88) to <rev>/comparisons/
# - builds contact / pair sheets (JPEG <= 2 MB) and <rev>/render_meta.json
import sys, os, json, shutil, subprocess, glob
from PIL import Image
WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
SP = os.path.join(WC, "audit", "lawson_hall", "second_pass"); TL = os.path.join(SP, "tools")
CACHE = os.path.join(os.path.dirname(WC), "cache", "lawson_hall", "scratch")
rev = sys.argv[1]; before = sys.argv[2] if len(sys.argv) > 2 else os.path.join(SP, "baseline_next30", "renders")
RD = os.path.join(SP, rev, "renders"); CD = os.path.join(SP, rev, "comparisons"); MC = os.path.join(CACHE, rev + "_matched")
os.makedirs(CD, exist_ok=True); os.makedirs(MC, exist_ok=True)
mm = json.load(open(os.path.join(RD, "matched_meta.json")))
for nm in mm["cameras"]:
    src = os.path.join(RD, nm + ".png")
    if os.path.exists(src):
        shutil.move(src, os.path.join(MC, nm + ".png"))
    p = os.path.join(MC, nm + ".png")
    if os.path.exists(p):
        Image.open(p).convert("RGB").save(os.path.join(CD, nm + ".jpg"), quality=88)
shutil.move(os.path.join(RD, "matched_meta.json"), os.path.join(SP, rev, "matched_meta.json"))
def run(*a):
    r = subprocess.run([sys.executable] + [str(x) for x in a], capture_output=True, text=True)
    print(" ".join(os.path.basename(str(x)) for x in a[:2]), "->", r.returncode, (r.stdout + r.stderr).strip()[-200:])
SRC = os.path.join(SP, "sources")
REF = {"m_lawson_ext_2006": "purdue_news_2006_lawson-ext.jpg", "m_flickr_tim1522": "flickr_tim1522_49472634441_b.jpg",
       "m_w23_commons": "w23_commons_CC_BY_SA_2048.jpg", "m_science_2024": "purdue_science_2024_entrance.jpg"}
pairs = []
for k, f in REF.items():
    if os.path.exists(os.path.join(SRC, f)) and os.path.exists(os.path.join(CD, k + ".jpg")):
        pairs += [os.path.join(SRC, f), os.path.join(CD, k + ".jpg")]
run(os.path.join(TL, "pairs.py"), os.path.join(CD, "matched_pairs.jpg"), 430, *pairs)
close = sorted(glob.glob(os.path.join(CD, "c_*.jpg")))
run(os.path.join(TL, "contact.py"), os.path.join(CD, "closeups_sheet.jpg"), 520, 3, *close)
views = ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "roof",
         "eye_south", "eye_north", "eye_east", "eye_west"]
offi = [os.path.join(RD, v + ".png") for v in views if os.path.exists(os.path.join(RD, v + ".png"))]
run(os.path.join(TL, "contact.py"), os.path.join(CD, "official_views_sheet.jpg"), 420, 4, *offi)
ba = []
for v in ("southeast", "northeast", "southwest", "northwest", "eye_south", "eye_east", "roof"):
    b0, b1 = os.path.join(before, v + ".png"), os.path.join(RD, v + ".png")
    if os.path.exists(b0) and os.path.exists(b1):
        ba += [b0, b1]
run(os.path.join(TL, "pairs.py"), os.path.join(CD, "before_after.jpg"), 360, *ba)
meta = {"revision": rev, "official_set": {"script": "scripts/second_pass/sp_render.py (Cycles CPU)", "dir": "audit/lawson_hall/second_pass/%s/renders" % rev,
        "views": [os.path.basename(p) for p in offi]}, "matched_and_closeups": mm,
        "matched_png_cache": MC, "comparisons": sorted(os.listdir(CD)), "before_dir": os.path.relpath(before, WC)}
for j in glob.glob(os.path.join(RD, "*.json")):
    try:
        meta.setdefault("sp_render_json", {})[os.path.basename(j)] = json.load(open(j))
    except Exception:
        pass
json.dump(meta, open(os.path.join(SP, rev, "render_meta.json"), "w"), indent=1)
for f in sorted(os.listdir(CD)):
    print("%-40s %7.0f KB" % (f, os.path.getsize(os.path.join(CD, f)) / 1024))
