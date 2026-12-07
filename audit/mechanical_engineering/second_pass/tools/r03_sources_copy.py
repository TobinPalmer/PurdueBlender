"""Copy downscaled source snapshots from the ME cache into the repo sources folder.

Usage (from the working copy): python -W ignore audit/mechanical_engineering/second_pass/tools/r03_sources_copy.py
Reads the cache folder only; writes audit/mechanical_engineering/second_pass/sources/<group>/*.jpg and
sources/snapshot_index_r03.json (cache source, sha256 of original and snapshot, pixel sizes).
"""
import hashlib, json, os, shutil
from PIL import Image

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\mechanical_engineering"
OUT = os.path.join(WC, "audit", "mechanical_engineering", "second_pass", "sources")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


JOBS = [
    ("scholer", r"web\scholer\0727-20.jpg", "scholer_0727-20_lab.jpg", 1600),
    ("scholer", r"web\scholer\0727-22.jpg", "scholer_0727-22_tiered_classroom.jpg", 1600),
    ("scholer", r"web\scholer\0727-24.jpg", "scholer_0727-24_atrium.jpg", 1600),
    ("scholer", r"web\scholer\0727-35.jpg", "scholer_0727-35_gatewood_exterior.jpg", 1600),
    ("purdue_me", r"web\purdue_me\gatewood-atrium.jpg", "purdue_gatewood_atrium.jpg", 1600),
    # me-building.jpg == dossier sources/purdue_2025_current.jpg (M01) and MEhistory2-web.jpg == dossier
    # sources/purdue_2025_exterior.jpg (same SHA-256); ribboncutting-web.jpg re-encodes to the same pixels as
    # me-building.jpg. They are referenced at their dossier paths instead of being copied again.
    ("purdue_me", r"web\purdue_me\renovation.jpg", "purdue_me_renovation.jpg", 1600),
    ("commons", r"web\commons_t\Purdue_Mechanical_Engineering_Toys.jpg", "commons_purdue_me_toys.jpg", 1600),
    ("commons", r"web\commons_t\Mechanical_Engineering_Building,_Purdue_University,_West_Lafayette,_Indiana_(77514).jpg", "commons_me_postcard_77514.jpg", 1600),
    ("study_2015", r"study_x\x436.jpg", "study2015_p42_existing_basement.jpg", 2048),
    ("study_2015", r"study_x\x438.jpg", "study2015_p43_existing_ground.jpg", 2048),
    ("study_2015", r"study_x\x440.jpg", "study2015_p44_existing_first.jpg", 2048),
    ("study_2015", r"study_x\x442.jpg", "study2015_p45_existing_second.jpg", 2048),
    ("study_2015", r"study_x\x444.jpg", "study2015_p46_existing_third.jpg", 2048),
    ("study_2015", r"study_x\x446.jpg", "study2015_p47_existing_fourth.jpg", 2048),
    ("study_2015", r"study_x\x325.jpg", "study2015_x325_area_table.jpg", 1600),
    ("study_2015", r"study_x\x483.jpg", "study2015_x483_photo.jpg", 1600),
    ("study_2015", r"study_x\x484.jpg", "study2015_x484_photo_stair.jpg", 1600),
    ("study_2015", r"study_x\x485.jpg", "study2015_x485_photo.jpg", 1600),
    ("study_2015", r"study_x\x486.jpg", "study2015_x486_photo.jpg", 1600),
    ("context", r"sheets\walc2017_left.jpg", "walc_dossier_purdue_2017_day_left_crop_possible_gw_west.jpg", 1600),
    ("context", r"sheets\aerial_context_z17.jpg", "esri_z17_context_mosaic.jpg", 1600),
]


def main():
    idx = []
    seen = {}
    for group, rel, name, maxe in JOBS:
        src = os.path.join(C, rel)
        if not os.path.exists(src):
            print("MISSING", src)
            continue
        s0 = sha(src)
        if s0 in seen:
            print("DUP", rel, "=", seen[s0])
            idx.append({"group": group, "cache_source": rel, "duplicate_of": seen[s0], "source_sha256": s0})
            continue
        d = os.path.join(OUT, group)
        os.makedirs(d, exist_ok=True)
        im = Image.open(src).convert("RGB")
        w, h = im.size
        sc = min(1.0, maxe / max(w, h))
        if sc < 1.0:
            im = im.resize((round(w * sc), round(h * sc)), Image.LANCZOS)
        dst = os.path.join(d, name)
        im.save(dst, "JPEG", quality=85, optimize=True)
        rp = os.path.relpath(dst, WC).replace("\\", "/")
        seen[s0] = rp
        idx.append({"group": group, "cache_source": rel, "source_sha256": s0, "source_px": [w, h],
                    "snapshot": rp, "snapshot_px": list(im.size), "snapshot_sha256": sha(dst),
                    "snapshot_bytes": os.path.getsize(dst)})
        print(rp, im.size, os.path.getsize(dst))
    osm_src = os.path.join(C, "web", "osm_named.json")
    if os.path.exists(osm_src):
        d = os.path.join(OUT, "context")
        os.makedirs(d, exist_ok=True)
        dst = os.path.join(d, "osm_named_neighbors_me_local.json")
        shutil.copyfile(osm_src, dst)
        idx.append({"group": "context", "cache_source": r"web\osm_named.json",
                    "snapshot": os.path.relpath(dst, WC).replace("\\", "/"),
                    "snapshot_sha256": sha(dst), "licence": "ODbL (c) OpenStreetMap contributors"})
    with open(os.path.join(OUT, "snapshot_index_r03.json"), "w", encoding="utf-8") as f:
        json.dump({"created": "2026-12-07",
                   "note": "Downscaled snapshots (JPEG q85) of sources cached outside git; originals stay in "
                           "cache/mechanical_engineering. Provenance per item is in ../reference_index.json.",
                   "items": idx}, f, indent=1)
    print("items", len(idx))


if __name__ == "__main__":
    main()
