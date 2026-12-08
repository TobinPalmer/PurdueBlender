"""make_pairs.py <rev> <matched_dir> [--before <folder name, default baseline_next30>]
Comparison sheets for one revision of massing_yue_kong_pao_hall_a3cb766 (plain PIL via sheets.py), written into
audit/<id>/second_pass/<rev>/pairs/:
  before_after_<view>.jpg   <before>/<view>.png | <rev>/<view>.png, for every official view present in both folders
  matched_<view>.jpg        reference photo | <matched_dir>/<view>.png, for the photo-matched views that exist
  closeups_contact.jpg      contact sheet of the close-up views in <matched_dir> (1600 px wide)
and <rev>/<rev>_contact.jpg, a contact sheet of the official views (1600 px wide).
Pairs are JPEG quality 88, at most 2048 px wide (sheets.pair). Run from the working copy.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sheets  # noqa: E402

S = os.path.dirname(HERE)                                   # audit/<id>/second_pass
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_yue_kong_pao_hall_a3cb766"
SHEETS = os.path.join(CACHE, "refs", "sheets")
OFFICIAL = ["south", "southeast", "east", "northeast", "north", "northwest", "west", "southwest", "roof",
            "eye_south", "eye_east", "eye_north", "eye_west"]
MATCHED = {   # render name: (reference image, label)
    "m_p1": (os.path.join(SHEETS, "P1_south_plaza_1600.jpg"), "P1 south plaza 2015"),
    "m_p4": (os.path.join(SHEETS, "P4_rueff_banner_1600.jpg"), "P4 Rueff banner (south)"),
    "m_ptf01": (os.path.join(S, "camera_fit", "PTF_p01_unsqueezed.jpg"), "PTF p01 west twilight, un-squeezed"),
    "m_rea01": (os.path.join(SHEETS, "rea_gallery1_sm.jpg"), "REA 2018 south plaza (camera estimate)"),
    "m_frp01": (os.path.join(SHEETS, "frp_cpa_vpac_01_sm.jpg"), "FRP west elevation (camera estimate)"),
    "m_p3": (os.path.join(SHEETS, "P3_commons_pano_1600.jpg"), "P3 Commons SE panorama (camera estimate)"),
}
CLOSE = ["c_plaza_bays", "c_vestibule_w", "c_lettering", "c_w_side_bays", "c_e_side_bays", "c_sw_wall_tower",
         "c_se_wall_niches", "c_north_canopy", "c_east_dock", "c_upper_se_oblique"]


def main():
    rev, mdir = sys.argv[1], sys.argv[2]
    before = sys.argv[sys.argv.index("--before") + 1] if "--before" in sys.argv else "baseline_next30"
    rdir, bdir = os.path.join(S, rev), os.path.join(S, before)
    out = os.path.join(rdir, "pairs")
    os.makedirs(out, exist_ok=True)
    have = [v for v in OFFICIAL if os.path.exists(os.path.join(rdir, v + ".png"))]
    print("official views in", rev, len(have), "missing", [v for v in OFFICIAL if v not in have])
    if have:
        sheets.contact(os.path.join(rdir, rev + "_contact.jpg"), 1600, 4, [os.path.join(rdir, v + ".png") for v in have])
    for v in have:
        b = os.path.join(bdir, v + ".png")
        if os.path.exists(b):
            sheets.pair(os.path.join(out, "before_after_%s.jpg" % v), 700, b, "%s: %s" % (before, v),
                        os.path.join(rdir, v + ".png"), "%s: %s" % (rev, v))
    for v, (ref, lab) in MATCHED.items():
        r = os.path.join(mdir, v + ".png")
        if os.path.exists(r) and os.path.exists(ref):
            sheets.pair(os.path.join(out, "matched_%s.jpg" % v), 760, ref, "reference: " + lab, r, "%s render: %s" % (rev, v))
        else:
            print("skip", v, "render" if not os.path.exists(r) else "reference", "missing")
    cl = [os.path.join(mdir, c + ".png") for c in CLOSE if os.path.exists(os.path.join(mdir, c + ".png"))]
    if cl:
        sheets.contact(os.path.join(out, "closeups_contact.jpg"), 1600, 3, cl)
    for f in sorted(os.listdir(out)):
        sz = os.path.getsize(os.path.join(out, f))
        if sz > 2_000_000:
            print("TOO BIG", f, sz)


if __name__ == "__main__":
    main()
