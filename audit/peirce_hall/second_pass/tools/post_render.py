"""Post-render packaging for a peirce_hall revision (plain Python, PIL).
usage: python post_render.py <rev> <pr_png_dir> <sp_png_dir> [--before r01]
Writes audit/peirce_hall/second_pass/<rev>/{views,sp,comparisons}/ and <rev>/colour_check_p1_match.json.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

WC = Path(__file__).resolve().parents[4]
SP2 = WC / "audit" / "peirce_hall" / "second_pass"
T = SP2 / "tools"
SRC = SP2 / "sources"
RS = WC / "research" / "second_pass" / "buildings"

rev, pr_dir, sp_dir = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
before = sys.argv[sys.argv.index("--before") + 1] if "--before" in sys.argv else "r01"
R = SP2 / rev
B = SP2 / before
CMP = R / "comparisons"
CMP.mkdir(parents=True, exist_ok=True)


def run(args):
    p = subprocess.run([sys.executable] + [str(a) for a in args], capture_output=True, text=True)
    print((p.stdout + p.stderr).strip().splitlines()[-1:] if (p.stdout + p.stderr).strip() else "", "rc", p.returncode)


run([T / "to_jpeg_sheet.py", pr_dir, R / "views", "--copy-json", "--max", "1600", "--sheet", rev + "_views_sheet.jpg",
     "--title", "peirce_hall " + rev + " render_peirce views"])
run([T / "to_jpeg_sheet.py", sp_dir, R / "sp", "--copy-json", "--max", "1600", "--sheet", rev + "_sp_sheet.jpg",
     "--title", "peirce_hall " + rev + " sp_render (official set)"])

V, S, BV, BS = R / "views", R / "sp", B / "views", B / "sp"
SHEETS = {
    "p1_orig_vs_p1_match.jpg": [("P1-ORIG 2022 Purdue Events (west face)", SRC / "purdue_events_peirce_west_original_1200x799.jpg"),
                                (rev + " p1_match", V / "p1_match.jpg"), (before + " p1_match (before)", BV / "p1_match.jpg")],
    "sc_sv_vs_sv_match.jpg": [("SC-SV 2017 Street View (NW context)", RS / "stanley_coulter_hall" / "sources" / "streetview_northwest_context_2017.png"),
                              (rev + " sv_match", V / "sv_match.jpg"), (before + " sv_match (before)", BV / "sv_match.jpg")],
    "north_door_vs_ps_sign_wayback.jpg": [("PS-SIGN 2014", RS / "psychological_sciences" / "sources" / "psych_sciences_sign_2014_original.jpg"),
                                          ("Wayback 2010 north face", SRC / "wayback_2010_psych_banner_north_face.jpg"),
                                          (rev + " cu_north_door", V / "cu_north_door.jpg"), (before + " (before)", BV / "cu_north_door.jpg")],
    "roof_ortho2018_2013_vs_sp_roof.jpg": [("ORTHO-2018 nadir", SRC / "indiana_gio_2018_ortho_6in_nadir.jpg"),
                                           ("ORTHO-2013 registered (research lead)", SRC / "evidence_roof_units_2018_2013_registered.jpg"),
                                           (rev + " sp roof", S / "roof.jpg")],
    "roof_oblique_vs_ortho2023.jpg": [("ORTHO-2023 south lean", SRC / "indiana_gio_2023_ortho_3in_south_lean.jpg"),
                                      (rev + " roof_oblique", V / "roof_oblique.jpg"), (before + " roof_oblique (before)", BV / "roof_oblique.jpg")],
    "winge_vs_2013_east.jpg": [("2013 east face + WingE (annotated)", SRC / "evidence_2013_east_face_and_winge_annotated.jpg"),
                               (rev + " cu_winge", V / "cu_winge.jpg"), (before + " cu_notch (before)", BV / "cu_notch.jpg")],
    "east_face_vs_ortho2013.jpg": [("ORTHO-2013 east lean", SRC / "indiana_gio_2013_ortho_3in_east_lean.jpg"),
                                   (rev + " sp east", S / "east.jpg"), (rev + " cu_east_upper", V / "cu_east_upper.jpg")],
    "north_face_vs_wayback2010.jpg": [("Wayback 2010 north face", SRC / "wayback_2010_psych_banner_north_face.jpg"),
                                      (rev + " nw_eye", V / "nw_eye.jpg"), (rev + " sp north", S / "north.jpg")],
    "south_vs_ortho4way.jpg": [("4-way orthos, projection south", SRC / "evidence_ortho_4way_projection_south.jpg"),
                               (rev + " sw_eye", V / "sw_eye.jpg"), (rev + " sp south", S / "south.jpg")],
    "west_vs_ortho2005.jpg": [("ORTHO-2005 west lean", SRC / "indiana_gio_2005_ortho_6in_west_lean.jpg"),
                              (rev + " sp west", S / "west.jpg"), (rev + " west_eye_wide", V / "west_eye_wide.jpg")],
}
GIT_SRC = WC.parent / "cache" / "peirce_hall" / "scratch" / "git_sources"


def materialise(p):
    """Sparse checkout: other buildings' source files can be missing on disk; read them from git HEAD."""
    if p.exists():
        return p
    try:
        rel = p.relative_to(WC).as_posix()
    except ValueError:
        return p
    out = GIT_SRC / p.name
    if out.exists():
        return out
    r = subprocess.run(["git", "-C", str(WC), "--no-optional-locks", "show", "HEAD:" + rel], capture_output=True)
    if r.returncode == 0 and r.stdout:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(r.stdout)
        print("from git HEAD:", rel, len(r.stdout))
        return out
    return p


made, skipped = [], []
for name, items in SHEETS.items():
    items = [(lab, materialise(p)) for lab, p in items]
    ok = [(lab, p) for lab, p in items if p.exists()]
    miss = [str(p) for lab, p in items if not p.exists()]
    if len(ok) >= 2:
        run([T / "compare_sheet.py", CMP / name, 640] + [lab + "=" + str(p) for lab, p in ok])
        made.append(name)
    if miss:
        skipped.append({"sheet": name, "missing": miss})


def font(sz):
    try:
        return ImageFont.truetype("arial.ttf", sz)
    except Exception:
        return ImageFont.load_default()


# before/after pairs for every view present in both revisions (5 rows per sheet)
pairs = sorted(p.stem for p in V.glob("*.jpg") if (BV / p.name).exists() and not p.stem.endswith("sheet"))
for k in range(0, len(pairs), 5):
    rows = pairs[k:k + 5]
    cw, rh, bar = 620, 400, 30
    sheet = Image.new("RGB", (2 * cw + 10, len(rows) * (rh + bar)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, v in enumerate(rows):
        for j, (lab, p) in enumerate([(before + " " + v + " (before)", BV / (v + ".jpg")), (rev + " " + v, V / (v + ".jpg"))]):
            im = Image.open(p).convert("RGB")
            im.thumbnail((cw, rh), Image.LANCZOS)
            x, y = j * (cw + 10), i * (rh + bar)
            sheet.paste(im, (x, y + bar))
            d.text((x + 4, y + 5), lab, fill=(0, 0, 0), font=font(18))
    out = CMP / ("before_after_%s_%s_%d.jpg" % (before, rev, k // 5 + 1))
    sheet.save(out, quality=86)
    made.append(out.name)


# colour check on p1_match (same boxes as tools/predict_p1_colours.py)
def s2l(c):
    c = np.asarray(c, dtype=float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def l2s(c):
    c = np.clip(np.asarray(c, dtype=float), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055) * 255.0


BOX = {"wall_left_pier": (0.224, 0.271, 0.235, 0.500), "wall_between_rows": (0.286, 0.743, 0.235, 0.294),
       "wall_top_band": (0.286, 0.743, 0.110, 0.137), "wall_right_pier": (0.755, 0.815, 0.235, 0.500),
       "base_band": (0.300, 0.740, 0.603, 0.615)}
cc = {"render": str(pr_dir / "p1_match.png"), "method": "mean of linearised pixels in fixed boxes (fractions of the frame)",
      "target_wall_mean_srgb": {"R": [161, 173], "G": [97, 103], "B": [82, 88]},
      "target_source": "P1-ORIG sunlit wall mean, research answer 5 (estimate ranges)", "patches": {}}
pm = pr_dir / "p1_match.png"
if pm.exists():
    im = np.asarray(Image.open(pm).convert("RGB")).astype(float)
    H, W, _ = im.shape
    walls, walls_s = [], []
    for kname, (x0, x1, y0, y1) in BOX.items():
        p = im[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)].reshape(-1, 3)
        lin = s2l(p).mean(axis=0)
        cc["patches"][kname] = {"srgb_of_linear_mean": l2s(lin).round(1).tolist(),
                                 "mean_of_srgb": p.mean(axis=0).round(1).tolist(), "median_srgb": np.median(p, axis=0).tolist()}
        if kname.startswith("wall"):
            walls.append(lin)
            walls_s.append(p.mean(axis=0))
    wm = l2s(np.mean(walls, axis=0)).round(1).tolist()
    ws = np.mean(walls_s, axis=0).round(1).tolist()
    cc["wall_srgb_of_linear_mean"] = wm
    cc["wall_mean_of_srgb"] = ws
    tr = list(cc["target_wall_mean_srgb"].values())
    cc["within_target_linear_mean"] = all(lo <= v <= hi for v, (lo, hi) in zip(wm, tr))
    cc["within_target_srgb_mean"] = all(lo <= v <= hi for v, (lo, hi) in zip(ws, tr))
json.dump(cc, open(R / "colour_check_p1_match.json", "w"), indent=1)
print("colour check linear-mean", cc.get("wall_srgb_of_linear_mean"), cc.get("within_target_linear_mean"),
      "srgb-mean", cc.get("wall_mean_of_srgb"), cc.get("within_target_srgb_mean"))
print("sheets", len(made), made)
print("skipped", json.dumps(skipped))
