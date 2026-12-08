"""Full review render set and sheets for one Mechanical Engineering revision (one background shell call).

    python audit/mechanical_engineering/second_pass/tools/render_rev.py --rev r03 [--steps sp,base,views,sheets]
           [--scale 0.5] [--samples 12] [--before-test <dir> --after-test <dir> --before-label "<text>"]

sp     : scripts/second_pass/sp_render.py, the 13 official views (1100 px, 24 samples) -> second_pass/<rev>/
base   : the same on the base asset (Tobin r02, e8439df6be09) -> cache/.../baseline_sp/ (skipped when complete)
views  : me_views.py (interior, glazing, matched and cutaway views) -> second_pass/<rev>/interior/
sheets : contact sheets (1600 px wide), matched comparisons and before/after sheets -> second_pass/<rev>/comparisons/,
         plus second_pass/<rev>/render_meta.json
Every Blender run goes through run_blender.py with ABSOLUTE output paths; nothing here saves a .blend.
"""
import datetime
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sheets  # noqa: E402

WC = HERE.parents[3]
BID = "mechanical_engineering"
COLL = "Asset_mechanical_engineering"
SP = WC / "audit" / BID / "second_pass"
ASSET = WC / "modular" / "buildings" / f"{BID}.blend"
CACHE = WC.parent / "cache" / BID
RB = [sys.executable, str(WC / "audit" / "second_pass_rossen_next30" / "tools" / "run_blender.py"), "--building", BID]
SPR = WC / "scripts" / "second_pass" / "sp_render.py"
BASE_SHA = "e8439df6be091ad681ee535df571e692758734c0f6e50d8cfba9bda6ba569bc9"
OFFICIAL = ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "roof",
            "eye_south", "eye_north", "eye_east", "eye_west"]
RS = "research/second_pass/buildings/mechanical_engineering/sources/"
AS = "audit/mechanical_engineering/second_pass/sources/"
# (sheet name, reference id, reference file, crop box or None, render name). Camera poses are ESTIMATES.
MATCH = [
    ("match_M01_old_portal", "M01", RS + "purdue_2025_current.jpg", None, "match_m01_old_portal"),
    ("match_M11_old_portal", "M11", RS + "pepper_completed_exterior.jpg", None, "match_m11_old_portal"),
    ("match_M02_gatewood", "M02", RS + "commons_2024.jpg", None, "match_m02_gatewood"),
    ("match_M05_ne_corner_2015", "M05-M07", RS + "study_2015_pdf_page_65.png", (148, 406, 851, 800),
     "match_ne_corner_2015"),
    ("match_M13_aerial", "M13", RS + "purdue_five_wings_diagram.jpg", None, "match_m13_aerial"),
    ("match_I14_atrium", "I14", AS + "scholer/scholer_0727-24_atrium.jpg", None, "match_i14_atrium"),
    ("match_I15_classroom", "I15", AS + "scholer/scholer_0727-22_tiered_classroom.jpg", None, "match_i15_classroom"),
    ("match_I18_atrium_clock", "I18", AS + "purdue_me/purdue_gatewood_atrium.jpg", None, "int_atrium_clock"),
    ("plan_I02_2015_p43_ground", "I02", AS + "study_2015/study2015_p43_existing_ground.jpg", None, "cut_plan_z02_6"),
    ("plan_I03_2015_p44_first", "I03", AS + "study_2015/study2015_p44_existing_first.jpg", None, "cut_plan_z05_8"),
    ("plan_I04_2015_p45_second", "I04", AS + "study_2015/study2015_p45_existing_second.jpg", None, "cut_plan_z10_0"),
    ("plan_I05_2015_p46_third", "I05", AS + "study_2015/study2015_p46_existing_third.jpg", None, "cut_plan_z14_0"),
    ("plan_I10_2025_p12_ground", "I10", "audit/complete_me/me_safety2025_page_12.png", None, "cut_plan_z02_6"),
    ("plan_I11_2025_p13_first", "I11", "audit/complete_me/me_safety2025_page_13.png", None, "cut_plan_z05_8"),
    ("plan_I12_2025_p14_second", "I12", "audit/complete_me/me_safety2025_page_14.png", None, "cut_plan_z10_0"),
    ("plan_I13_2025_p15_third", "I13", "audit/complete_me/me_safety2025_page_15.png", None, "cut_plan_z14_0"),
    # r04 interior references (camera poses near the photo viewpoints, ESTIMATES)
    ("match_I25_clock", "I25", AS + "tour_2025/tour_clock_closeup.jpg", None, "match_i25_clock"),
    ("match_I27_portal_stair", "I27", AS + "msktd_2025/msktd_v15_portal_stair.jpg", None, "match_i27_portal_stair"),
    ("match_I28_1929_f1_corridor", "I28", AS + "msktd_2025/msktd_v17_bar_corridor.jpg", None, "int_1929_f1_corridor"),
    ("match_I31_pod_1034", "I31", AS + "msktd_2025/msktd_v16_blue_conf_room.jpg", None, "int_1929_pod_1034"),
    ("match_I32_room_1057", "I32", AS + "msktd_2025/msktd_v14_stair_and_collab.jpg", None, "int_bar_1057_collab"),
    ("match_I35_1929_g_corridor", "I35", AS + "interior/gallery_20.jpg", None, "int_1929_g_corridor"),
    ("match_I38_history_wall", "I38", AS + "tour_2025/tour_historywall.jpg", None, "int_bar_history_wall_g"),
    ("match_I40_bar_f1_donor_wall", "I40", AS + "interior/gallery_18.jpg", None, "int_bar_f1_donor"),
]


def opt(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def run(cmd, label):
    print(f"== {label}", flush=True)
    r = subprocess.run(cmd, cwd=str(WC))
    if r.returncode != 0:
        print(f"== {label} FAILED exit {r.returncode}", flush=True)
        sys.exit(r.returncode)


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def rel(p):
    return str(Path(p).relative_to(WC)).replace("\\", "/")


def load(p):
    return json.loads(Path(p).read_text()) if Path(p).exists() else None


def base_asset():
    dst = CACHE / "assets" / f"base_tobin_r02_{BASE_SHA[:12]}.blend"
    if not dst.exists() or sha256(dst) != BASE_SHA:
        src = WC / ".git" / "lfs" / "objects" / BASE_SHA[:2] / BASE_SHA[2:4] / BASE_SHA
        if not src.exists() or sha256(src) != BASE_SHA:
            print("== base asset not found or sha mismatch", BASE_SHA)
            sys.exit(7)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    return dst


def ref_image(path, crop):
    src = WC / path
    if not src.exists():
        print("== MISSING reference", path, flush=True)
        return None
    if crop is None:
        return str(src)
    t = CACHE / "tmp_crops" / f"{src.stem}_crop_{'_'.join(map(str, crop))}.png"
    t.parent.mkdir(parents=True, exist_ok=True)
    Image.open(src).crop(crop).save(t)
    return str(t)


def main():
    rev = opt("--rev", None)
    steps = opt("--steps", "sp,base,views,sheets").split(",")
    scale, samples = opt("--scale", "0.5"), opt("--samples", "12")
    out = SP / rev
    iv = out / "interior"
    comp = out / "comparisons"
    bd = CACHE / "baseline_sp"
    if "sp" in steps:
        run(RB + ["--timeout", "3600", "--", "--python", str(SPR), "--", str(ASSET), str(out),
                  "--collection", COLL], "sp_render 13 views")
    if "base" in steps:
        bi = load(bd / "inspection.json")
        if bi and bi.get("asset_sha256") == BASE_SHA and all((bd / f"{n}.png").exists() for n in OFFICIAL):
            print("== base renders present, skipped", flush=True)
        else:
            run(RB + ["--timeout", "3600", "--", "--python", str(SPR), "--", str(base_asset()), str(bd),
                      "--collection", COLL], "sp_render base asset")
    if "views" in steps:
        run(RB + ["--timeout", "14400", "--", str(ASSET), "--python", str(HERE / "me_views.py"), "--", str(iv),
                  "--scale", scale, "--samples", samples], "me_views full set")
    if "sheets" not in steps:
        return
    sha = sha256(ASSET)
    insp = load(out / "inspection.json") or {}
    if insp.get("asset_sha256") != sha:
        print("== WARNING official renders were made from", insp.get("asset_sha256"), "not", sha, flush=True)
    comp.mkdir(parents=True, exist_ok=True)
    made = []
    offs = [str(out / f"{n}.png") for n in OFFICIAL if (out / f"{n}.png").exists()]
    if offs:
        sheets.contact(str(out / "contact_official.jpg"), 1600, 4, offs)
    for tag, name, cols in (("int_", "interior", 3), ("glz_", "glazing", 2), ("match_", "matched", 2),
                            ("cut_", "cutaways", 2)):
        imgs = sorted(str(p) for p in iv.glob(tag + "*.png"))
        if imgs:
            sheets.contact(str(out / f"contact_{name}.jpg"), 1600, cols, imgs)
    for sheet, rid, rpath, crop, rname in MATCH:
        r = iv / f"{rname}.png"
        ref = ref_image(rpath, crop)
        if ref and r.exists():
            o = comp / f"{sheet}.jpg"
            sheets.side(ref, str(r), f"{rid} reference", f"{rev} {sha[:12]} {rname} (pose estimated)", str(o),
                        width=1800)
            made.append({"sheet": rel(o), "reference": rid, "reference_file": rpath, "crop": crop,
                         "render": rel(r)})
    for n in OFFICIAL:
        a, b = bd / f"{n}.png", out / f"{n}.png"
        if a.exists() and b.exists():
            o = comp / f"before_after_{n}.jpg"
            sheets.side(str(a), str(b), f"before: base Tobin r02 {BASE_SHA[:12]} {n}", f"after: {rev} {sha[:12]} {n}",
                        str(o), width=1600)
            made.append({"sheet": rel(o), "before": str(a), "after": rel(b)})
    bt, at = opt("--before-test", None), opt("--after-test", None)
    if bt and at:
        bl = opt("--before-label", "before")
        for p in sorted(Path(at).glob("*.png")):
            q = Path(bt) / p.name
            if q.exists():
                o = comp / f"before_after_test_{p.stem}.jpg"
                sheets.side(str(q), str(p), f"{bl} {p.stem}", f"after: {rev} {sha[:12]} {p.stem}", str(o), width=1600)
                made.append({"sheet": rel(o), "before": str(q), "after": str(p)})
    meta = {"revision": rev, "asset_sha256": sha, "written_at": datetime.datetime.now(datetime.timezone.utc)
            .isoformat(timespec="seconds"),
            "official": {"script": "scripts/second_pass/sp_render.py", "out": rel(out), "inspection": insp,
                         "settings": load(out / "render_settings.json")},
            "base_official": {"asset_sha256": BASE_SHA, "out_cache": str(bd), "inspection": load(bd / "inspection.json"),
                              "note": "same script and settings; PNGs kept in the cache, only before/after sheets "
                                      "are committed; framing follows each asset's own bounds"},
            "me_views": {"script": rel(HERE / "me_views.py"), "out": rel(iv), "scale": float(scale),
                         "samples_override": int(samples), "meta": load(iv / "render_meta_views.json")},
            "comparisons": made,
            "notes": ["matched camera poses are estimated from the photos, not solved",
                      "plan sheets are compared for topology only; the 2025 evacuation plans are not to scale"]}
    (out / "render_meta.json").write_text(json.dumps(meta, indent=1))
    print("== render_meta.json written;", len(made), "comparison sheets", flush=True)


if __name__ == "__main__":
    main()
